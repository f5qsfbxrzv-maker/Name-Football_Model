===================================================================
NCAA BASKETBALL ALGORITHMIC TRADING SYSTEM v3.2

INSTALLATION

Install Python 3.x

Install libraries: pip install pandas requests scipy tabulate

Create a folder named 'inputs' inside the project directory.

CONFIGURATION

Open 'data_engine.py'.

Paste your FREE API KEY from https://the-odds-api.com/
into the variable ODDS_API_KEY.

Open 'betting_engine.py' to adjust BANKROLL if needed (Default $1000).

HOW TO RUN

Open VS Code terminal in this folder.

Run: python main.py

The system will:

Download fresh stats from BartTorvik.

Download fresh odds from The Odds API.

Map team names.

Predict outcomes.

Calculate Kelly wagers.

Print the best bets to the screen.

FILES

main.py: The commander. Run this.

data_engine.py: Fetches data from the internet.

core_logic.py: Contains the prediction math and calibration.

betting_engine.py: Calculates money management.

inputs/: Folder where raw CSVs are stored.

final_picks.csv: The output file with your bets.

TROUBLESHOOTING

"Team Not Found": Add the team to TEAM_MAP in core_logic.py.

"API Error": Check your API Key in data_engine.py.
===================================================================
