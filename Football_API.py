import requests

API_KEY = "INSET API KEY HERE"
BASE_URL = "https://v3.football.api-sports.io"

import requests

API_KEY = "YOUR_API_KEY_HERE"
BASE_URL = "https://v3.football.api-sports.io"

headers = {
    "x-apisports-key": API_KEY
}

# Search for a team ID by name
response = requests.get(
    f"{BASE_URL}/teams",
    headers=headers,
    params={"search": "Arsenal"}
)
import requests

API_KEY = "YOUR_API_KEY_HERE"
BASE_URL = "https://v3.football.api-sports.io"

headers = {
    "x-apisports-key": API_KEY
}

# Fetch all recorded transfers involving Arsenal (ID: 42)
response = requests.get(
    f"{BASE_URL}/transfers",
    headers=headers,
    params={"team": 42}
)

data = response.json()

# Check for API or rate-limit errors
if data.get("errors"):
    print("API Error:", data["errors"])
else:
    for entry in data["response"]:
        player_name = entry["player"]["name"]
        for move in entry["transfers"]:
            print(
                f"{move['date']} | {player_name}: "
                f"{move['teams']['out']['name']} -> {move['teams']['in']['name']} "
                f"({move['type']})"
            )
data = response.json()
for item in data["response"]:
    team = item["team"]
    print(f"ID: {team['id']} | Name: {team['name']} | Country: {team['country']}")
