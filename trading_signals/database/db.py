"""
Database Module for Watchlist Management

This module handles all SQLite database operations for managing
your stock watchlist. It provides simple functions to add, remove,
and list stocks in your watchlist.

SQLite is a lightweight database that stores data in a single file.
It's perfect for this use case because:
- No separate database server needed
- Data persists between program runs
- Built into Python (no extra installation)

Example usage:
    from database.db import WatchlistDB

    # Create a database connection
    db = WatchlistDB()

    # Add stocks to your watchlist
    db.add_stock("NVDA")
    db.add_stock("AAPL")

    # Get all stocks in your watchlist
    stocks = db.get_all_stocks()
    print(stocks)  # ['NVDA', 'AAPL']

    # Remove a stock
    db.remove_stock("AAPL")
"""

import sqlite3
from datetime import datetime
from typing import List, Optional
import sys
import os

# Add the parent directory to the path so we can import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATABASE_PATH, DEFAULT_WATCHLIST


class WatchlistDB:
    """
    A class to manage the stock watchlist database.

    This class handles all database operations including:
    - Creating the database and tables
    - Adding stocks to the watchlist
    - Removing stocks from the watchlist
    - Listing all stocks in the watchlist
    - Initializing with default stocks

    Attributes:
        db_path: Path to the SQLite database file
    """

    def __init__(self, db_path: str = None):
        """
        Initialize the database connection.

        Args:
            db_path: Optional custom path for the database file.
                    If not provided, uses the path from config.py

        Example:
            >>> db = WatchlistDB()  # Uses default path
            >>> db = WatchlistDB("/path/to/my/database.db")  # Custom path
        """
        # Use the provided path or default from config
        self.db_path = db_path or str(DATABASE_PATH)

        # Ensure the data directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        # Create the tables if they don't exist
        self._create_tables()

    def _get_connection(self) -> sqlite3.Connection:
        """
        Get a database connection.

        This creates a new connection each time to be thread-safe.
        SQLite connections shouldn't be shared between threads.

        Returns:
            A SQLite connection object
        """
        # Connect to the database (creates the file if it doesn't exist)
        conn = sqlite3.connect(self.db_path)

        # Return rows as dictionaries instead of tuples (more readable)
        conn.row_factory = sqlite3.Row

        return conn

    def _create_tables(self):
        """
        Create the database tables if they don't exist.

        This method sets up the database schema. It's called automatically
        when you create a WatchlistDB instance.

        The watchlist table stores:
        - id: Unique identifier for each record
        - symbol: The stock ticker symbol (e.g., "NVDA")
        - added_at: When the stock was added to the watchlist
        - notes: Optional notes about the stock
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        # Create the watchlist table
        # IF NOT EXISTS means it won't error if the table already exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS watchlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT UNIQUE NOT NULL,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notes TEXT
            )
        """)

        # Commit the changes and close the connection
        conn.commit()
        conn.close()

    def add_stock(self, symbol: str, notes: str = None) -> dict:
        """
        Add a stock to the watchlist.

        Args:
            symbol: The stock ticker symbol (e.g., "NVDA")
            notes: Optional notes about why you're watching this stock

        Returns:
            A dictionary with:
            - success: True if added, False if already exists
            - message: A description of what happened
            - symbol: The normalized symbol (uppercase)

        Example:
            >>> db = WatchlistDB()
            >>> result = db.add_stock("nvda", "AI leader")
            >>> print(result)
            {'success': True, 'message': 'Added NVDA to watchlist', 'symbol': 'NVDA'}
        """
        # Normalize the symbol to uppercase
        symbol = symbol.upper().strip()

        if not symbol:
            return {
                "success": False,
                "message": "Symbol cannot be empty",
                "symbol": None
            }

        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            # Try to insert the stock
            # UNIQUE constraint on symbol prevents duplicates
            cursor.execute(
                "INSERT INTO watchlist (symbol, notes) VALUES (?, ?)",
                (symbol, notes)
            )
            conn.commit()

            return {
                "success": True,
                "message": f"Added {symbol} to watchlist",
                "symbol": symbol
            }

        except sqlite3.IntegrityError:
            # This error occurs if the symbol already exists (UNIQUE constraint)
            return {
                "success": False,
                "message": f"{symbol} is already in watchlist",
                "symbol": symbol
            }

        finally:
            conn.close()

    def remove_stock(self, symbol: str) -> dict:
        """
        Remove a stock from the watchlist.

        Args:
            symbol: The stock ticker symbol to remove

        Returns:
            A dictionary with:
            - success: True if removed, False if not found
            - message: A description of what happened
            - symbol: The normalized symbol (uppercase)

        Example:
            >>> db = WatchlistDB()
            >>> result = db.remove_stock("NVDA")
            >>> print(result)
            {'success': True, 'message': 'Removed NVDA from watchlist', 'symbol': 'NVDA'}
        """
        symbol = symbol.upper().strip()

        conn = self._get_connection()
        cursor = conn.cursor()

        # Delete the stock from the watchlist
        cursor.execute("DELETE FROM watchlist WHERE symbol = ?", (symbol,))
        conn.commit()

        # Check if any row was actually deleted
        # rowcount tells us how many rows were affected
        if cursor.rowcount > 0:
            result = {
                "success": True,
                "message": f"Removed {symbol} from watchlist",
                "symbol": symbol
            }
        else:
            result = {
                "success": False,
                "message": f"{symbol} was not in watchlist",
                "symbol": symbol
            }

        conn.close()
        return result

    def get_all_stocks(self) -> List[str]:
        """
        Get all stock symbols in the watchlist.

        Returns:
            A list of stock symbols (e.g., ["NVDA", "AAPL", "MSFT"])

        Example:
            >>> db = WatchlistDB()
            >>> stocks = db.get_all_stocks()
            >>> print(stocks)
            ['NVDA', 'PLTR', 'MSFT', ...]
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        # Select all symbols, ordered alphabetically
        cursor.execute("SELECT symbol FROM watchlist ORDER BY symbol")

        # Extract just the symbol string from each row
        stocks = [row['symbol'] for row in cursor.fetchall()]

        conn.close()
        return stocks

    def get_stock_details(self, symbol: str) -> Optional[dict]:
        """
        Get details about a specific stock in the watchlist.

        Args:
            symbol: The stock ticker symbol

        Returns:
            A dictionary with stock details, or None if not found

        Example:
            >>> db = WatchlistDB()
            >>> details = db.get_stock_details("NVDA")
            >>> print(details)
            {'symbol': 'NVDA', 'added_at': '2024-01-15 10:30:00', 'notes': 'AI leader'}
        """
        symbol = symbol.upper().strip()

        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT symbol, added_at, notes FROM watchlist WHERE symbol = ?",
            (symbol,)
        )

        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                "symbol": row['symbol'],
                "added_at": row['added_at'],
                "notes": row['notes']
            }
        return None

    def is_in_watchlist(self, symbol: str) -> bool:
        """
        Check if a stock is in the watchlist.

        Args:
            symbol: The stock ticker symbol

        Returns:
            True if the stock is in the watchlist, False otherwise

        Example:
            >>> db = WatchlistDB()
            >>> db.is_in_watchlist("NVDA")
            True
        """
        symbol = symbol.upper().strip()

        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT 1 FROM watchlist WHERE symbol = ?",
            (symbol,)
        )

        result = cursor.fetchone() is not None
        conn.close()

        return result

    def count_stocks(self) -> int:
        """
        Count the number of stocks in the watchlist.

        Returns:
            The number of stocks in the watchlist

        Example:
            >>> db = WatchlistDB()
            >>> db.count_stocks()
            11
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) as count FROM watchlist")
        count = cursor.fetchone()['count']

        conn.close()
        return count

    def clear_watchlist(self) -> int:
        """
        Remove all stocks from the watchlist.

        WARNING: This deletes ALL stocks! Use with caution.

        Returns:
            The number of stocks that were removed

        Example:
            >>> db = WatchlistDB()
            >>> removed = db.clear_watchlist()
            >>> print(f"Removed {removed} stocks")
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        # First count how many we're about to delete
        cursor.execute("SELECT COUNT(*) as count FROM watchlist")
        count = cursor.fetchone()['count']

        # Delete all rows
        cursor.execute("DELETE FROM watchlist")
        conn.commit()
        conn.close()

        return count

    def initialize_default_watchlist(self) -> dict:
        """
        Add the default stocks to the watchlist.

        This uses the DEFAULT_WATCHLIST from config.py.
        Stocks that are already in the watchlist are skipped.

        Returns:
            A dictionary with:
            - added: List of symbols that were added
            - skipped: List of symbols that were already present
            - total: Total count in watchlist after initialization

        Example:
            >>> db = WatchlistDB()
            >>> result = db.initialize_default_watchlist()
            >>> print(f"Added {len(result['added'])} stocks")
        """
        added = []
        skipped = []

        for symbol in DEFAULT_WATCHLIST:
            result = self.add_stock(symbol)
            if result['success']:
                added.append(symbol)
            else:
                skipped.append(symbol)

        return {
            "added": added,
            "skipped": skipped,
            "total": self.count_stocks()
        }


# ============================================================
# TESTING - Run this file directly to test the functions
# ============================================================
if __name__ == "__main__":
    print("Testing Watchlist Database")
    print("=" * 50)

    # Create a test database (using default path)
    db = WatchlistDB()

    print("\n1. Initializing with default watchlist...")
    result = db.initialize_default_watchlist()
    print(f"   Added: {len(result['added'])} stocks")
    print(f"   Skipped: {len(result['skipped'])} stocks")
    print(f"   Total in watchlist: {result['total']}")

    print("\n2. Listing all stocks...")
    stocks = db.get_all_stocks()
    print(f"   {', '.join(stocks)}")

    print("\n3. Checking if NVDA is in watchlist...")
    is_present = db.is_in_watchlist("NVDA")
    print(f"   NVDA in watchlist: {is_present}")

    print("\n4. Getting details for NVDA...")
    details = db.get_stock_details("NVDA")
    if details:
        print(f"   Symbol: {details['symbol']}")
        print(f"   Added: {details['added_at']}")
    else:
        print("   NVDA not found")

    print("\n5. Adding a new stock (TEST)...")
    result = db.add_stock("TEST", "This is a test stock")
    print(f"   {result['message']}")

    print("\n6. Removing the test stock...")
    result = db.remove_stock("TEST")
    print(f"   {result['message']}")

    print("\n" + "=" * 50)
    print("Testing complete!")
    print(f"Database location: {db.db_path}")
