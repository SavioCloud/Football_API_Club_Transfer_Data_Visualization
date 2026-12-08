import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_FOOTBALL_KEY")
BASE_URL = os.getenv("BASE_URL", "https://v3.football.api-sports.io")

if not API_KEY or API_KEY == "your_api_key_here":
    raise ValueError("API_FOOTBALL_KEY not set in .env file")

headers = {
    "x-apisports-key": API_KEY
}


def search_team(team_name: str):
    """Search for a team ID by name."""
    response = requests.get(
        f"{BASE_URL}/teams",
        headers=headers,
        params={"search": team_name}
    )
    return response.json()


def get_transfers(team_id: int):
    """Fetch all recorded transfers involving a team."""
    response = requests.get(
        f"{BASE_URL}/transfers",
        headers=headers,
        params={"team": team_id}
    )
    return response.json()


def print_transfers(data: dict):
    """Pretty-print transfer data."""
    if data.get("errors"):
        print("API Error:", data["errors"])
        return

    for entry in data["response"]:
        player_name = entry["player"]["name"]
        for move in entry["transfers"]:
            print(
                f"{move['date']} | {player_name}: "
                f"{move['teams']['out']['name']} -> {move['teams']['in']['name']} "
                f"({move['type']})"
            )


def print_teams(data: dict):
    """Pretty-print team search results."""
    for item in data["response"]:
        team = item["team"]
        print(f"ID: {team['id']} | Name: {team['name']} | Country: {team['country']}")


if __name__ == "__main__":
    # Example usage:
    # 1. Search for a team to get its ID
    # team_data = search_team("Arsenal")
    # print_teams(team_data)

    # 2. Fetch transfers for a team (Arsenal = 42)
    # transfer_data = get_transfers(42)
    # print_transfers(transfer_data)

    print("Football_API.py - Import functions and use in your own scripts.")
    print("Set API_FOOTBALL_KEY in .env file before running.")