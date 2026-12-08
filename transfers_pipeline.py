"""
Fetch transfers for the top 10 clubs from API-Football, cache them to JSON,
load them into MongoDB Atlas, and print some basic stats.

Setup:
    pip install requests pymongo python-dotenv
    Create a .env file next to this script (do NOT commit it):
        API_FOOTBALL_KEY=your_key
        MONGO_URI=mongodb+srv://user:pass@cluster.xxxxx.mongodb.net/
        BASE_URL=https://v3.football.api-sports.io
        DB_NAME=SoccerDataVis
        COLLECTION=transfers
        CACHE_FILE=raw_transfers.json
        RATE_LIMIT_SLEEP=7

Run:
    python transfers_pipeline.py fetch    # uses 10 API requests, saves raw_transfers.json
    python transfers_pipeline.py load     # pushes cleaned docs into MongoDB
    python transfers_pipeline.py stats    # runs basic stats on the DB
"""

import json
import os
import re
import sys
import time

import requests
from dotenv import load_dotenv
from pymongo import MongoClient, UpdateOne

load_dotenv()

API_KEY = os.getenv("API_FOOTBALL_KEY")
MONGO_URI = os.getenv("MONGO_URI")
BASE_URL = os.getenv("BASE_URL", "https://v3.football.api-sports.io")
CACHE_FILE = os.getenv("CACHE_FILE", "raw_transfers.json")
DB_NAME = os.getenv("DB_NAME", "SoccerDataVis")
COLLECTION = os.getenv("COLLECTION", "transfers")
RATE_LIMIT_SLEEP = int(os.getenv("RATE_LIMIT_SLEEP", "7"))

# API-Football team IDs. Double check with /teams?search=<name> if anything looks off.
TOP_CLUBS = {
    42: "Arsenal",
    50: "Manchester City",
    40: "Liverpool",
    33: "Manchester United",
    49: "Chelsea",
    541: "Real Madrid",
    529: "Barcelona",
    157: "Bayern Munich",
    85: "Paris Saint Germain",
    505: "Inter",
}


# ---------- 1. fetch (hits the API once per club, then caches) ----------
def fetch():
    headers = {"x-apisports-key": API_KEY}
    raw = {}
    for team_id, name in TOP_CLUBS.items():
        r = requests.get(f"{BASE_URL}/transfers", headers=headers, params={"team": team_id})
        data = r.json()
        if data.get("errors"):
            print(f"{name}: API error {data['errors']}")
            continue
        raw[team_id] = data["response"]
        print(f"{name}: {len(data['response'])} players")
        time.sleep(RATE_LIMIT_SLEEP)  # free tier is about 10 requests/minute
    with open(CACHE_FILE, "w") as f:
        json.dump(raw, f)
    print(f"Saved {CACHE_FILE}")


# ---------- 2. clean ----------
def parse_fee(type_str):
    """Turn '€ 45M' or '€ 500K' into euros. Loan/Free/N/A -> None."""
    if not type_str:
        return None
    m = re.search(r"([\d.]+)\s*([MK])", type_str.upper())
    if not m:
        return None
    return float(m.group(1)) * (1_000_000 if m.group(2) == "M" else 1_000)


def classify(type_str):
    t = (type_str or "N/A").lower()
    if "back from loan" in t:
        return "Loan return"
    if "loan" in t:
        return "Loan"
    if "free" in t:
        return "Free"
    if parse_fee(type_str) is not None:
        return "Fee"
    return "Unknown"


def clean(raw):
    docs = []
    for team_entries in raw.values():  # team_entries = list of player objects for one team
        for entry in team_entries:     # entry = single player object with "player" and "transfers"
            player = entry["player"]
            for move in entry["transfers"]:
                out_t, in_t = move["teams"]["out"], move["teams"]["in"]
                docs.append({
                    "player_id": player["id"],
                    "player_name": player["name"],
                    "date": move["date"],
                    "year": int(move["date"][:4]) if move.get("date") else None,
                    "type_raw": move["type"],
                    "type": classify(move["type"]),
                    "fee_eur": parse_fee(move["type"]),
                    "from_id": out_t["id"], "from_name": out_t["name"],
                    "to_id": in_t["id"], "to_name": in_t["name"],
                    "from_top10": out_t["id"] in TOP_CLUBS,
                    "to_top10": in_t["id"] in TOP_CLUBS,
                })
    return docs


# ---------- 3. load into Mongo (upsert so reruns and top10-to-top10 deals don't duplicate) ----------
def load():
    with open(CACHE_FILE) as f:
        docs = clean(json.load(f))
    col = MongoClient(MONGO_URI)[DB_NAME][COLLECTION]
    ops = [
        UpdateOne(
            {k: d[k] for k in ("player_id", "date", "from_id", "to_id")},
            {"$set": d},
            upsert=True,
        )
        for d in docs
    ]
    if ops:
        res = col.bulk_write(ops)
        print(f"Upserted {res.upserted_count}, updated {res.modified_count}")
    col.create_index([("from_id", 1), ("to_id", 1)])
    print(f"Collection now has {col.count_documents({})} transfers")


# ---------- 4. basic stats ----------
def stats():
    col = MongoClient(MONGO_URI)[DB_NAME][COLLECTION]
    print("Total transfers:", col.count_documents({}))

    print("\nBy type:")
    for r in col.aggregate([{"$group": {"_id": "$type", "n": {"$sum": 1}}}, {"$sort": {"n": -1}}]):
        print(f"  {r['_id']}: {r['n']}")

    print("\nIn / out / net spend per top club (disclosed fees only):")
    for tid, name in TOP_CLUBS.items():
        n_in = col.count_documents({"to_id": tid})
        n_out = col.count_documents({"from_id": tid})
        spent = next(col.aggregate([{"$match": {"to_id": tid}},
                                    {"$group": {"_id": None, "s": {"$sum": "$fee_eur"}}}]), {"s": 0})["s"]
        earned = next(col.aggregate([{"$match": {"from_id": tid}},
                                     {"$group": {"_id": None, "s": {"$sum": "$fee_eur"}}}]), {"s": 0})["s"]
        print(f"  {name:22} in {n_in:4}  out {n_out:4}  spent €{spent/1e6:7.1f}M  "
              f"earned €{earned/1e6:7.1f}M  net €{(earned-spent)/1e6:7.1f}M")

    print("\nTransfers per year:")
    for r in col.aggregate([{"$group": {"_id": "$year", "n": {"$sum": 1}}}, {"$sort": {"_id": 1}}]):
        print(f"  {r['_id']}: {r['n']}")

    print("\nBusiest club pairs (either direction):")
    pipeline = [
        {"$project": {"pair": {"$cond": [{"$lt": ["$from_name", "$to_name"]},
                                         ["$from_name", "$to_name"], ["$to_name", "$from_name"]]}}},
        {"$group": {"_id": "$pair", "n": {"$sum": 1}}},
        {"$sort": {"n": -1}}, {"$limit": 10},
    ]
    for r in col.aggregate(pipeline):
        print(f"  {r['_id'][0]} <-> {r['_id'][1]}: {r['n']}")

    print("\nBiggest disclosed fees:")
    for d in col.find({"fee_eur": {"$ne": None}}).sort("fee_eur", -1).limit(10):
        print(f"  €{d['fee_eur']/1e6:.1f}M  {d['player_name']}: {d['from_name']} -> {d['to_name']} ({d['date']})")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"fetch": fetch, "load": load, "stats": stats}.get(cmd, lambda: print(__doc__))()
