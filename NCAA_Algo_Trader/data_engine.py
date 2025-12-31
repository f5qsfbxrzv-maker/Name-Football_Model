import pandas as pd
import requests
import io
import os
import datetime

# ==========================================
#        NCAA DATA INGESTION ENGINE
# ==========================================

# --- CONFIGURATION ---
# GET FREE KEY: https://the-odds-api.com/
ODDS_API_KEY = "PASTE_YOUR_KEY_HERE"

def fetch_barttorvik_stats(year=2025):
    """Fetches advanced stats from BartTorvik for a specific year."""
    print(f"   > Fetching {year} Advanced Stats from BartTorvik...")
    url = f"https://barttorvik.com/trank.php?year={year}&csv=1"

    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        cols = [
            "Team", "Conf", "Record", "AdjOE", "AdjDE", "Barthag", "Rec2", "Wins", "Games",
            "Eff_FG_Off", "Eff_FG_Def", "TO_Off", "TO_Def", "ORB_Off", "ORB_Def",
            "FTR_Off", "FTR_Def", "2P_Off", "2P_Def", "3P_Off", "3P_Def", "Adj_Tempo",
            "WAB", "Postseason", "Seed", "Year"
        ]

        df = pd.read_csv(io.StringIO(response.text), header=None, names=cols)

        # Map to our model's variable names
        df_clean = df[['Team', 'AdjOE', 'AdjDE', 'Adj_Tempo']].rename(columns={
            'AdjOE': 'ORtg', 'AdjDE': 'DRtg', 'Adj_Tempo': 'Pace'
        })

        # Basic cleanup
        df_clean['Team'] = df_clean['Team'].str.replace(' NCAA', '', regex=False).str.strip()
        return df_clean

    except Exception as e:
        print(f"     [ERROR] Stats fetch failed: {e}")
        return None

def fetch_github_schedule():
    """Fetches the live 2024-25 schedule from Luke Benz GitHub."""
    print(f"   > Fetching 2024-25 Schedule from GitHub...")
    url = "https://raw.githubusercontent.com/lbenz730/ncaahoopR_data/master/2024-25/schedule.csv"

    try:
        response = requests.get(url)
        response.raise_for_status()
        df = pd.read_csv(io.StringIO(response.text))
        return df
    except Exception as e:
        print(f"     [ERROR] Schedule fetch failed: {e}")
        return None

def fetch_live_odds():
    """Fetches live odds from The Odds API."""
    if ODDS_API_KEY == "PASTE_YOUR_KEY_HERE":
        print("   [ERROR] No API Key provided in data_engine.py")
        return None

    print(f"   > Fetching Live Odds from The Odds API...")
    url = f'https://api.the-odds-api.com/v4/sports/basketball_ncaab/odds'
    params = {'api_key': ODDS_API_KEY, 'regions': 'us', 'markets': 'h2h', 'oddsFormat': 'american'}

    try:
        response = requests.get(url, params=params)
        odds_json = response.json()
        games = []

        for game in odds_json:
            if not game['bookmakers']: continue
            market = game['bookmakers'][0]['markets'][0]
            home, away = game['home_team'], game['away_team']

            # Find outcomes safely
            h_price = None
            a_price = None

            for outcome in market['outcomes']:
                if outcome['name'] == home:
                    h_price = outcome['price']
                elif outcome['name'] == away:
                    a_price = outcome['price']

            if h_price and a_price:
                games.append({
                    'Home Team': home, 'Away Team': away, 'Bet_Type': 'Sportsbook',
                    'Home_Moneyline': h_price, 'Away_Moneyline': a_price,
                    'Date': game['commence_time']
                })
        return pd.DataFrame(games)
    except Exception as e:
        print(f"     [ERROR] Odds fetch failed: {e}")
        return None

def run_ingestion():
    print("--- STARTING DATA INGESTION ---")

    # Ensure inputs directory exists
    if not os.path.exists('inputs'):
        os.makedirs('inputs')

    # 1. Stats
    df_stats = fetch_barttorvik_stats(2025)
    if df_stats is not None:
        df_stats.to_csv("inputs/current_stats.csv", index=False)
        print(f"     [SAVED] inputs/current_stats.csv")

    # 2. Schedule
    df_sched = fetch_github_schedule()
    if df_sched is not None:
        df_sched.to_csv("inputs/ncaa_schedule_2025.csv", index=False)
        print(f"     [SAVED] inputs/ncaa_schedule_2025.csv")

    # 3. Odds
    df_odds = fetch_live_odds()
    if df_odds is not None:
        df_odds.to_csv("inputs/todays_odds.csv", index=False)
        print(f"     [SAVED] inputs/todays_odds.csv")

    print("--- INGESTION COMPLETE ---")

if __name__ == "__main__":
    run_ingestion()
