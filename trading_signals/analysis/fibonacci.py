"""
Fibonacci Retracement Analysis Module

Fibonacci retracement is a technical analysis tool that uses horizontal lines
to indicate where support and resistance levels are likely to occur.

The key Fibonacci levels are:
- 0.0% - The starting point (recent low in uptrend, high in downtrend)
- 23.6% - Minor retracement level
- 38.2% - Important support/resistance level
- 50.0% - Psychological midpoint (not actually Fibonacci but widely used)
- 61.8% - The "golden ratio" - very important level
- 78.6% - Deep retracement level
- 100.0% - Full retracement

How to interpret:
- In an UPTREND: These levels act as SUPPORT (price may bounce up from them)
- In a DOWNTREND: These levels act as RESISTANCE (price may bounce down from them)

Example usage:
    from analysis.fibonacci import calculate_fibonacci_levels, check_near_support

    # Get Fibonacci levels for a stock
    result = calculate_fibonacci_levels("NVDA", period="3mo")
    for level in result['levels']:
        print(f"{level['name']}: ${level['price']}")

    # Check if price is near support
    alert = check_near_support("NVDA")
    if alert['near_support']:
        print(f"NVDA is near {alert['nearest_level']} support!")
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from market_data.fetcher import get_stock_quote, get_historical_data
from config import PRICE_DECIMALS


# Standard Fibonacci retracement levels
FIBONACCI_LEVELS = [
    (0.0, "0% (Low)"),
    (0.236, "23.6%"),
    (0.382, "38.2%"),
    (0.5, "50%"),
    (0.618, "61.8%"),
    (0.786, "78.6%"),
    (1.0, "100% (High)"),
]

# Fibonacci extension levels (for price targets beyond the range)
FIBONACCI_EXTENSIONS = [
    (1.272, "127.2%"),
    (1.618, "161.8%"),
    (2.0, "200%"),
    (2.618, "261.8%"),
]

# How close (in %) the price needs to be to a level to trigger an alert
# For example, 2.0 means within 2% of the Fibonacci level
DEFAULT_ALERT_THRESHOLD = 2.0


def calculate_fibonacci_levels(symbol: str, period: str = "3mo") -> dict:
    """
    Calculate Fibonacci retracement levels for a stock.

    This function:
    1. Fetches historical price data for the specified period
    2. Finds the high and low prices in that period
    3. Calculates Fibonacci levels between the high and low
    4. Determines the current trend (uptrend or downtrend)

    Args:
        symbol: Stock ticker symbol (e.g., "NVDA")
        period: How far back to look for high/low
                Options: 1mo, 3mo, 6mo, 1y (default: 3mo)

    Returns:
        Dictionary containing:
        - symbol: The stock symbol
        - current_price: Current stock price
        - period_high: Highest price in the period
        - period_low: Lowest price in the period
        - trend: "uptrend" or "downtrend"
        - levels: List of Fibonacci levels with prices
        - error: Error message if something went wrong

    Example:
        >>> result = calculate_fibonacci_levels("NVDA", "3mo")
        >>> print(f"Current: ${result['current_price']}")
        >>> for level in result['levels']:
        ...     print(f"{level['name']}: ${level['price']}")
    """
    try:
        # Get current price
        quote = get_stock_quote(symbol)
        if quote.get('error'):
            return {"symbol": symbol, "error": quote['error']}

        current_price = quote['price']

        # Get historical data to find high and low
        hist = get_historical_data(symbol, period=period, interval="1d")
        if hist.get('error'):
            return {"symbol": symbol, "error": hist['error']}

        if not hist['data']:
            return {"symbol": symbol, "error": "No historical data available"}

        # Find the highest and lowest prices in the period
        prices = hist['data']
        period_high = max(day['high'] for day in prices)
        period_low = min(day['low'] for day in prices)

        # Determine trend: compare first half average to second half average
        mid_point = len(prices) // 2
        first_half_avg = sum(day['close'] for day in prices[:mid_point]) / mid_point if mid_point > 0 else 0
        second_half_avg = sum(day['close'] for day in prices[mid_point:]) / (len(prices) - mid_point) if len(prices) > mid_point else 0

        trend = "uptrend" if second_half_avg > first_half_avg else "downtrend"

        # Calculate Fibonacci levels
        price_range = period_high - period_low
        levels = []

        for ratio, name in FIBONACCI_LEVELS:
            if trend == "uptrend":
                # In uptrend, levels are calculated from the high going down
                # These become support levels
                level_price = period_high - (price_range * ratio)
            else:
                # In downtrend, levels are calculated from the low going up
                # These become resistance levels
                level_price = period_low + (price_range * ratio)

            levels.append({
                "ratio": ratio,
                "name": name,
                "price": round(level_price, PRICE_DECIMALS),
                "type": "support" if trend == "uptrend" else "resistance"
            })

        # Sort levels by price (descending for easier reading)
        levels.sort(key=lambda x: x['price'], reverse=True)

        return {
            "symbol": symbol.upper(),
            "current_price": current_price,
            "period": period,
            "period_high": round(period_high, PRICE_DECIMALS),
            "period_low": round(period_low, PRICE_DECIMALS),
            "trend": trend,
            "levels": levels,
            "error": None
        }

    except Exception as e:
        return {
            "symbol": symbol.upper(),
            "error": str(e)
        }


def check_near_support(symbol: str, threshold: float = DEFAULT_ALERT_THRESHOLD, period: str = "3mo") -> dict:
    """
    Check if a stock's current price is near a Fibonacci support level.

    This is used for alerting - when price gets close to a support level,
    it might be a good buying opportunity (or a warning of a breakdown).

    Args:
        symbol: Stock ticker symbol
        threshold: How close (in %) to be considered "near" a level
                  Default is 2.0 (within 2%)
        period: Period for calculating Fibonacci levels

    Returns:
        Dictionary containing:
        - symbol: The stock symbol
        - current_price: Current price
        - near_support: True if near a support level
        - near_resistance: True if near a resistance level
        - nearest_level: The closest Fibonacci level
        - distance_percent: How far (%) from the nearest level
        - levels_nearby: List of all levels within threshold
        - alert_message: Human-readable alert message
        - error: Error message if something went wrong

    Example:
        >>> alert = check_near_support("NVDA", threshold=2.0)
        >>> if alert['near_support']:
        ...     print(alert['alert_message'])
    """
    try:
        # Get Fibonacci levels
        fib_data = calculate_fibonacci_levels(symbol, period)
        if fib_data.get('error'):
            return {"symbol": symbol, "error": fib_data['error']}

        current_price = fib_data['current_price']
        levels = fib_data['levels']
        trend = fib_data['trend']

        # Find levels that are near the current price
        levels_nearby = []
        nearest_level = None
        min_distance = float('inf')

        for level in levels:
            level_price = level['price']

            # Calculate percentage distance from current price to this level
            if level_price > 0:
                distance_percent = abs((current_price - level_price) / level_price) * 100
            else:
                distance_percent = float('inf')

            # Check if this level is within the threshold
            if distance_percent <= threshold:
                levels_nearby.append({
                    "name": level['name'],
                    "price": level_price,
                    "distance_percent": round(distance_percent, 2),
                    "position": "above" if current_price > level_price else "below"
                })

            # Track the nearest level
            if distance_percent < min_distance:
                min_distance = distance_percent
                nearest_level = {
                    "name": level['name'],
                    "price": level_price,
                    "distance_percent": round(distance_percent, 2),
                    "position": "above" if current_price > level_price else "below"
                }

        # Determine if we're near support or resistance
        near_support = False
        near_resistance = False

        if levels_nearby:
            if trend == "uptrend":
                # In uptrend, Fibonacci levels are support
                near_support = True
            else:
                # In downtrend, Fibonacci levels are resistance
                near_resistance = True

        # Create alert message
        alert_message = None
        if levels_nearby:
            level_type = "support" if near_support else "resistance"
            closest = levels_nearby[0]

            if closest['position'] == "above":
                position_text = "just above"
            else:
                position_text = "just below"

            alert_message = (
                f"🎯 {symbol} ${current_price} is {position_text} "
                f"{closest['name']} {level_type} at ${closest['price']} "
                f"({closest['distance_percent']:.1f}% away)"
            )

        return {
            "symbol": symbol.upper(),
            "current_price": current_price,
            "trend": trend,
            "near_support": near_support,
            "near_resistance": near_resistance,
            "nearest_level": nearest_level,
            "levels_nearby": levels_nearby,
            "alert_message": alert_message,
            "period": period,
            "threshold": threshold,
            "error": None
        }

    except Exception as e:
        return {
            "symbol": symbol.upper(),
            "error": str(e)
        }


def check_multiple_stocks(symbols: list, threshold: float = DEFAULT_ALERT_THRESHOLD) -> list:
    """
    Check multiple stocks for Fibonacci support/resistance alerts.

    This is useful for scanning your entire watchlist at once.

    Args:
        symbols: List of stock symbols to check
        threshold: How close (in %) to trigger an alert

    Returns:
        List of stocks that are near support/resistance levels

    Example:
        >>> alerts = check_multiple_stocks(["NVDA", "AAPL", "MSFT"])
        >>> for alert in alerts:
        ...     print(alert['alert_message'])
    """
    alerts = []

    for symbol in symbols:
        result = check_near_support(symbol, threshold)

        if result.get('error'):
            continue

        # Only include stocks that are near a level
        if result['near_support'] or result['near_resistance']:
            alerts.append(result)

    return alerts


def format_fibonacci_message(fib_data: dict) -> str:
    """
    Format Fibonacci levels into a readable message for Telegram.

    Args:
        fib_data: Result from calculate_fibonacci_levels()

    Returns:
        Formatted string for display

    Example:
        >>> data = calculate_fibonacci_levels("NVDA")
        >>> message = format_fibonacci_message(data)
        >>> print(message)
    """
    if fib_data.get('error'):
        return f"❌ Error: {fib_data['error']}"

    symbol = fib_data['symbol']
    current = fib_data['current_price']
    trend = fib_data['trend']
    high = fib_data['period_high']
    low = fib_data['period_low']
    period = fib_data['period']

    # Trend emoji
    trend_emoji = "📈" if trend == "uptrend" else "📉"
    level_type = "Support" if trend == "uptrend" else "Resistance"

    lines = [
        f"📊 **{symbol} Fibonacci Levels**",
        f"",
        f"💰 Current Price: **${current}**",
        f"{trend_emoji} Trend: {trend.capitalize()}",
        f"📅 Period: {period}",
        f"⬆️ Period High: ${high}",
        f"⬇️ Period Low: ${low}",
        f"",
        f"**{level_type} Levels:**",
    ]

    # Add each level with indicator if price is near it
    for level in fib_data['levels']:
        price = level['price']
        name = level['name']

        # Calculate distance from current price
        if price > 0:
            distance = ((current - price) / price) * 100
        else:
            distance = 0

        # Add marker if current price is near this level
        if abs(distance) < 2:
            marker = " ← **CURRENT**"
        elif abs(distance) < 5:
            marker = " ← nearby"
        else:
            marker = ""

        # Position indicator
        if current > price:
            pos = "▲"  # Price is above this level
        else:
            pos = "▼"  # Price is below this level

        lines.append(f"  {pos} {name}: ${price}{marker}")

    return "\n".join(lines)


# ============================================================
# TESTING - Run this file directly to test
# ============================================================
if __name__ == "__main__":
    print("Testing Fibonacci Analysis")
    print("=" * 50)

    test_symbol = "NVDA"

    print(f"\n1. Calculating Fibonacci levels for {test_symbol}...")
    fib_data = calculate_fibonacci_levels(test_symbol, period="3mo")

    if fib_data.get('error'):
        print(f"   Error: {fib_data['error']}")
    else:
        print(format_fibonacci_message(fib_data))

    print(f"\n2. Checking if {test_symbol} is near support...")
    alert = check_near_support(test_symbol, threshold=5.0)

    if alert.get('error'):
        print(f"   Error: {alert['error']}")
    elif alert['near_support'] or alert['near_resistance']:
        print(f"   {alert['alert_message']}")
    else:
        nearest = alert['nearest_level']
        print(f"   Not near any level. Nearest: {nearest['name']} at ${nearest['price']} ({nearest['distance_percent']:.1f}% away)")

    print("\n" + "=" * 50)
    print("Testing complete!")
