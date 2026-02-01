"""
Configuration Settings for Trading Signals App

This file contains all the settings for the app in one place.
You can modify these values to customize the app's behavior.

IMPORTANT: Never commit your actual Telegram bot token to git!
Use environment variables or a .env file instead.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================
# This loads settings from a .env file if it exists
# The .env file should contain: TELEGRAM_BOT_TOKEN=your_token_here
load_dotenv()


# ============================================================
# PATH SETTINGS
# ============================================================
# Get the directory where this config file is located
BASE_DIR = Path(__file__).parent

# Where to store the SQLite database file
DATABASE_PATH = BASE_DIR / "data" / "watchlist.db"


# ============================================================
# TELEGRAM BOT SETTINGS
# ============================================================
# Your Telegram bot token from @BotFather
# Get one by messaging @BotFather on Telegram and using /newbot
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")


# ============================================================
# DEFAULT WATCHLIST
# ============================================================
# These stocks will be added to the database when you first run the app
# You can add or remove stocks later using the bot commands
DEFAULT_WATCHLIST = [
    "NVDA",   # NVIDIA - AI/GPU leader
    "PLTR",   # Palantir - Data analytics
    "MSFT",   # Microsoft - Tech giant
    "MU",     # Micron - Memory chips
    "AMD",    # AMD - CPU/GPU manufacturer
    "AMZN",   # Amazon - E-commerce/cloud
    "CRWD",   # CrowdStrike - Cybersecurity
    "TSLA",   # Tesla - Electric vehicles
    "DIS",    # Disney - Entertainment
    "KO",     # Coca-Cola - Beverages
    "BYND",   # Beyond Meat - Plant-based food
]


# ============================================================
# MARKET DATA SETTINGS
# ============================================================
# How many days of historical data to fetch by default
DEFAULT_HISTORY_DAYS = 30

# Yahoo Finance data period options: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
DEFAULT_PERIOD = "1mo"

# Data interval options: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
DEFAULT_INTERVAL = "1d"


# ============================================================
# DISPLAY SETTINGS
# ============================================================
# How many decimal places to show for prices
PRICE_DECIMALS = 2

# How many decimal places to show for percentages
PERCENT_DECIMALS = 2
