import pandas as pd
import numpy as np

# --- BETTING PARAMS ---
MIN_EDGE = 0.075
UNDERDOG_MIN_EDGE = 0.15
KELLY_FRACTION = 0.25
BANKROLL = 1000  # Default, can be overridden
COMMISSION = 0.02 # For Robinhood/Kalshi

def american_to_prob(odds):
    try:
        odds = float(odds)
        if odds > 0: return 100 / (odds + 100)
        else: return abs(odds) / (abs(odds) + 100)
    except: return np.nan

def american_to_decimal(odds):
    try:
        odds = float(odds)
        if odds > 0: return (odds / 100) + 1
        else: return (100 / abs(odds)) + 1
    except: return np.nan

def calculate_kelly(row):
    b = row['Decimal_Odds'] - 1
    p = row['Model_Prob']
    q = 1 - p
    if b <= 0: return 0
    f = ((b * p) - q) / b
    return max(0, f * KELLY_FRACTION)

def calculate_bets(df):
    print("   > Calculating Edges and Wagers...")

    # 1. Detect Mode & Calculate Market Probabilities
    if df['Bet_Type'].iloc[0] == 'Sportsbook':
        df['Raw_Prob_H'] = df['Home_Moneyline'].apply(american_to_prob)
        df['Raw_Prob_A'] = df['Away_Moneyline'].apply(american_to_prob)

        # Decimal Odds for Kelly
        df.loc[df['Home_Moneyline']!=0, 'Decimal_Odds_H'] = df['Home_Moneyline'].apply(american_to_decimal)
        df.loc[df['Away_Moneyline']!=0, 'Decimal_Odds_A'] = df['Away_Moneyline'].apply(american_to_decimal)

    elif df['Bet_Type'].iloc[0] == 'Robinhood':
        df['Raw_Prob_H'] = pd.to_numeric(df['Home_Implied_Prob'], errors='coerce')
        df['Raw_Prob_A'] = pd.to_numeric(df['Away_Implied_Prob'], errors='coerce')

        # Decimal Odds (Inverse of Cost + Commission)
        df['Decimal_Odds_H'] = 1.0 / (df['Raw_Prob_H'] * (1 + COMMISSION))
        df['Decimal_Odds_A'] = 1.0 / (df['Raw_Prob_A'] * (1 + COMMISSION))

    # 2. De-Vig (Get Fair Market Prob)
    df['Overround'] = df['Raw_Prob_H'] + df['Raw_Prob_A']
    df['Fair_Prob_Home'] = df['Raw_Prob_H'] / df['Overround']
    df['Fair_Prob_Away'] = df['Raw_Prob_A'] / df['Overround']

    # 3. Calculate Edge
    df['Edge_Home'] = df['Model_Win_Prob_Home'] - df['Fair_Prob_Home']
    df['Edge_Away'] = df['Model_Win_Prob_Away'] - df['Fair_Prob_Away']

    # 4. Determine Wagers
    df['Bet_Team'] = 'No Bet'
    df['Wager'] = 0.0
    df['Decimal_Odds'] = 0.0
    df['Model_Prob'] = 0.0

    # Thresholds
    home_thresh = np.where(df['Fair_Prob_Home'] < 0.40, UNDERDOG_MIN_EDGE, MIN_EDGE)
    away_thresh = np.where(df['Fair_Prob_Away'] < 0.40, UNDERDOG_MIN_EDGE, MIN_EDGE)

    # Home Logic
    mask_h = df['Edge_Home'] > home_thresh
    df.loc[mask_h, 'Bet_Team'] = df['Home Team']
    df.loc[mask_h, 'Decimal_Odds'] = df['Decimal_Odds_H']
    df.loc[mask_h, 'Model_Prob'] = df['Model_Win_Prob_Home']

    # Away Logic
    mask_a = df['Edge_Away'] > away_thresh
    df.loc[mask_a, 'Bet_Team'] = df['Away Team']
    df.loc[mask_a, 'Decimal_Odds'] = df['Decimal_Odds_A']
    df.loc[mask_a, 'Model_Prob'] = df['Model_Win_Prob_Away']

    # Kelly Calc
    active_bets = df['Bet_Team'] != 'No Bet'
    if active_bets.any():
        df.loc[active_bets, 'Kelly_Fraction'] = df[active_bets].apply(calculate_kelly, axis=1)
        df.loc[active_bets, 'Wager'] = df.loc[active_bets, 'Kelly_Fraction'] * BANKROLL

        # Cap Wager
        df['Wager'] = df['Wager'].clip(upper=BANKROLL * 0.25).round(2)

    return df
