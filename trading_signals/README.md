# Trading Signals App 📈

A Telegram bot that helps you track stock prices, analyze Fibonacci support/resistance levels, and monitor market sentiment with a Fear & Greed dashboard.

## Features

- **Real-time Stock Quotes**: Get current prices from Yahoo Finance
- **Watchlist Management**: Add/remove stocks to track
- **Fibonacci Analysis**: Support/resistance levels with automatic alerts
- **Market Dashboard**: VIX-based Fear & Greed index (like CNN's)
- **Automatic Alerts**: Get notified when stocks near key levels
- **Persistent Storage**: SQLite database stores your watchlist

## Quick Start

### 1. Install Python Dependencies

```bash
cd trading_signals
pip install -r requirements.txt
```

### 2. Create Your Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Send `/newbot` to create a new bot
3. Follow the prompts to name your bot
4. Copy the **bot token** you receive (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 3. Configure the App

```bash
# Copy the example environment file
copy .env.example .env    # Windows
cp .env.example .env      # Mac/Linux

# Edit .env and add your bot token
# TELEGRAM_BOT_TOKEN=your_token_here
```

### 4. Run the App

```bash
python main.py
```

### 5. Start Using!

Open Telegram, find your bot, and send `/start`!

## Bot Commands

### Price & Watchlist Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/status` | Check prices for all watchlist stocks | `/status` |
| `/check SYMBOL` | Check a specific stock | `/check NVDA` |
| `/list` | Show your watchlist | `/list` |
| `/add SYMBOL` | Add stock to watchlist | `/add AAPL` |
| `/remove SYMBOL` | Remove stock from watchlist | `/remove BYND` |
| `/info SYMBOL` | Get detailed stock info | `/info TSLA` |

### Market Exploration Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/popular` | Browse popular stock categories | `/popular` |
| `/popular ai` | Show AI/semiconductor stocks | `/popular ai` |
| `/popular dividend` | Show dividend stocks | `/popular dividend` |
| `/top` | Show Magnificent 7 with prices | `/top` |
| `/top ai` | Show AI stocks with prices | `/top ai` |
| `/sectors` | All sector ETFs with prices | `/sectors` |
| `/indices` | Major market indices | `/indices` |
| `/movers` | Today's biggest gainers/losers | `/movers` |
| `/search TERM` | Search for any stock | `/search nvidia` |

### Fibonacci Analysis Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/fib SYMBOL` | Show Fibonacci support/resistance levels | `/fib NVDA` |
| `/fib SYMBOL 6mo` | Use different time period | `/fib NVDA 6mo` |
| `/scan` | Find stocks near support/resistance | `/scan` |
| `/scan 5` | Scan with 5% threshold | `/scan 5` |

### Market Dashboard Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/dashboard` | Full market overview with Fear & Greed Index | `/dashboard` |
| `/vix` | Quick VIX (Fear Index) check | `/vix` |

### Alert Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/alerts` | Check alert status | `/alerts` |
| `/alerts on` | Enable automatic notifications | `/alerts on` |
| `/alerts off` | Disable notifications | `/alerts off` |

## Exploring Stocks Beyond Your Watchlist

The bot includes a comprehensive stock universe with curated lists of popular stocks, ETFs, and indices. You can check ANY stock using `/check SYMBOL` or `/analyze SYMBOL`.

### Available Categories

Use `/popular CATEGORY` to browse:

| Category | Description | Examples |
|----------|-------------|----------|
| `magnificent7` | Mega-cap tech stocks | AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA |
| `ai` | AI & Semiconductors | NVDA, AMD, TSM, AVGO, QCOM, ARM |
| `growth` | High-growth stocks | PLTR, CRWD, SNOW, NET, SHOP, COIN |
| `dividend` | Dividend/value stocks | KO, JNJ, PG, VZ, XOM, O |
| `financial` | Banks & finance | JPM, BAC, V, MA, GS, BRK-B |
| `healthcare` | Pharma & biotech | PFE, LLY, UNH, JNJ, ABBV |
| `consumer` | Consumer & retail | WMT, COST, MCD, NKE, DIS, NFLX |
| `sectors` | Sector ETFs (SPDR) | XLK, XLF, XLE, XLV, XLY |
| `etfs` | Popular ETFs | SPY, QQQ, IWM, GLD, TLT, ARKK |
| `indices` | Market indices | S&P 500, Dow, NASDAQ, VIX |

### Quick Commands

- `/top` - See Magnificent 7 prices at a glance
- `/sectors` - Compare all sector performances
- `/indices` - Check major index levels
- `/movers` - Find today's biggest gainers and losers
- `/search nvidia` - Search for any stock by name

## Market Dashboard Guide

The `/dashboard` command shows a comprehensive market overview similar to CNN's Fear & Greed Index.

### What You'll See

```
📈 MARKET DASHBOARD
━━━━━━━━━━━━━━━━━━━━━

Fear & Greed Index
[░░░░░░░░░░●░░░░░░░░░░░░░░]
Score: 65/100 (Greed)

VIX (Volatility Index)
15.23 (+0.5%) - 🟢 Greed

Major Indices
📊 S&P 500: 5,234.18 🟢 (+0.45%)
📈 Dow Jones: 39,127.14 🟢 (+0.32%)
💻 NASDAQ: 16,277.46 🟢 (+0.67%)

💡 Recommendation
🟢 Bullish sentiment. Good for holding positions.
```

### Understanding the Fear & Greed Score

| Score | Sentiment | What It Means |
|-------|-----------|---------------|
| 0-25 | Extreme Fear | Markets panicking - potential buying opportunity |
| 25-45 | Fear | Investors cautious - look for quality stocks |
| 45-55 | Neutral | Normal conditions - follow your strategy |
| 55-75 | Greed | Bullish markets - be selective with new buys |
| 75-100 | Extreme Greed | Markets euphoric - consider taking profits |

### Understanding the VIX

The VIX (Volatility Index) measures expected market volatility:

| VIX Level | Meaning | Action |
|-----------|---------|--------|
| Below 12 | Extreme calm | Markets may be complacent |
| 12-17 | Low volatility | Bullish, good for holding |
| 17-20 | Normal | Standard conditions |
| 20-25 | Elevated fear | Watch for opportunities |
| 25-30 | High fear | Consider buying quality stocks |
| Above 30 | Panic | "Be greedy when others are fearful" |

## Fibonacci Analysis Guide

### What is Fibonacci Retracement?

Fibonacci levels are horizontal lines that indicate where support and resistance might occur. The key levels are:

- **23.6%** - Minor retracement
- **38.2%** - Important level
- **50.0%** - Psychological midpoint
- **61.8%** - "Golden ratio" - very significant
- **78.6%** - Deep retracement

### How to Use `/fib`

```
/fib NVDA
```

Shows Fibonacci levels based on NVDA's 3-month high and low:
- **In an uptrend**: Levels act as SUPPORT (price may bounce up)
- **In a downtrend**: Levels act as RESISTANCE (price may bounce down)

### How to Use `/scan`

```
/scan      # Default 3% threshold
/scan 5    # 5% threshold (finds more stocks)
/scan 2    # 2% threshold (stricter)
```

Scans your entire watchlist to find stocks near Fibonacci levels.

### Automatic Alerts

Enable alerts to get notified when stocks approach key levels:

```
/alerts on
```

The bot checks every 30 minutes and sends a message when:
- A stock is within 3% of a Fibonacci support/resistance level
- Same stock won't alert again for 4 hours (prevents spam)

## Default Watchlist

| Symbol | Company |
|--------|---------|
| NVDA | NVIDIA |
| PLTR | Palantir |
| MSFT | Microsoft |
| MU | Micron |
| AMD | AMD |
| AMZN | Amazon |
| CRWD | CrowdStrike |
| TSLA | Tesla |
| DIS | Disney |
| KO | Coca-Cola |
| BYND | Beyond Meat |

## Project Structure

```
trading_signals/
├── main.py              # Entry point - run this to start
├── config.py            # All configuration settings
├── requirements.txt     # Python dependencies
├── .env.example         # Example environment variables
├── .env                 # Your settings (create this)
│
├── bot/                 # Telegram bot module
│   ├── telegram_bot.py  # Bot commands and handlers
│   └── alert_monitor.py # Background alert checking
│
├── analysis/            # Technical analysis
│   ├── fibonacci.py     # Fibonacci calculations
│   └── sentiment.py     # VIX & market sentiment
│
├── market_data/         # Market data module
│   └── fetcher.py       # Yahoo Finance data fetching
│
├── database/            # Database module
│   └── db.py            # SQLite watchlist management
│
└── data/                # Data storage
    └── watchlist.db     # SQLite database (auto-created)
```

## Configuration Options

Edit `config.py` to customize:

```python
# Fibonacci alert threshold (default: 3%)
FIBONACCI_ALERT_THRESHOLD = 3.0

# How often to check for alerts (minutes)
ALERT_CHECK_INTERVAL_MINUTES = 30

# Fibonacci calculation period
FIBONACCI_PERIOD = "3mo"  # Options: 1mo, 3mo, 6mo, 1y
```

## Troubleshooting

### "TELEGRAM_BOT_TOKEN not set"

Create a `.env` file with your bot token:
```bash
copy .env.example .env
# Edit .env and add your token
```

### "Could not fetch price for SYMBOL"

- Check if the stock symbol is correct
- Yahoo Finance may be temporarily unavailable
- Some symbols may not be supported

### Bot not responding

- Make sure the bot is running (`python main.py`)
- Check if your bot token is correct
- Try restarting the app

### Dashboard shows errors

- Check your internet connection
- Yahoo Finance might be rate-limiting - wait a few minutes
- Market data is delayed during off-hours

## License

MIT License - feel free to use and modify!
