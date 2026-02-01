# Trading Signals App 📈

A simple Telegram bot that helps you track stock prices and manage your watchlist.

## Features

- **Real-time Stock Quotes**: Get current prices from Yahoo Finance
- **Watchlist Management**: Add/remove stocks to track
- **Telegram Bot**: Easy-to-use interface via Telegram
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
cp .env.example .env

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

| Command | Description | Example |
|---------|-------------|---------|
| `/start` | Welcome message and quick start | `/start` |
| `/help` | Show all commands | `/help` |
| `/status` | Check prices for all watchlist stocks | `/status` |
| `/check SYMBOL` | Check a specific stock | `/check NVDA` |
| `/list` | Show your watchlist | `/list` |
| `/add SYMBOL` | Add stock to watchlist | `/add AAPL` |
| `/remove SYMBOL` | Remove stock from watchlist | `/remove BYND` |
| `/info SYMBOL` | Get detailed stock info | `/info TSLA` |

## Default Watchlist

The app comes pre-configured with these stocks:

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
├── .env                 # Your actual settings (create this)
├── .gitignore          # Files to ignore in git
│
├── bot/                 # Telegram bot module
│   ├── __init__.py
│   └── telegram_bot.py  # Bot commands and handlers
│
├── market_data/         # Market data module
│   ├── __init__.py
│   └── fetcher.py       # Yahoo Finance data fetching
│
├── database/            # Database module
│   ├── __init__.py
│   └── db.py            # SQLite watchlist management
│
└── data/                # Data storage
    └── watchlist.db     # SQLite database (auto-created)
```

## How It Works

### Market Data (`market_data/fetcher.py`)

Uses the `yfinance` library to fetch stock data from Yahoo Finance:

```python
from market_data.fetcher import get_stock_quote

quote = get_stock_quote("NVDA")
print(f"NVDA: ${quote['price']} ({quote['change_percent']}%)")
```

### Database (`database/db.py`)

Uses SQLite to store your watchlist:

```python
from database.db import WatchlistDB

db = WatchlistDB()
db.add_stock("AAPL")
stocks = db.get_all_stocks()  # ['AAPL', 'NVDA', ...]
```

### Telegram Bot (`bot/telegram_bot.py`)

Handles all Telegram commands and connects the pieces together.

## Troubleshooting

### "TELEGRAM_BOT_TOKEN not set"

Create a `.env` file with your bot token:
```bash
cp .env.example .env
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

## Development

### Testing Individual Modules

```bash
# Test market data fetcher
python market_data/fetcher.py

# Test database
python database/db.py
```

### Modifying the Default Watchlist

Edit `config.py` and change the `DEFAULT_WATCHLIST` list.

## License

MIT License - feel free to use and modify!

## Next Steps (Future Phases)

- [ ] Technical indicators (RSI, MACD, Moving Averages)
- [ ] Price alerts when stocks hit targets
- [ ] Scheduled daily/weekly reports
- [ ] Charts and visualizations
- [ ] Multiple user support
