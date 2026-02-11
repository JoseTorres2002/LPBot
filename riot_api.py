import requests
import os
import time
from dotenv import load_dotenv
from urllib.parse import quote

load_dotenv()
RIOT_API_KEY = os.getenv("RIOT_API_KEY")

# -----------------------------
# Map platform -> match routing
# -----------------------------
def get_match_region(platform_region):
    if platform_region in ["na1", "br1", "la1", "la2"]:
        return "americas"
    elif platform_region in ["euw1", "eun1", "tr1", "ru"]:
        return "europe"
    elif platform_region in ["kr", "jp1"]:
        return "asia"
    else:
        return "americas"


# -----------------------------
# 1️⃣ Get summoner info by name (Summoner-v4)
# -----------------------------
def get_summoner_by_name(game_name, tag_line, region="na1"):
    """
    Returns summoner_id, puuid, summoner_name
    """
    url = f"https://{region}.api.riotgames.com/lol/summoner/v4/summoners/by-name/{quote(game_name)}"
    headers = {"X-Riot-Token": RIOT_API_KEY}
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        return data["id"], data["puuid"], data["name"]
    else:
        print(f"Summoner lookup failed ({game_name}#{tag_line}):", response.status_code, response.text)
        return None, None, None


# -----------------------------
# 2️⃣ Get Ranked Stats (League-v4)
# -----------------------------
def get_ranked_stats(summoner_id, region="na1"):
    url = f"https://{region}.api.riotgames.com/lol/league/v4/entries/by-summoner/{summoner_id}"
    headers = {"X-Riot-Token": RIOT_API_KEY}
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Ranked API Error ({summoner_id} in {region}):", response.status_code, response.text)
        return None
    return response.json()


# -----------------------------
# 3️⃣ Get recent matches (last 24h, Match-v5)
# -----------------------------
def get_recent_matches(puuid, platform_region="na1", count=20):
    match_region = get_match_region(platform_region)
    url = f"https://{match_region}.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?start=0&count={count}"
    headers = {"X-Riot-Token": RIOT_API_KEY}
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Match List Error ({puuid} in {match_region}):", response.status_code, response.text)
        return 0

    match_ids = response.json()
    games_last_24h = 0
    current_time = int(time.time() * 1000)
    twenty_four_hours = 24 * 60 * 60 * 1000

    for match_id in match_ids:
        match_url = f"https://{match_region}.api.riotgames.com/lol/match/v5/matches/{match_id}"
        match_response = requests.get(match_url, headers=headers)
        if match_response.status_code != 200:
            continue
        match_data = match_response.json()
        game_start = match_data["info"]["gameStartTimestamp"]
        if current_time - game_start <= twenty_four_hours:
            games_last_24h += 1

    return games_last_24h
