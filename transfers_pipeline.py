"""
Pick the top clubs from API-Football league standings (by default the top 2
in each big 5 league, current season), fetch their transfers, cache them to JSON,
load them into MongoDB Atlas, and print some basic stats.

Setup:
    pip install requests pymongo python-dotenv
    Create a .env file next to this script (do NOT commit it):
        API_FOOTBALL_KEY=your_key
        MONGO_URI=mongodb+srv://user:pass@cluster.xxxxx.mongodb.net/

Run:
    python transfers_pipeline.py fetch    # 1 call per league + 1 per club, saves top_clubs.json and raw_transfers.json
    python transfers_pipeline.py fetch --season 2025 --per-league 3
    python transfers_pipeline.py fetch --leagues 39 --per-league 10   # top 10 of the Premier League
    python transfers_pipeline.py load     # pushes cleaned docs into MongoDB
    python transfers_pipeline.py stats    # runs basic stats on the DB
"""

import argparse
import json
import os
import re
import time

import requests
from dotenv import load_dotenv
from pymongo import MongoClient, UpdateOne

load_dotenv()

API_KEY = os.getenv("API_FOOTBALL_KEY")
MONGO_URI = os.getenv("MONGO_URI")
BASE_URL = "https://v3.football.api-sports.io"
CACHE_FILE = "raw_transfers.json"
DB_NAME = "SoccerDataVis"
COLLECTION = "transfers"

CLUBS_FILE = "top_clubs.json"


def current_season():
    """Football seasons start around August, so Dec 2026 is season 2026 and Mar 2027 is still 2026."""
    today = time.localtime()
    return today.tm_year if today.tm_mon >= 7 else today.tm_year - 1


# Defaults, all changeable from the command line (see the Run section at the top).
DEFAULT_LEAGUES = "39,140,135,78,61"  # API-Football IDs: Premier League, La Liga, Serie A, Bundesliga, Ligue 1
DEFAULT_PER_LEAGUE = 2


def api_get(endpoint, params):
    r = requests.get(f"{BASE_URL}/{endpoint}", headers={"x-apisports-key": API_KEY}, params=params)
    data = r.json()
    if data.get("errors"):
        raise RuntimeError(f"API error on /{endpoint} {params}: {data['errors']}")
    time.sleep(7)  # free tier is about 10 requests/minute
    return data["response"]


def pick_top_clubs(leagues, season, per_league):
    """Take the top clubs from each league's standings (one API call per league)."""
    print(f"Ranking clubs by season {season} standings")
    clubs = {}
    for league_id in leagues:
        resp = api_get("standings", {"league": league_id, "season": season})
        if not resp:
            print(f"League {league_id}: no standings for season {season}, skipping")
            continue
        league = resp[0]["league"]
        for row in league["standings"][0][:per_league]:
            clubs[row["team"]["id"]] = row["team"]["name"]
            print(f"{league['name']} #{row['rank']}: {row['team']['name']} (ID {row['team']['id']})")
    with open(CLUBS_FILE, "w") as f:
        json.dump(clubs, f)
    return clubs


def load_top_clubs():
    """Read the clubs picked during fetch, so load and stats need no API calls."""
    with open(CLUBS_FILE) as f:
        return {int(k): v for k, v in json.load(f).items()}


# ---------- 1. fetch (hits the API once per club, then caches) ----------
def fetch(args):
    leagues = [int(x) for x in args.leagues.split(",")]
    clubs = pick_top_clubs(leagues, args.season, args.per_league)
    print()
    raw = {}
    for team_id, name in clubs.items():
        try:
            raw[team_id] = api_get("transfers", {"team": team_id})
        except RuntimeError as e:
            print(f"{name}: {e}")
            continue
        print(f"{name}: {len(raw[team_id])} players")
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
    top = load_top_clubs()
    docs = []
    for entry in raw.values():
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
                "from_top10": out_t["id"] in top,
                "to_top10": in_t["id"] in top,
            })
    return docs


# ---------- 3. load into Mongo (upsert so reruns and top10-to-top10 deals don't duplicate) ----------
def load(args=None):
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
def stats(args=None):
    col = MongoClient(MONGO_URI)[DB_NAME][COLLECTION]
    print("Total transfers:", col.count_documents({}))

    print("\nBy type:")
    for r in col.aggregate([{"$group": {"_id": "$type", "n": {"$sum": 1}}}, {"$sort": {"n": -1}}]):
        print(f"  {r['_id']}: {r['n']}")

    print("\nIn / out / net spend per top club (disclosed fees only):")
    for tid, name in load_top_clubs().items():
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
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=["fetch", "load", "stats"])
    parser.add_argument("--leagues", default=DEFAULT_LEAGUES, help="comma separated API-Football league IDs")
    parser.add_argument("--season", type=int, default=current_season(), help="season to rank clubs by (default: current)")
    parser.add_argument("--per-league", type=int, default=DEFAULT_PER_LEAGUE, help="clubs to take from each league")
    args = parser.parse_args()
    {"fetch": fetch, "load": load, "stats": stats}[args.step](args)
