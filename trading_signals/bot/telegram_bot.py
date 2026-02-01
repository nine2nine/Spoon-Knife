"""
Telegram Bot Module for Trading Signals

This module creates a Telegram bot that allows you to:
- Check stock prices (/check NVDA)
- View your entire watchlist status (/status)
- Add stocks to your watchlist (/add AAPL)
- Remove stocks from your watchlist (/remove AAPL)
- List all stocks in your watchlist (/list)
- Get help (/help)

How to create your Telegram bot:
1. Open Telegram and search for @BotFather
2. Send /newbot and follow the instructions
3. Copy the bot token you receive
4. Add it to your .env file: TELEGRAM_BOT_TOKEN=your_token_here

Example usage:
    from bot.telegram_bot import run_bot
    run_bot()  # Starts the bot and listens for messages
"""

import logging
import sys
import os

# Add the parent directory to the path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters
)

from config import TELEGRAM_BOT_TOKEN
from database.db import WatchlistDB
from market_data.fetcher import (
    get_stock_quote,
    get_multiple_quotes,
    format_quote_message,
    get_stock_info
)
from analysis.fibonacci import (
    calculate_fibonacci_levels,
    check_near_support,
    check_multiple_stocks,
    format_fibonacci_message
)
from analysis.sentiment import (
    get_vix_data,
    get_market_sentiment,
    format_vix_message,
    format_dashboard_message
)
from analysis.indicators import (
    calculate_rsi,
    calculate_macd,
    calculate_bollinger_bands,
    calculate_sma,
    calculate_volume_delta,
    get_full_analysis,
    format_analysis_message
)
from bot.alert_monitor import get_monitor, run_alert_loop
from market_data.stock_universe import (
    get_popular_stocks,
    get_sector_etfs,
    get_major_indices,
    get_available_categories,
    search_stocks,
    format_category_message,
    MAGNIFICENT_7,
    AI_SEMICONDUCTOR,
    GROWTH_STOCKS,
    SECTOR_ETFS,
    POPULAR_ETFS
)

# ============================================================
# LOGGING SETUP
# ============================================================
# This helps us see what the bot is doing and debug issues
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ============================================================
# BOT COMMAND HANDLERS
# ============================================================
# Each function handles a specific command that users send to the bot
# The "async" keyword means the function can run without blocking


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /start command.

    This is the first message users see when they start chatting with the bot.
    It provides a welcome message and basic instructions.

    Args:
        update: Contains information about the incoming message
        context: Contains information about the bot
    """
    # Get the user's first name for a personalized greeting
    user_name = update.effective_user.first_name

    welcome_message = f"""
👋 Welcome to Trading Signals Bot, {user_name}!

I help you track stock prices and monitor your watchlist.

🔹 **Quick Start Commands:**
• /status - Check all stocks in your watchlist
• /check NVDA - Check a specific stock
• /list - See your watchlist
• /help - See all available commands

📊 Your watchlist is ready with default stocks!
Send /status to see current prices.
"""
    await update.message.reply_text(welcome_message, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /help command.

    Shows all available commands and how to use them.
    """
    help_message = """
📚 **Trading Signals Bot - Help**

**📊 Price Commands:**
• `/status` - Check prices for all watchlist stocks
• `/check SYMBOL` - Check a specific stock price
  Example: `/check NVDA`

**📋 Watchlist Commands:**
• `/list` - Show all stocks in your watchlist
• `/add SYMBOL` - Add a stock to watchlist
  Example: `/add AAPL`
• `/remove SYMBOL` - Remove from watchlist
  Example: `/remove AAPL`

**🌍 Market Exploration:**
• `/popular` - Browse popular stock categories
  Example: `/popular ai` (AI stocks)
  Example: `/popular dividend` (dividend stocks)
• `/top` - Show Magnificent 7 prices
  Example: `/top ai` (AI stock prices)
• `/sectors` - All sector ETFs with prices
• `/indices` - Major market indices
• `/movers` - Today's biggest gainers/losers
• `/search TERM` - Search for any stock
  Example: `/search nvidia`

**📐 Fibonacci Analysis:**
• `/fib SYMBOL` - Show Fibonacci support/resistance
  Example: `/fib NVDA`
  Example: `/fib NVDA 6mo` (6 month period)
• `/scan` - Find stocks near support/resistance
  Example: `/scan` (default 3% threshold)
  Example: `/scan 5` (5% threshold)

**🔔 Automatic Alerts:**
• `/alerts` - Check alert status
• `/alerts on` - Enable auto notifications
• `/alerts off` - Disable notifications

**📈 Market Dashboard:**
• `/dashboard` - Full market overview with Fear & Greed
• `/vix` - Check VIX (Fear Index)

**📉 Technical Indicators:**
• `/analyze SYMBOL` - Full technical analysis
• `/rsi SYMBOL` - RSI (overbought/oversold)
• `/macd SYMBOL` - MACD trend/momentum
• `/bb SYMBOL` - Bollinger Bands volatility

**ℹ️ Info Commands:**
• `/info SYMBOL` - Get detailed stock info
  Example: `/info NVDA`
• `/help` - Show this help message

**Tips:**
• Stock symbols are not case-sensitive (nvda = NVDA)
• Use `/check SYMBOL` to check ANY stock, not just watchlist
• Prices are fetched from Yahoo Finance
• Market data may be delayed up to 15 minutes
"""
    await update.message.reply_text(help_message, parse_mode='Markdown')


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /status command.

    Fetches and displays current prices for all stocks in the watchlist.
    This is the main command users will use to check their portfolio.
    """
    # Send a "typing" indicator while we fetch data
    await update.message.chat.send_action("typing")

    # Get all stocks from the database
    db = WatchlistDB()
    stocks = db.get_all_stocks()

    if not stocks:
        await update.message.reply_text(
            "📋 Your watchlist is empty!\n\n"
            "Add stocks with: /add SYMBOL\n"
            "Example: /add NVDA"
        )
        return

    # Inform the user we're fetching data (can take a moment)
    status_msg = await update.message.reply_text(
        f"📊 Fetching prices for {len(stocks)} stocks..."
    )

    # Fetch quotes for all stocks
    quotes = get_multiple_quotes(stocks)

    # Build the response message
    lines = ["📊 **Watchlist Status**\n"]

    # Separate gainers and losers for better readability
    gainers = []
    losers = []
    unchanged = []

    for quote in quotes:
        formatted = format_quote_message(quote)
        change = quote.get('change', 0) or 0

        if change > 0:
            gainers.append(formatted)
        elif change < 0:
            losers.append(formatted)
        else:
            unchanged.append(formatted)

    # Add gainers first (good news!)
    if gainers:
        lines.append("**📈 Gainers:**")
        lines.extend(gainers)
        lines.append("")

    # Then losers
    if losers:
        lines.append("**📉 Losers:**")
        lines.extend(losers)
        lines.append("")

    # Then unchanged
    if unchanged:
        lines.append("**➖ Unchanged:**")
        lines.extend(unchanged)

    # Join all lines and send
    response = "\n".join(lines)

    # Edit the "Fetching..." message with the actual results
    await status_msg.edit_text(response, parse_mode='Markdown')


async def check_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /check command.

    Fetches and displays the current price for a specific stock.

    Usage: /check SYMBOL
    Example: /check NVDA
    """
    # Check if a symbol was provided
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a stock symbol.\n\n"
            "Usage: `/check SYMBOL`\n"
            "Example: `/check NVDA`",
            parse_mode='Markdown'
        )
        return

    # Get the symbol from the command arguments
    symbol = context.args[0].upper()

    # Send typing indicator while fetching
    await update.message.chat.send_action("typing")

    # Fetch the quote
    quote = get_stock_quote(symbol)

    # Format and send the response
    response = format_quote_message(quote)
    await update.message.reply_text(response)


async def list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /list command.

    Shows all stocks currently in the watchlist without fetching prices.
    This is faster than /status when you just want to see what you're tracking.
    """
    db = WatchlistDB()
    stocks = db.get_all_stocks()

    if not stocks:
        await update.message.reply_text(
            "📋 Your watchlist is empty!\n\n"
            "Add stocks with: `/add SYMBOL`\n"
            "Example: `/add NVDA`",
            parse_mode='Markdown'
        )
        return

    # Format the list nicely
    stock_list = "\n".join([f"• {s}" for s in stocks])

    response = f"""
📋 **Your Watchlist** ({len(stocks)} stocks)

{stock_list}

Use `/status` to see current prices.
Use `/remove SYMBOL` to remove a stock.
"""
    await update.message.reply_text(response, parse_mode='Markdown')


async def add_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /add command.

    Adds a stock to the watchlist.

    Usage: /add SYMBOL
    Example: /add AAPL
    """
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a stock symbol to add.\n\n"
            "Usage: `/add SYMBOL`\n"
            "Example: `/add AAPL`",
            parse_mode='Markdown'
        )
        return

    symbol = context.args[0].upper()

    # Add to database
    db = WatchlistDB()
    result = db.add_stock(symbol)

    if result['success']:
        # Verify the stock exists by fetching a quote
        await update.message.chat.send_action("typing")
        quote = get_stock_quote(symbol)

        if quote.get('error'):
            # Stock doesn't exist, remove it
            db.remove_stock(symbol)
            await update.message.reply_text(
                f"⚠️ Could not verify {symbol}.\n"
                f"Error: {quote['error']}\n\n"
                "Please check the symbol and try again."
            )
        else:
            await update.message.reply_text(
                f"✅ Added {symbol} to watchlist!\n\n"
                f"Current: {format_quote_message(quote)}"
            )
    else:
        await update.message.reply_text(f"ℹ️ {result['message']}")


async def remove_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /remove command.

    Removes a stock from the watchlist.

    Usage: /remove SYMBOL
    Example: /remove AAPL
    """
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a stock symbol to remove.\n\n"
            "Usage: `/remove SYMBOL`\n"
            "Example: `/remove AAPL`",
            parse_mode='Markdown'
        )
        return

    symbol = context.args[0].upper()

    db = WatchlistDB()
    result = db.remove_stock(symbol)

    if result['success']:
        await update.message.reply_text(f"✅ Removed {symbol} from watchlist.")
    else:
        await update.message.reply_text(f"ℹ️ {result['message']}")


async def info_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /info command.

    Shows detailed information about a stock, including company name,
    sector, industry, and market cap.

    Usage: /info SYMBOL
    Example: /info NVDA
    """
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a stock symbol.\n\n"
            "Usage: `/info SYMBOL`\n"
            "Example: `/info NVDA`",
            parse_mode='Markdown'
        )
        return

    symbol = context.args[0].upper()

    await update.message.chat.send_action("typing")

    # Get both quote and info
    quote = get_stock_quote(symbol)
    info = get_stock_info(symbol)

    if info.get('error'):
        await update.message.reply_text(
            f"❌ Error getting info for {symbol}: {info['error']}"
        )
        return

    response = f"""
📊 **{symbol} - {info.get('name', 'N/A')}**

**Price:** {format_quote_message(quote)}

**Company Info:**
• Sector: {info.get('sector', 'N/A')}
• Industry: {info.get('industry', 'N/A')}
• Market Cap: {info.get('market_cap_formatted', 'N/A')}
• Exchange: {info.get('exchange', 'N/A')}
"""
    await update.message.reply_text(response, parse_mode='Markdown')


async def fib_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /fib command.

    Shows Fibonacci retracement levels for a stock.
    These levels indicate potential support and resistance prices.

    Usage: /fib SYMBOL [period]
    Examples:
        /fib NVDA        (uses default 3 month period)
        /fib NVDA 1mo    (uses 1 month period)
        /fib NVDA 6mo    (uses 6 month period)
    """
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a stock symbol.\n\n"
            "Usage: `/fib SYMBOL [period]`\n"
            "Examples:\n"
            "  `/fib NVDA` - 3 month analysis\n"
            "  `/fib NVDA 1mo` - 1 month\n"
            "  `/fib NVDA 6mo` - 6 months\n\n"
            "Periods: 1mo, 3mo, 6mo, 1y",
            parse_mode='Markdown'
        )
        return

    symbol = context.args[0].upper()

    # Check for optional period argument
    period = "3mo"  # default
    if len(context.args) > 1:
        period = context.args[1].lower()
        valid_periods = ["1mo", "3mo", "6mo", "1y"]
        if period not in valid_periods:
            await update.message.reply_text(
                f"⚠️ Invalid period '{period}'.\n\n"
                f"Valid periods: {', '.join(valid_periods)}"
            )
            return

    await update.message.chat.send_action("typing")

    # Calculate Fibonacci levels
    fib_data = calculate_fibonacci_levels(symbol, period)

    if fib_data.get('error'):
        await update.message.reply_text(
            f"❌ Error calculating Fibonacci levels for {symbol}:\n"
            f"{fib_data['error']}"
        )
        return

    # Format and send the response
    response = format_fibonacci_message(fib_data)
    await update.message.reply_text(response, parse_mode='Markdown')


async def scan_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /scan command.

    Scans all watchlist stocks to find any that are near
    Fibonacci support or resistance levels.

    Usage: /scan [threshold]
    Examples:
        /scan       (default 3% threshold)
        /scan 5     (5% threshold - finds more stocks)
        /scan 2     (2% threshold - stricter)
    """
    # Check for optional threshold argument
    threshold = 3.0  # default 3%
    if context.args:
        try:
            threshold = float(context.args[0])
            if threshold <= 0 or threshold > 20:
                await update.message.reply_text(
                    "⚠️ Threshold should be between 0.1 and 20 percent."
                )
                return
        except ValueError:
            await update.message.reply_text(
                "⚠️ Invalid threshold. Please use a number.\n"
                "Example: `/scan 5` for 5%",
                parse_mode='Markdown'
            )
            return

    # Get watchlist stocks
    db = WatchlistDB()
    stocks = db.get_all_stocks()

    if not stocks:
        await update.message.reply_text(
            "📋 Your watchlist is empty!\n\n"
            "Add stocks with: /add SYMBOL"
        )
        return

    status_msg = await update.message.reply_text(
        f"🔍 Scanning {len(stocks)} stocks for support/resistance levels..."
    )

    await update.message.chat.send_action("typing")

    # Check all stocks
    alerts = check_multiple_stocks(stocks, threshold)

    if not alerts:
        await status_msg.edit_text(
            f"✅ Scan complete!\n\n"
            f"No stocks are within {threshold}% of Fibonacci levels.\n\n"
            f"Try `/scan 5` for a wider search.",
            parse_mode='Markdown'
        )
        return

    # Build response with all alerts
    lines = [
        f"🎯 **Fibonacci Alert Scan**",
        f"Threshold: {threshold}%",
        f"",
        f"**Stocks near key levels:**",
        ""
    ]

    for alert in alerts:
        symbol = alert['symbol']
        price = alert['current_price']
        trend = alert['trend']

        if alert['levels_nearby']:
            nearest = alert['levels_nearby'][0]
            level_name = nearest['name']
            level_price = nearest['price']
            distance = nearest['distance_percent']
            position = nearest['position']

            level_type = "support" if trend == "uptrend" else "resistance"
            trend_emoji = "📈" if trend == "uptrend" else "📉"

            lines.append(
                f"{trend_emoji} **{symbol}** ${price}\n"
                f"   → {position} {level_name} {level_type} (${level_price})\n"
                f"   → {distance:.1f}% away"
            )
            lines.append("")

    lines.append(f"Use `/fib SYMBOL` for detailed levels.")

    response = "\n".join(lines)
    await status_msg.edit_text(response, parse_mode='Markdown')


async def alerts_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /alerts command.

    Controls automatic Fibonacci alert monitoring.
    When enabled, the bot will send notifications when stocks
    in your watchlist are near support/resistance levels.

    Usage:
        /alerts      - Show alert status
        /alerts on   - Enable automatic alerts
        /alerts off  - Disable automatic alerts
    """
    monitor = get_monitor()
    chat_id = str(update.effective_chat.id)

    # Check for on/off argument
    if context.args:
        action = context.args[0].lower()

        if action == "on":
            monitor.set_chat_id(chat_id)
            monitor.enable()
            await update.message.reply_text(
                "✅ **Alerts Enabled!**\n\n"
                f"I'll check your watchlist every {monitor.interval_minutes} minutes "
                f"and notify you when stocks are within {monitor.threshold}% "
                "of Fibonacci support/resistance levels.\n\n"
                "Use `/alerts off` to disable.",
                parse_mode='Markdown'
            )
            return

        elif action == "off":
            monitor.disable()
            await update.message.reply_text(
                "🔴 **Alerts Disabled**\n\n"
                "You won't receive automatic notifications.\n"
                "Use `/alerts on` to re-enable.",
                parse_mode='Markdown'
            )
            return

        else:
            await update.message.reply_text(
                "❓ Unknown option. Use:\n"
                "• `/alerts on` - Enable alerts\n"
                "• `/alerts off` - Disable alerts\n"
                "• `/alerts` - Check status",
                parse_mode='Markdown'
            )
            return

    # No arguments - show status
    status = monitor.get_status_message()
    await update.message.reply_text(status, parse_mode='Markdown')


async def vix_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /vix command.

    Shows the current VIX (Volatility Index) value and what it means.
    The VIX is often called the "Fear Index" - it rises when investors
    are fearful and falls when they're confident.

    Usage: /vix
    """
    await update.message.chat.send_action("typing")

    # Fetch VIX data
    vix = get_vix_data()

    # Format and send response
    response = format_vix_message(vix)
    await update.message.reply_text(response, parse_mode='Markdown')


async def dashboard_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /dashboard command.

    Shows a comprehensive market overview including:
    - Fear & Greed Index (based on VIX)
    - VIX (Volatility Index)
    - Major market indices (S&P 500, Dow, NASDAQ)
    - Trading recommendation

    This is similar to CNN's Fear & Greed Index dashboard.

    Usage: /dashboard
    """
    status_msg = await update.message.reply_text(
        "📊 Loading market dashboard..."
    )

    await update.message.chat.send_action("typing")

    # Get full market sentiment
    sentiment = get_market_sentiment()

    # Format and send dashboard
    response = format_dashboard_message(sentiment)
    await status_msg.edit_text(response, parse_mode='Markdown')


async def rsi_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /rsi command.

    Shows the Relative Strength Index for a stock.
    RSI measures momentum - overbought (>70) or oversold (<30).

    Usage: /rsi SYMBOL
    Example: /rsi NVDA
    """
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a stock symbol.\n\n"
            "Usage: `/rsi SYMBOL`\n"
            "Example: `/rsi NVDA`",
            parse_mode='Markdown'
        )
        return

    symbol = context.args[0].upper()
    await update.message.chat.send_action("typing")

    rsi = calculate_rsi(symbol)

    if rsi.get('error'):
        await update.message.reply_text(f"❌ Error: {rsi['error']}")
        return

    # Action emoji
    action = rsi.get('action', 'HOLD')
    if 'BUY' in action:
        action_emoji = "🟢"
    elif 'PROFIT' in action or 'SELL' in action:
        action_emoji = "🔴"
    else:
        action_emoji = "🟡"

    response = f"""
📊 **{symbol} RSI Analysis**

━━━━━━━━━━━━━━━━━━━━━
🎯 **ACTION: {action_emoji} {action}**
━━━━━━━━━━━━━━━━━━━━━

**RSI ({rsi['period']}):** {rsi['value']}

**Signal:** {rsi['signal'].replace('_', ' ').title()}

**Interpretation:**
• RSI > 70: Overbought → Take Profits
• RSI < 30: Oversold → Buy Opportunity
• RSI 30-70: Normal range

**Recommendation:**
💡 {rsi['recommendation']}

⚠️ _Not financial advice._
"""
    await update.message.reply_text(response, parse_mode='Markdown')


async def macd_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /macd command.

    Shows MACD (Moving Average Convergence Divergence).
    MACD shows trend direction and momentum.

    Usage: /macd SYMBOL
    Example: /macd NVDA
    """
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a stock symbol.\n\n"
            "Usage: `/macd SYMBOL`\n"
            "Example: `/macd NVDA`",
            parse_mode='Markdown'
        )
        return

    symbol = context.args[0].upper()
    await update.message.chat.send_action("typing")

    macd = calculate_macd(symbol)

    if macd.get('error'):
        await update.message.reply_text(f"❌ Error: {macd['error']}")
        return

    # Action emoji
    action = macd.get('action', 'HOLD')
    if 'BUY' in action:
        action_emoji = "🟢"
    elif 'PROFIT' in action or 'SELL' in action or 'REDUCE' in action:
        action_emoji = "🔴"
    else:
        action_emoji = "🟡"

    crossover_text = ""
    if macd.get('crossover'):
        crossover_text = f"\n⚡ **{macd['crossover'].replace('_', ' ').title()}**"

    response = f"""
📊 **{symbol} MACD Analysis**

━━━━━━━━━━━━━━━━━━━━━
🎯 **ACTION: {action_emoji} {action}**
━━━━━━━━━━━━━━━━━━━━━

**Settings:** {macd['settings']}

**Values:**
• MACD Line: {macd['macd_line']}
• Signal Line: {macd['signal_line']}
• Histogram: {macd['histogram']}
{crossover_text}

**Signal:** {macd['signal'].replace('_', ' ').title()}

**Recommendation:**
💡 {macd['recommendation']}

⚠️ _Not financial advice._
"""
    await update.message.reply_text(response, parse_mode='Markdown')


async def bb_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /bb command.

    Shows Bollinger Bands - volatility indicator.
    Price near upper band = overbought, near lower = oversold.

    Usage: /bb SYMBOL
    Example: /bb NVDA
    """
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a stock symbol.\n\n"
            "Usage: `/bb SYMBOL`\n"
            "Example: `/bb NVDA`",
            parse_mode='Markdown'
        )
        return

    symbol = context.args[0].upper()
    await update.message.chat.send_action("typing")

    bb = calculate_bollinger_bands(symbol)

    if bb.get('error'):
        await update.message.reply_text(f"❌ Error: {bb['error']}")
        return

    # Action emoji
    action = bb.get('action', 'HOLD')
    if 'BUY' in action:
        action_emoji = "🟢"
    elif 'PROFIT' in action or 'SELL' in action:
        action_emoji = "🔴"
    else:
        action_emoji = "🟡"

    squeeze_text = "⚡ **SQUEEZE DETECTED!** Expect big move soon." if bb.get('is_squeeze') else ""

    response = f"""
📊 **{symbol} Bollinger Bands**

━━━━━━━━━━━━━━━━━━━━━
🎯 **ACTION: {action_emoji} {action}**
━━━━━━━━━━━━━━━━━━━━━

**Settings:** {bb['settings']}

**Bands:**
• Upper: ${bb['upper_band']}
• Middle: ${bb['middle_band']}
• Lower: ${bb['lower_band']}

**Current:**
• Price: ${bb['current_price']}
• %B: {bb['percent_b']} (0=lower, 1=upper)
• Band Width: {bb['band_width']}%

{squeeze_text}

**Signal:** {bb['signal'].replace('_', ' ').title()}

**Recommendation:**
💡 {bb['recommendation']}

⚠️ _Not financial advice._
"""
    await update.message.reply_text(response, parse_mode='Markdown')


async def analyze_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /analyze command.

    Shows comprehensive technical analysis for a stock.
    Combines RSI, MACD, Bollinger Bands, and Volume Delta.

    Usage: /analyze SYMBOL
    Example: /analyze NVDA
    """
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a stock symbol.\n\n"
            "Usage: `/analyze SYMBOL`\n"
            "Example: `/analyze NVDA`",
            parse_mode='Markdown'
        )
        return

    symbol = context.args[0].upper()

    status_msg = await update.message.reply_text(
        f"🔍 Analyzing {symbol}... (this may take a moment)"
    )

    await update.message.chat.send_action("typing")

    analysis = get_full_analysis(symbol)

    if analysis.get('error'):
        await status_msg.edit_text(f"❌ Error: {analysis['error']}")
        return

    response = format_analysis_message(analysis)
    await status_msg.edit_text(response, parse_mode='Markdown')


async def popular_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /popular command.

    Shows popular stocks by category - tech, AI, growth, dividend, etc.
    This makes it easy to explore stocks beyond your personal watchlist.

    Usage:
        /popular              - Show available categories
        /popular magnificent7 - Show Magnificent 7 stocks
        /popular ai           - Show AI/Semiconductor stocks
        /popular growth       - Show growth stocks
        /popular dividend     - Show dividend stocks
    """
    # If no category provided, show the menu
    if not context.args:
        categories = get_available_categories()

        response = """
📊 **Popular Stock Categories**

Choose a category to explore:

• `/popular magnificent7` - Mega-cap tech (AAPL, MSFT, NVDA...)
• `/popular ai` - AI & Semiconductors (NVDA, AMD, TSM...)
• `/popular growth` - High-growth stocks (PLTR, CRWD, SNOW...)
• `/popular dividend` - Dividend/Value stocks (KO, JNJ, VZ...)
• `/popular financial` - Banks & Finance (JPM, V, MA...)
• `/popular healthcare` - Pharma & Biotech (PFE, LLY, UNH...)
• `/popular consumer` - Consumer & Retail (WMT, NKE, DIS...)
• `/popular sectors` - Sector ETFs (XLK, XLF, XLE...)
• `/popular etfs` - Popular ETFs (SPY, QQQ, GLD...)
• `/popular indices` - Market indices (S&P, Dow, NASDAQ)

Use `/check SYMBOL` for price or `/analyze SYMBOL` for analysis.
"""
        await update.message.reply_text(response, parse_mode='Markdown')
        return

    # Get the category
    category = context.args[0].lower()
    await update.message.chat.send_action("typing")

    # Format and send the category stocks
    response = format_category_message(category)
    await update.message.reply_text(response, parse_mode='Markdown')


async def top_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /top command.

    Shows current prices for the most-watched stocks (Magnificent 7).
    This is a quick way to check major tech stocks.

    Usage:
        /top           - Show Magnificent 7 prices
        /top ai        - Show AI/semiconductor prices
        /top sectors   - Show sector ETF prices
    """
    # Determine which category to show
    category = "magnificent7"  # default
    if context.args:
        category = context.args[0].lower()

    stocks = get_popular_stocks(category)

    # Get display name
    display_names = {
        "magnificent7": "Magnificent 7",
        "ai": "AI & Semiconductors",
        "growth": "Growth Stocks",
        "dividend": "Dividend Stocks",
        "sectors": "Sector ETFs",
        "etfs": "Popular ETFs",
    }
    title = display_names.get(category, category.title())

    status_msg = await update.message.reply_text(
        f"📊 Fetching {title} prices..."
    )

    await update.message.chat.send_action("typing")

    # Fetch quotes for all stocks in category
    symbols = list(stocks.keys())
    quotes = get_multiple_quotes(symbols)

    # Build response
    lines = [f"📊 **{title} - Live Prices**", ""]

    gainers = []
    losers = []
    unchanged = []

    for quote in quotes:
        formatted = format_quote_message(quote)
        change = quote.get('change', 0) or 0

        if change > 0:
            gainers.append(formatted)
        elif change < 0:
            losers.append(formatted)
        else:
            unchanged.append(formatted)

    if gainers:
        lines.append("**📈 Gainers:**")
        lines.extend(gainers)
        lines.append("")

    if losers:
        lines.append("**📉 Losers:**")
        lines.extend(losers)
        lines.append("")

    if unchanged:
        lines.append("**➖ Unchanged:**")
        lines.extend(unchanged)

    lines.append("")
    lines.append("Use `/analyze SYMBOL` for full technical analysis.")

    response = "\n".join(lines)
    await status_msg.edit_text(response, parse_mode='Markdown')


async def sectors_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /sectors command.

    Shows all sector ETFs with current prices.
    Great for seeing which sectors are leading or lagging.

    Usage: /sectors
    """
    sectors = get_sector_etfs()

    status_msg = await update.message.reply_text(
        f"📊 Fetching prices for {len(sectors)} sector ETFs..."
    )

    await update.message.chat.send_action("typing")

    # Fetch quotes
    symbols = list(sectors.keys())
    quotes = get_multiple_quotes(symbols)

    # Sort by performance (best to worst)
    quotes_with_desc = []
    for quote in quotes:
        symbol = quote.get('symbol', '')
        quote['description'] = sectors.get(symbol, '')
        quotes_with_desc.append(quote)

    # Sort by change percent
    quotes_with_desc.sort(
        key=lambda x: x.get('change_percent', 0) or 0,
        reverse=True
    )

    # Build response
    lines = [
        "📊 **Sector ETFs - Performance**",
        "",
        "**Today's Sector Leaders & Laggards:**",
        ""
    ]

    for quote in quotes_with_desc:
        symbol = quote.get('symbol', '?')
        price = quote.get('price', 0)
        change_pct = quote.get('change_percent', 0) or 0
        desc = quote.get('description', '')

        # Color based on performance
        if change_pct > 0:
            emoji = "🟢"
            sign = "+"
        elif change_pct < 0:
            emoji = "🔴"
            sign = ""
        else:
            emoji = "⚪"
            sign = ""

        lines.append(f"{emoji} **{symbol}** ${price:.2f} ({sign}{change_pct:.2f}%)")
        lines.append(f"   └─ {desc}")

    lines.append("")
    lines.append("💡 Use `/fib SYMBOL` for support/resistance levels.")

    response = "\n".join(lines)
    await status_msg.edit_text(response, parse_mode='Markdown')


async def indices_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /indices command.

    Shows major market indices with current values.
    Useful for quick market overview.

    Usage: /indices
    """
    indices = get_major_indices()

    await update.message.chat.send_action("typing")

    # Fetch quotes
    symbols = list(indices.keys())
    quotes = get_multiple_quotes(symbols)

    # Build response
    lines = [
        "📈 **Major Market Indices**",
        ""
    ]

    for quote in quotes:
        symbol = quote.get('symbol', '?')
        price = quote.get('price', 0)
        change = quote.get('change', 0) or 0
        change_pct = quote.get('change_percent', 0) or 0
        desc = indices.get(symbol, '')

        # Color based on performance
        if change > 0:
            emoji = "🟢"
            sign = "+"
        elif change < 0:
            emoji = "🔴"
            sign = ""
        else:
            emoji = "⚪"
            sign = ""

        # Format based on type
        if symbol == "^VIX":
            lines.append(f"😨 **VIX (Fear Index):** {price:.2f} ({sign}{change_pct:.2f}%)")
        elif symbol == "^TNX":
            lines.append(f"💵 **10Y Treasury Yield:** {price:.2f}% ({sign}{change:.2f})")
        else:
            lines.append(f"{emoji} **{desc.split(' - ')[0]}:** {price:,.2f} ({sign}{change_pct:.2f}%)")

    lines.append("")
    lines.append("Use `/dashboard` for full market sentiment analysis.")

    response = "\n".join(lines)
    await update.message.reply_text(response, parse_mode='Markdown')


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /search command.

    Search for stocks by symbol or company name across all categories.

    Usage:
        /search nvidia    - Search for NVIDIA
        /search apple     - Search for Apple
        /search bank      - Search for bank-related stocks
    """
    if not context.args:
        await update.message.reply_text(
            "❓ Please provide a search term.\n\n"
            "Usage: `/search TERM`\n"
            "Examples:\n"
            "  `/search nvidia` - Find NVIDIA\n"
            "  `/search bank` - Find bank stocks\n"
            "  `/search etf` - Find ETFs",
            parse_mode='Markdown'
        )
        return

    query = " ".join(context.args)
    await update.message.chat.send_action("typing")

    # Search for matching stocks
    results = search_stocks(query)

    if not results:
        await update.message.reply_text(
            f"🔍 No stocks found matching '{query}'.\n\n"
            "Try a different search term or use `/popular` to browse categories."
        )
        return

    # Limit results to 15
    results = results[:15]

    lines = [
        f"🔍 **Search Results for '{query}'**",
        f"Found {len(results)} match(es):",
        ""
    ]

    for symbol, desc, category in results:
        lines.append(f"• **{symbol}** - {desc}")
        lines.append(f"  └─ Category: _{category}_")

    if len(results) == 15:
        lines.append("")
        lines.append("_(Showing first 15 results)_")

    lines.append("")
    lines.append("Use `/check SYMBOL` for price or `/analyze SYMBOL` for analysis.")

    response = "\n".join(lines)
    await update.message.reply_text(response, parse_mode='Markdown')


async def movers_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle the /movers command.

    Shows top gainers and losers from popular stocks.
    Great for finding momentum opportunities.

    Usage: /movers
    """
    status_msg = await update.message.reply_text(
        "📊 Scanning for top movers..."
    )

    await update.message.chat.send_action("typing")

    # Collect stocks from multiple categories
    all_stocks = {}
    all_stocks.update(MAGNIFICENT_7)
    all_stocks.update(AI_SEMICONDUCTOR)
    all_stocks.update(GROWTH_STOCKS)

    # Fetch quotes
    symbols = list(all_stocks.keys())
    quotes = get_multiple_quotes(symbols)

    # Sort by absolute change percent
    quotes_sorted = sorted(
        quotes,
        key=lambda x: abs(x.get('change_percent', 0) or 0),
        reverse=True
    )

    # Separate gainers and losers
    gainers = [q for q in quotes_sorted if (q.get('change_percent', 0) or 0) > 0][:5]
    losers = [q for q in quotes_sorted if (q.get('change_percent', 0) or 0) < 0][:5]

    lines = [
        "📊 **Today's Top Movers**",
        "",
        "**🚀 Biggest Gainers:**"
    ]

    for quote in gainers:
        symbol = quote.get('symbol', '?')
        price = quote.get('price', 0)
        change_pct = quote.get('change_percent', 0) or 0
        lines.append(f"  🟢 **{symbol}** ${price:.2f} (+{change_pct:.2f}%)")

    lines.append("")
    lines.append("**📉 Biggest Losers:**")

    for quote in losers:
        symbol = quote.get('symbol', '?')
        price = quote.get('price', 0)
        change_pct = quote.get('change_percent', 0) or 0
        lines.append(f"  🔴 **{symbol}** ${price:.2f} ({change_pct:.2f}%)")

    lines.append("")
    lines.append("Use `/analyze SYMBOL` for full technical analysis.")

    response = "\n".join(lines)
    await status_msg.edit_text(response, parse_mode='Markdown')


async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle unknown commands.

    When a user sends a command the bot doesn't recognize,
    this provides helpful guidance.
    """
    await update.message.reply_text(
        "❓ I don't recognize that command.\n\n"
        "Send /help to see available commands."
    )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle errors that occur during bot operation.

    This catches any unhandled exceptions and logs them,
    preventing the bot from crashing.
    """
    logger.error(f"Error occurred: {context.error}")

    # Try to notify the user
    if update and update.message:
        await update.message.reply_text(
            "❌ An error occurred while processing your request.\n"
            "Please try again later."
        )


# ============================================================
# BOT STARTUP
# ============================================================

def run_bot():
    """
    Start the Telegram bot.

    This function:
    1. Validates the bot token
    2. Sets up all command handlers
    3. Starts the bot and listens for messages
    4. Runs until you press Ctrl+C

    Example:
        >>> from bot.telegram_bot import run_bot
        >>> run_bot()  # Bot starts and waits for messages
    """
    # Check if we have a bot token
    if not TELEGRAM_BOT_TOKEN:
        print("=" * 50)
        print("ERROR: Telegram bot token not found!")
        print("=" * 50)
        print("\nTo fix this:")
        print("1. Get a bot token from @BotFather on Telegram")
        print("2. Create a .env file in the trading_signals folder")
        print("3. Add: TELEGRAM_BOT_TOKEN=your_token_here")
        print("\nSee .env.example for reference.")
        print("=" * 50)
        return

    print("=" * 50)
    print("🤖 Starting Trading Signals Bot...")
    print("=" * 50)

    # Initialize the database with default stocks
    db = WatchlistDB()
    result = db.initialize_default_watchlist()
    print(f"📊 Watchlist: {result['total']} stocks")

    # Create the bot application
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # --------------------------------------------------------
    # REGISTER COMMAND HANDLERS
    # --------------------------------------------------------
    # Each handler connects a command to a function
    # When a user sends /start, the start_command function runs

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("check", check_command))
    application.add_handler(CommandHandler("list", list_command))
    application.add_handler(CommandHandler("add", add_command))
    application.add_handler(CommandHandler("remove", remove_command))
    application.add_handler(CommandHandler("info", info_command))
    application.add_handler(CommandHandler("fib", fib_command))
    application.add_handler(CommandHandler("scan", scan_command))
    application.add_handler(CommandHandler("alerts", alerts_command))
    application.add_handler(CommandHandler("vix", vix_command))
    application.add_handler(CommandHandler("dashboard", dashboard_command))
    application.add_handler(CommandHandler("rsi", rsi_command))
    application.add_handler(CommandHandler("macd", macd_command))
    application.add_handler(CommandHandler("bb", bb_command))
    application.add_handler(CommandHandler("analyze", analyze_command))

    # Market exploration commands
    application.add_handler(CommandHandler("popular", popular_command))
    application.add_handler(CommandHandler("top", top_command))
    application.add_handler(CommandHandler("sectors", sectors_command))
    application.add_handler(CommandHandler("indices", indices_command))
    application.add_handler(CommandHandler("search", search_command))
    application.add_handler(CommandHandler("movers", movers_command))

    # Handle unknown commands (must be added last)
    application.add_handler(
        MessageHandler(filters.COMMAND, unknown_command)
    )

    # Register the error handler
    application.add_error_handler(error_handler)

    # --------------------------------------------------------
    # SET UP BACKGROUND ALERT MONITORING
    # --------------------------------------------------------
    # This creates a background task that checks for Fibonacci alerts
    async def post_init(app):
        """Start the alert monitoring loop after bot initializes."""
        import asyncio
        asyncio.create_task(run_alert_loop(app))

    application.post_init = post_init

    # --------------------------------------------------------
    # START THE BOT
    # --------------------------------------------------------
    print("\n✅ Bot is running! Press Ctrl+C to stop.")
    print("💬 Open Telegram and message your bot to test.")
    print("📐 Use /alerts on to enable Fibonacci notifications.")
    print("=" * 50 + "\n")

    # Start polling for messages
    # This runs until you press Ctrl+C
    application.run_polling(allowed_updates=Update.ALL_TYPES)


# ============================================================
# MAIN ENTRY POINT
# ============================================================
# This allows running the bot directly: python telegram_bot.py

if __name__ == "__main__":
    run_bot()
