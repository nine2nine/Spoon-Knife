#!/usr/bin/env python3
"""
Trading Signals App - Main Entry Point

This is the main file that runs the Trading Signals application.
It starts the Telegram bot which allows you to:
- Check stock prices
- Monitor your watchlist
- Add/remove stocks from your watchlist

How to run:
    python main.py

Before running:
1. Install dependencies: pip install -r requirements.txt
2. Create .env file with your Telegram bot token
3. Run: python main.py

For more information, see README.md
"""

import sys
import os

# Add the current directory to the Python path
# This ensures all imports work correctly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.telegram_bot import run_bot
from database.db import WatchlistDB
from market_data.fetcher import get_stock_quote, format_quote_message


def print_banner():
    """Print a nice startup banner."""
    banner = """
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║           📈 TRADING SIGNALS APP 📈                      ║
║                                                          ║
║   Track stocks • Get alerts • Make better decisions      ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """
    print(banner)


def check_setup():
    """
    Check if the app is properly configured.

    Returns True if everything is set up, False otherwise.
    """
    from config import TELEGRAM_BOT_TOKEN

    issues = []

    # Check for bot token
    if not TELEGRAM_BOT_TOKEN:
        issues.append("❌ TELEGRAM_BOT_TOKEN not set in .env file")

    if issues:
        print("\n⚠️  Setup Issues Found:")
        print("-" * 40)
        for issue in issues:
            print(f"  {issue}")
        print("-" * 40)
        print("\nTo fix:")
        print("1. Copy .env.example to .env")
        print("2. Add your Telegram bot token to .env")
        print("3. Run this script again")
        print()
        return False

    return True


def test_market_data():
    """
    Quick test to verify market data is working.

    This fetches a quote for a well-known stock to ensure
    the yfinance connection is working.
    """
    print("\n📊 Testing market data connection...")

    test_symbol = "AAPL"  # Apple - a reliable test stock
    quote = get_stock_quote(test_symbol)

    if quote.get('error'):
        print(f"   ⚠️  Warning: Could not fetch {test_symbol}: {quote['error']}")
        print("   Market data may be unavailable or delayed.")
    else:
        print(f"   ✅ Market data OK: {format_quote_message(quote)}")


def show_watchlist_summary():
    """
    Show a summary of the current watchlist.
    """
    db = WatchlistDB()

    # Initialize with defaults if empty
    stocks = db.get_all_stocks()
    if not stocks:
        print("\n📋 Initializing watchlist with default stocks...")
        result = db.initialize_default_watchlist()
        print(f"   Added {len(result['added'])} stocks")
        stocks = db.get_all_stocks()

    print(f"\n📋 Watchlist: {len(stocks)} stocks")
    print(f"   {', '.join(stocks)}")


def main():
    """
    Main function - the entry point of the application.

    This function:
    1. Prints a welcome banner
    2. Checks the setup
    3. Tests market data connection
    4. Shows watchlist summary
    5. Starts the Telegram bot
    """
    print_banner()

    # Check if everything is configured
    if not check_setup():
        print("Please fix the setup issues above and try again.")
        sys.exit(1)

    # Test market data connection
    test_market_data()

    # Show watchlist summary
    show_watchlist_summary()

    # Start the bot
    print("\n" + "=" * 50)
    print("🚀 Starting Telegram bot...")
    print("=" * 50)

    try:
        run_bot()
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down... Goodbye!")
        sys.exit(0)


# ============================================================
# RUN THE APP
# ============================================================
# This code runs when you execute: python main.py

if __name__ == "__main__":
    main()
