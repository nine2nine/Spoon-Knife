"""
Market Sentiment Module

This module tracks market sentiment indicators like the VIX (Volatility Index)
and provides recommendations similar to CNN's Fear & Greed Index.

What is the VIX?
- The VIX measures expected market volatility over the next 30 days
- It's often called the "Fear Index" because it rises when investors are scared
- Low VIX = Calm markets, investors are complacent (Greed)
- High VIX = Volatile markets, investors are fearful (Fear)

VIX Levels (general guidelines):
- Below 12: Extreme Greed / Complacency (rare, markets very calm)
- 12-17: Greed / Low Fear (bullish sentiment)
- 17-20: Neutral (normal market conditions)
- 20-25: Fear (elevated concern)
- 25-30: High Fear (significant worry)
- Above 30: Extreme Fear (panic/crisis mode)

Example usage:
    from analysis.sentiment import get_vix_data, get_market_sentiment

    # Get current VIX
    vix = get_vix_data()
    print(f"VIX: {vix['value']} - {vix['sentiment']}")

    # Get full market sentiment dashboard
    sentiment = get_market_sentiment()
    print(sentiment['recommendation'])
"""

import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import yfinance as yf
from config import PRICE_DECIMALS


# VIX sentiment thresholds
VIX_LEVELS = {
    "extreme_greed": {"max": 12, "label": "Extreme Greed", "emoji": "🟢🟢", "action": "Caution - markets may be overheated"},
    "greed": {"max": 17, "label": "Greed", "emoji": "🟢", "action": "Bullish conditions - stay invested"},
    "neutral": {"max": 20, "label": "Neutral", "emoji": "🟡", "action": "Normal conditions - follow your strategy"},
    "fear": {"max": 25, "label": "Fear", "emoji": "🟠", "action": "Consider buying opportunities"},
    "high_fear": {"max": 30, "label": "High Fear", "emoji": "🔴", "action": "Good buying opportunity - be selective"},
    "extreme_fear": {"max": 100, "label": "Extreme Fear", "emoji": "🔴🔴", "action": "Potential major buying opportunity"},
}


def get_vix_data() -> dict:
    """
    Get current VIX (Volatility Index) data.

    The VIX is fetched from Yahoo Finance using the ^VIX ticker.

    Returns:
        Dictionary containing:
        - value: Current VIX value
        - change: Daily change
        - change_percent: Percentage change
        - sentiment: Current sentiment level (Fear/Greed)
        - emoji: Visual indicator
        - action: Recommended action
        - description: Explanation of current level
        - error: Error message if fetch failed

    Example:
        >>> vix = get_vix_data()
        >>> print(f"VIX: {vix['value']} ({vix['sentiment']})")
    """
    try:
        # Fetch VIX data
        ticker = yf.Ticker("^VIX")

        # Get current price
        hist = ticker.history(period="2d")

        if hist.empty:
            return {"error": "Could not fetch VIX data"}

        current_value = hist['Close'].iloc[-1]
        previous_value = hist['Close'].iloc[-2] if len(hist) > 1 else current_value

        change = current_value - previous_value
        change_percent = (change / previous_value) * 100 if previous_value > 0 else 0

        # Determine sentiment level
        sentiment_data = get_vix_sentiment(current_value)

        return {
            "value": round(current_value, PRICE_DECIMALS),
            "change": round(change, PRICE_DECIMALS),
            "change_percent": round(change_percent, PRICE_DECIMALS),
            "sentiment": sentiment_data["label"],
            "emoji": sentiment_data["emoji"],
            "action": sentiment_data["action"],
            "level": sentiment_data["level"],
            "description": get_vix_description(current_value),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "error": None
        }

    except Exception as e:
        return {"error": str(e)}


def get_vix_sentiment(vix_value: float) -> dict:
    """
    Determine sentiment level based on VIX value.

    Args:
        vix_value: Current VIX reading

    Returns:
        Dictionary with label, emoji, action, and level name
    """
    for level_name, level_data in VIX_LEVELS.items():
        if vix_value < level_data["max"]:
            return {
                "level": level_name,
                "label": level_data["label"],
                "emoji": level_data["emoji"],
                "action": level_data["action"]
            }

    # Fallback for extreme values
    return {
        "level": "extreme_fear",
        "label": "Extreme Fear",
        "emoji": "🔴🔴",
        "action": "Potential major buying opportunity"
    }


def get_vix_description(vix_value: float) -> str:
    """
    Get a human-readable description of the current VIX level.

    Args:
        vix_value: Current VIX reading

    Returns:
        Description string explaining what the VIX level means
    """
    if vix_value < 12:
        return "Markets are extremely calm. Investors are very complacent. This level of calm is rare and sometimes precedes corrections."
    elif vix_value < 17:
        return "Markets are calm with low volatility. Investors are confident and bullish. Good conditions for holding stocks."
    elif vix_value < 20:
        return "Markets are in a normal range. Typical volatility levels. Standard market conditions."
    elif vix_value < 25:
        return "Elevated fear in the markets. Investors are becoming cautious. May present selective buying opportunities."
    elif vix_value < 30:
        return "High fear levels. Significant market concern. Historically good times to consider buying quality stocks."
    else:
        return "Extreme fear/panic in markets. Major crisis-level volatility. Warren Buffett: 'Be greedy when others are fearful.'"


def get_market_indices() -> dict:
    """
    Get current values for major market indices.

    Fetches S&P 500, Dow Jones, and NASDAQ data.

    Returns:
        Dictionary with index data
    """
    indices = {
        "^GSPC": {"name": "S&P 500", "emoji": "📊"},
        "^DJI": {"name": "Dow Jones", "emoji": "📈"},
        "^IXIC": {"name": "NASDAQ", "emoji": "💻"},
    }

    results = {}

    for symbol, info in indices.items():
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="2d")

            if not hist.empty:
                current = hist['Close'].iloc[-1]
                previous = hist['Close'].iloc[-2] if len(hist) > 1 else current
                change = current - previous
                change_pct = (change / previous) * 100 if previous > 0 else 0

                results[symbol] = {
                    "name": info["name"],
                    "emoji": info["emoji"],
                    "value": round(current, 2),
                    "change": round(change, 2),
                    "change_percent": round(change_pct, 2),
                    "error": None
                }
            else:
                results[symbol] = {"name": info["name"], "error": "No data"}

        except Exception as e:
            results[symbol] = {"name": info["name"], "error": str(e)}

    return results


def get_market_sentiment() -> dict:
    """
    Get comprehensive market sentiment analysis.

    Combines VIX data with market indices to provide
    a full picture of current market conditions.

    Returns:
        Dictionary containing:
        - vix: VIX data
        - indices: Major index data
        - overall_sentiment: Combined sentiment assessment
        - recommendation: Action recommendation
        - fear_greed_score: 0-100 score (0=Extreme Fear, 100=Extreme Greed)

    Example:
        >>> sentiment = get_market_sentiment()
        >>> print(f"Fear & Greed: {sentiment['fear_greed_score']}")
        >>> print(sentiment['recommendation'])
    """
    # Get VIX data
    vix = get_vix_data()

    # Get market indices
    indices = get_market_indices()

    # Calculate Fear & Greed score (0-100, inverse of VIX)
    # VIX 10 = Score 90 (Extreme Greed)
    # VIX 30 = Score 30 (Fear)
    # VIX 50 = Score 0 (Extreme Fear)
    if vix.get('error'):
        fear_greed_score = 50  # Neutral if no data
    else:
        vix_value = vix['value']
        # Map VIX 10-50 to Score 100-0
        fear_greed_score = max(0, min(100, 100 - ((vix_value - 10) * 2.5)))
        fear_greed_score = round(fear_greed_score)

    # Determine overall sentiment and recommendation
    if fear_greed_score >= 75:
        overall = "Extreme Greed"
        recommendation = "🟢🟢 Markets are very bullish. Consider taking some profits. Be cautious of FOMO buying."
    elif fear_greed_score >= 55:
        overall = "Greed"
        recommendation = "🟢 Bullish sentiment. Good for holding positions. New buys should be selective."
    elif fear_greed_score >= 45:
        overall = "Neutral"
        recommendation = "🟡 Balanced market. Stick to your investment strategy. Good for regular investing."
    elif fear_greed_score >= 25:
        overall = "Fear"
        recommendation = "🟠 Fearful market. Look for buying opportunities in quality stocks you've researched."
    else:
        overall = "Extreme Fear"
        recommendation = "🔴 Extreme fear often = buying opportunity. 'Be greedy when others are fearful' - Warren Buffett"

    return {
        "vix": vix,
        "indices": indices,
        "fear_greed_score": fear_greed_score,
        "overall_sentiment": overall,
        "recommendation": recommendation,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    }


def format_vix_message(vix_data: dict) -> str:
    """
    Format VIX data into a readable Telegram message.

    Args:
        vix_data: Result from get_vix_data()

    Returns:
        Formatted string for display
    """
    if vix_data.get('error'):
        return f"❌ Error fetching VIX: {vix_data['error']}"

    # Direction indicator
    if vix_data['change'] > 0:
        direction = "⬆️"
        change_sign = "+"
    elif vix_data['change'] < 0:
        direction = "⬇️"
        change_sign = ""
    else:
        direction = "➡️"
        change_sign = ""

    return f"""
📊 **VIX (Fear Index)**

**Value:** {vix_data['value']} {direction} ({change_sign}{vix_data['change']}, {change_sign}{vix_data['change_percent']}%)

**Sentiment:** {vix_data['emoji']} {vix_data['sentiment']}

**What this means:**
{vix_data['description']}

**Recommendation:**
💡 {vix_data['action']}
"""


def format_dashboard_message(sentiment: dict) -> str:
    """
    Format full market sentiment dashboard.

    Args:
        sentiment: Result from get_market_sentiment()

    Returns:
        Formatted dashboard string
    """
    vix = sentiment['vix']
    indices = sentiment['indices']
    score = sentiment['fear_greed_score']

    # Create fear/greed gauge
    gauge = create_fear_greed_gauge(score)

    # Format indices
    index_lines = []
    for symbol, data in indices.items():
        if data.get('error'):
            index_lines.append(f"{data['emoji']} {data['name']}: Error")
        else:
            sign = "+" if data['change'] >= 0 else ""
            color = "🟢" if data['change'] >= 0 else "🔴"
            index_lines.append(
                f"{data['emoji']} {data['name']}: {data['value']:,.2f} "
                f"{color} ({sign}{data['change_percent']:.2f}%)"
            )

    indices_text = "\n".join(index_lines)

    # VIX section
    if vix.get('error'):
        vix_text = f"Error: {vix['error']}"
    else:
        vix_sign = "+" if vix['change'] >= 0 else ""
        vix_text = f"{vix['value']} ({vix_sign}{vix['change_percent']}%) - {vix['emoji']} {vix['sentiment']}"

    return f"""
📈 **MARKET DASHBOARD**
━━━━━━━━━━━━━━━━━━━━━

**Fear & Greed Index**
{gauge}
Score: **{score}/100** ({sentiment['overall_sentiment']})

━━━━━━━━━━━━━━━━━━━━━

**VIX (Volatility Index)**
{vix_text}

━━━━━━━━━━━━━━━━━━━━━

**Major Indices**
{indices_text}

━━━━━━━━━━━━━━━━━━━━━

**💡 Recommendation**
{sentiment['recommendation']}

━━━━━━━━━━━━━━━━━━━━━
_Updated: {sentiment['timestamp']}_
"""


def create_fear_greed_gauge(score: int) -> str:
    """
    Create a visual gauge for the Fear & Greed score.

    Args:
        score: 0-100 score

    Returns:
        Visual gauge string

    Example:
        >>> print(create_fear_greed_gauge(75))
        🔴░░░░░░░░░░░░░░░░░░░░░░░░░🟡░░░░░░░░░░░░🟢●░░░░🟢
        FEAR                    NEUTRAL                GREED
    """
    # Create a 25-character gauge
    gauge_width = 25
    position = int((score / 100) * (gauge_width - 1))

    # Build the gauge
    gauge = ""
    for i in range(gauge_width):
        if i == position:
            gauge += "●"  # Current position marker
        elif i < 6:
            gauge += "🔴"[0] if i == 0 else "░"  # Fear zone
        elif i < 12:
            gauge += "░"  # Fear-neutral transition
        elif i < 14:
            gauge += "░"  # Neutral zone
        elif i < 20:
            gauge += "░"  # Neutral-greed transition
        else:
            gauge += "░"  # Greed zone

    # Simplified visual gauge
    blocks = "░" * gauge_width
    blocks = blocks[:position] + "●" + blocks[position+1:]

    # Color-coded sections
    fear = "🔴FEAR"
    neutral = "🟡NEUTRAL"
    greed = "🟢GREED"

    return f"[{blocks}]\n{fear}          {neutral}          {greed}"


# ============================================================
# TESTING
# ============================================================
if __name__ == "__main__":
    print("Testing Market Sentiment Module")
    print("=" * 50)

    print("\n1. Fetching VIX data...")
    vix = get_vix_data()
    if vix.get('error'):
        print(f"   Error: {vix['error']}")
    else:
        print(f"   VIX: {vix['value']}")
        print(f"   Sentiment: {vix['sentiment']}")

    print("\n2. Getting full market sentiment...")
    sentiment = get_market_sentiment()
    print(f"   Fear & Greed Score: {sentiment['fear_greed_score']}")
    print(f"   Overall: {sentiment['overall_sentiment']}")

    print("\n3. Dashboard preview:")
    print(format_dashboard_message(sentiment))

    print("=" * 50)
    print("Testing complete!")
