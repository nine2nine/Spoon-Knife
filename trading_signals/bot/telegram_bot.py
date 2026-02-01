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

**ℹ️ Info Commands:**
• `/info SYMBOL` - Get detailed stock info
  Example: `/info NVDA`
• `/help` - Show this help message

**Tips:**
• Stock symbols are not case-sensitive (nvda = NVDA)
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

    # Handle unknown commands (must be added last)
    application.add_handler(
        MessageHandler(filters.COMMAND, unknown_command)
    )

    # Register the error handler
    application.add_error_handler(error_handler)

    # --------------------------------------------------------
    # START THE BOT
    # --------------------------------------------------------
    print("\n✅ Bot is running! Press Ctrl+C to stop.")
    print("💬 Open Telegram and message your bot to test.")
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
