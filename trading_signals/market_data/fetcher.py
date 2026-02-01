"""
Market Data Fetcher Module

This module uses yfinance to fetch stock market data from Yahoo Finance.
It provides simple functions to get stock prices and information.

Example usage:
    from market_data.fetcher import get_stock_quote, get_stock_info

    # Get current price and daily change
    quote = get_stock_quote("NVDA")
    print(f"NVDA: ${quote['price']} ({quote['change_percent']}%)")

    # Get detailed stock information
    info = get_stock_info("NVDA")
    print(f"Company: {info['name']}")
"""

import yfinance as yf
from typing import Optional
import sys
import os

# Add the parent directory to the path so we can import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import PRICE_DECIMALS, PERCENT_DECIMALS, DEFAULT_PERIOD, DEFAULT_INTERVAL


def get_stock_quote(symbol: str) -> dict:
    """
    Get the current quote for a stock symbol.

    This function fetches the latest price data for a stock,
    including the current price and daily change.

    Args:
        symbol: The stock ticker symbol (e.g., "NVDA", "AAPL")

    Returns:
        A dictionary containing:
        - symbol: The stock symbol
        - price: Current price
        - change: Dollar change from previous close
        - change_percent: Percentage change from previous close
        - previous_close: Yesterday's closing price
        - volume: Trading volume
        - error: Error message if something went wrong (None if successful)

    Example:
        >>> quote = get_stock_quote("NVDA")
        >>> print(f"Price: ${quote['price']}")
    """
    try:
        # Create a Ticker object for the stock
        # This is yfinance's main way to access stock data
        ticker = yf.Ticker(symbol)

        # Get the fast_info which contains current price data
        # This is faster than getting the full info
        info = ticker.fast_info

        # Get current price - try multiple methods as yfinance can be inconsistent
        current_price = None
        previous_close = None

        # Method 1: Try fast_info
        try:
            current_price = info.last_price
            previous_close = info.previous_close
        except (AttributeError, KeyError):
            pass

        # Method 2: If fast_info failed, try getting recent history
        if current_price is None:
            hist = ticker.history(period="2d")
            if not hist.empty:
                current_price = hist['Close'].iloc[-1]
                if len(hist) > 1:
                    previous_close = hist['Close'].iloc[-2]

        # If we still don't have a price, return an error
        if current_price is None:
            return {
                "symbol": symbol.upper(),
                "price": None,
                "change": None,
                "change_percent": None,
                "previous_close": None,
                "volume": None,
                "error": f"Could not fetch price for {symbol}"
            }

        # Calculate the change from previous close
        if previous_close and previous_close > 0:
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100
        else:
            change = 0
            change_percent = 0

        # Get volume if available
        try:
            volume = info.last_volume
        except (AttributeError, KeyError):
            volume = None

        # Return the quote data with proper formatting
        return {
            "symbol": symbol.upper(),
            "price": round(current_price, PRICE_DECIMALS),
            "change": round(change, PRICE_DECIMALS),
            "change_percent": round(change_percent, PERCENT_DECIMALS),
            "previous_close": round(previous_close, PRICE_DECIMALS) if previous_close else None,
            "volume": volume,
            "error": None
        }

    except Exception as e:
        # If anything goes wrong, return an error response
        return {
            "symbol": symbol.upper(),
            "price": None,
            "change": None,
            "change_percent": None,
            "previous_close": None,
            "volume": None,
            "error": str(e)
        }


def get_stock_info(symbol: str) -> dict:
    """
    Get detailed information about a stock.

    This function fetches comprehensive information about a company,
    including its name, sector, market cap, and more.

    Args:
        symbol: The stock ticker symbol (e.g., "NVDA", "AAPL")

    Returns:
        A dictionary containing:
        - symbol: The stock symbol
        - name: Company name
        - sector: Business sector (e.g., "Technology")
        - industry: Specific industry
        - market_cap: Market capitalization in dollars
        - market_cap_formatted: Market cap as readable string (e.g., "1.5T")
        - currency: Trading currency
        - exchange: Stock exchange
        - error: Error message if something went wrong (None if successful)

    Example:
        >>> info = get_stock_info("NVDA")
        >>> print(f"Company: {info['name']}")
    """
    try:
        # Create a Ticker object and get full info
        ticker = yf.Ticker(symbol)
        info = ticker.info

        # Get market cap and format it nicely
        market_cap = info.get('marketCap', 0)
        market_cap_formatted = format_large_number(market_cap)

        return {
            "symbol": symbol.upper(),
            "name": info.get('longName', info.get('shortName', symbol)),
            "sector": info.get('sector', 'N/A'),
            "industry": info.get('industry', 'N/A'),
            "market_cap": market_cap,
            "market_cap_formatted": market_cap_formatted,
            "currency": info.get('currency', 'USD'),
            "exchange": info.get('exchange', 'N/A'),
            "error": None
        }

    except Exception as e:
        return {
            "symbol": symbol.upper(),
            "name": None,
            "sector": None,
            "industry": None,
            "market_cap": None,
            "market_cap_formatted": None,
            "currency": None,
            "exchange": None,
            "error": str(e)
        }


def get_multiple_quotes(symbols: list) -> list:
    """
    Get quotes for multiple stocks at once.

    This is a convenience function that fetches quotes for a list of symbols.
    It's useful for checking your entire watchlist at once.

    Args:
        symbols: A list of stock ticker symbols

    Returns:
        A list of quote dictionaries (same format as get_stock_quote)

    Example:
        >>> quotes = get_multiple_quotes(["NVDA", "AAPL", "MSFT"])
        >>> for q in quotes:
        ...     print(f"{q['symbol']}: ${q['price']}")
    """
    quotes = []
    for symbol in symbols:
        quote = get_stock_quote(symbol)
        quotes.append(quote)
    return quotes


def get_historical_data(symbol: str, period: str = None, interval: str = None) -> dict:
    """
    Get historical price data for a stock.

    This function fetches historical OHLCV (Open, High, Low, Close, Volume)
    data for technical analysis or charting.

    Args:
        symbol: The stock ticker symbol
        period: How far back to fetch data
                Options: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
        interval: The time interval between data points
                  Options: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo

    Returns:
        A dictionary containing:
        - symbol: The stock symbol
        - period: The period used
        - interval: The interval used
        - data: List of OHLCV data points
        - error: Error message if something went wrong

    Example:
        >>> hist = get_historical_data("NVDA", period="1mo", interval="1d")
        >>> for day in hist['data'][-5:]:  # Last 5 days
        ...     print(f"{day['date']}: ${day['close']}")
    """
    # Use defaults from config if not specified
    period = period or DEFAULT_PERIOD
    interval = interval or DEFAULT_INTERVAL

    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period, interval=interval)

        if hist.empty:
            return {
                "symbol": symbol.upper(),
                "period": period,
                "interval": interval,
                "data": [],
                "error": f"No historical data found for {symbol}"
            }

        # Convert the DataFrame to a list of dictionaries
        data = []
        for date, row in hist.iterrows():
            data.append({
                "date": date.strftime("%Y-%m-%d"),
                "open": round(row['Open'], PRICE_DECIMALS),
                "high": round(row['High'], PRICE_DECIMALS),
                "low": round(row['Low'], PRICE_DECIMALS),
                "close": round(row['Close'], PRICE_DECIMALS),
                "volume": int(row['Volume'])
            })

        return {
            "symbol": symbol.upper(),
            "period": period,
            "interval": interval,
            "data": data,
            "error": None
        }

    except Exception as e:
        return {
            "symbol": symbol.upper(),
            "period": period,
            "interval": interval,
            "data": [],
            "error": str(e)
        }


def format_large_number(number: float) -> str:
    """
    Format a large number into a readable string.

    Converts large numbers into abbreviated format:
    - Billions -> "1.5B"
    - Trillions -> "2.3T"
    - Millions -> "500M"

    Args:
        number: The number to format

    Returns:
        A formatted string representation

    Example:
        >>> format_large_number(1500000000)
        '1.5B'
    """
    if number is None or number == 0:
        return "N/A"

    trillion = 1_000_000_000_000
    billion = 1_000_000_000
    million = 1_000_000

    if number >= trillion:
        return f"{number / trillion:.2f}T"
    elif number >= billion:
        return f"{number / billion:.2f}B"
    elif number >= million:
        return f"{number / million:.2f}M"
    else:
        return f"{number:,.0f}"


def format_quote_message(quote: dict) -> str:
    """
    Format a stock quote into a readable message string.

    Creates a nicely formatted string for displaying in Telegram
    or other text-based interfaces.

    Args:
        quote: A quote dictionary from get_stock_quote()

    Returns:
        A formatted string for display

    Example:
        >>> quote = get_stock_quote("NVDA")
        >>> print(format_quote_message(quote))
        NVDA: $450.25 (+2.50, +0.56%)
    """
    if quote.get('error'):
        return f"❌ {quote['symbol']}: Error - {quote['error']}"

    # Determine if the stock is up or down
    change = quote.get('change', 0)
    if change > 0:
        # Stock is up - green arrow
        arrow = "🟢"
        sign = "+"
    elif change < 0:
        # Stock is down - red arrow
        arrow = "🔴"
        sign = ""  # Negative sign is already included
    else:
        # No change
        arrow = "⚪"
        sign = ""

    # Format the message
    price = quote.get('price', 'N/A')
    change_pct = quote.get('change_percent', 0)

    return f"{arrow} {quote['symbol']}: ${price} ({sign}{change}, {sign}{change_pct}%)"


# ============================================================
# TESTING - Run this file directly to test the functions
# ============================================================
if __name__ == "__main__":
    # Test with a sample stock
    print("Testing Market Data Fetcher")
    print("=" * 50)

    test_symbol = "NVDA"

    print(f"\n1. Getting quote for {test_symbol}...")
    quote = get_stock_quote(test_symbol)
    print(f"   {format_quote_message(quote)}")

    print(f"\n2. Getting info for {test_symbol}...")
    info = get_stock_info(test_symbol)
    if info.get('error'):
        print(f"   Error: {info['error']}")
    else:
        print(f"   Company: {info['name']}")
        print(f"   Sector: {info['sector']}")
        print(f"   Market Cap: {info['market_cap_formatted']}")

    print("\n3. Getting multiple quotes...")
    symbols = ["NVDA", "AAPL", "MSFT"]
    quotes = get_multiple_quotes(symbols)
    for q in quotes:
        print(f"   {format_quote_message(q)}")

    print("\n" + "=" * 50)
    print("Testing complete!")
