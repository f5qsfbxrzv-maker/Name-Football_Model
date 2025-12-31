import pandas as pd
import os
from data_engine import run_ingestion
from core_logic import clean_team_names, predict_games
from betting_engine import calculate_bets

def main():
    print("==========================================")
    print("   NCAA BASKETBALL ALGO TRADER v3.2")
    print("==========================================\n")

    # 1. Ingest Data
    print("--- STEP 1: DATA INGESTION ---")
    run_ingestion() # Runs the fetchers

    # 2. Load Data
    print("\n--- STEP 2: LOADING DATA ---")
    try:
        # Create inputs directory if it doesn't exist
        if not os.path.exists('inputs'):
            os.makedirs('inputs')
            print("Created 'inputs' directory (if missing).")

        df_odds = pd.read_csv("inputs/todays_odds.csv")
        df_stats = pd.read_csv("inputs/current_stats.csv")
        # Schedule is optional for now, but loaded for future fatigue features
        # df_sched = pd.read_csv("inputs/ncaa_schedule_2025.csv")
        print("Data loaded successfully.")
    except FileNotFoundError as e:
        print(f"CRITICAL ERROR: Missing input file. {e}")
        print("Ensure 'data_engine.py' ran successfully.")
        return

    # 3. Clean Data
    print("--- STEP 3: CLEANING & MAPPING ---")
    df_odds = clean_team_names(df_odds, 'Home Team')
    df_odds = clean_team_names(df_odds, 'Away Team')
    df_stats = clean_team_names(df_stats, 'Team')
    print("Team names standardized.")

    # 4. Predict
    print("--- STEP 4: PREDICTION ---")
    df_preds = predict_games(df_odds, df_stats)

    if df_preds.empty:
        print("No valid games to analyze.")
        return

    # 5. Bet Calculation
    print("--- STEP 5: CALCULATING BETS ---")
    df_final = calculate_bets(df_preds)

    # 6. Reporting
    bets = df_final[df_final['Wager'] > 0].copy()

    print("\n==========================================")
    print(f"   RECOMMENDED BETS ({len(bets)})")
    print("==========================================")

    if not bets.empty:
        # Select columns to display
        cols = ['Home Team', 'Away Team', 'Bet_Team', 'Edge_Home', 'Edge_Away', 'Wager', 'Decimal_Odds']

        # Check which columns exist before printing to avoid errors
        existing_cols = [c for c in cols if c in bets.columns]
        print(bets[existing_cols].to_markdown(index=False, floatfmt=".2f"))

        # Save Results
        bets.to_csv("final_picks.csv", index=False)
        df_final.to_csv("full_analysis.csv", index=False)
        print("\n[SAVED] 'final_picks.csv' and 'full_analysis.csv'")
    else:
        print("No bets met the edge criteria today.")

if __name__ == "__main__":
    main()
