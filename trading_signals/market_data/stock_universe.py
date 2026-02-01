"""
Stock Universe Module

This module provides curated lists of popular stocks, ETFs, and indices
for easy access beyond the personal watchlist.

The module includes:
- FAANG/Magnificent 7 tech stocks
- Popular ETFs (index, sector, thematic)
- Major indices
- Sector-specific stock lists
- Quick lookup functionality

Example usage:
    from market_data.stock_universe import get_popular_stocks, get_sector_etfs

    # Get all Magnificent 7 stocks
    mag7 = get_popular_stocks("magnificent7")

    # Get all sector ETFs
    sectors = get_sector_etfs()
"""

# ============================================================
# MAGNIFICENT 7 / MEGA-CAP TECH
# ============================================================
# The most-watched tech stocks (formerly FAANG, now Magnificent 7)
MAGNIFICENT_7 = {
    "AAPL": "Apple - iPhones, Services, Ecosystem",
    "MSFT": "Microsoft - Cloud, AI, Enterprise",
    "GOOGL": "Alphabet/Google - Search, Cloud, YouTube",
    "AMZN": "Amazon - E-commerce, AWS Cloud",
    "NVDA": "NVIDIA - AI Chips, GPUs, Data Centers",
    "META": "Meta - Facebook, Instagram, WhatsApp",
    "TSLA": "Tesla - EVs, Energy, Robotics",
}


# ============================================================
# POPULAR STOCKS BY CATEGORY
# ============================================================

# Top AI & Semiconductor stocks (heavily traded)
AI_SEMICONDUCTOR = {
    "NVDA": "NVIDIA - AI chip leader",
    "AMD": "AMD - CPUs and GPUs",
    "AVGO": "Broadcom - Semiconductors",
    "QCOM": "Qualcomm - Mobile chips",
    "MU": "Micron - Memory chips",
    "INTC": "Intel - CPU manufacturer",
    "TSM": "TSMC - Chip manufacturing",
    "MRVL": "Marvell - Data infrastructure",
    "ARM": "ARM Holdings - Chip designs",
    "SMCI": "Super Micro - AI servers",
}

# Top Growth/Momentum stocks
GROWTH_STOCKS = {
    "PLTR": "Palantir - AI/Data analytics",
    "CRWD": "CrowdStrike - Cybersecurity",
    "SNOW": "Snowflake - Cloud data",
    "NET": "Cloudflare - CDN/Security",
    "DDOG": "Datadog - Monitoring",
    "ZS": "Zscaler - Cloud security",
    "PANW": "Palo Alto - Cybersecurity",
    "SQ": "Block - Payments",
    "SHOP": "Shopify - E-commerce platform",
    "COIN": "Coinbase - Crypto exchange",
}

# High-Dividend / Value stocks
DIVIDEND_STOCKS = {
    "JNJ": "Johnson & Johnson - Healthcare",
    "PG": "Procter & Gamble - Consumer goods",
    "KO": "Coca-Cola - Beverages",
    "PEP": "PepsiCo - Beverages/Snacks",
    "VZ": "Verizon - Telecom",
    "T": "AT&T - Telecom",
    "O": "Realty Income - REIT (monthly dividend)",
    "XOM": "Exxon Mobil - Energy",
    "CVX": "Chevron - Energy",
    "MO": "Altria - Tobacco",
}

# Financial sector leaders
FINANCIAL_STOCKS = {
    "JPM": "JPMorgan Chase - Banking",
    "BAC": "Bank of America - Banking",
    "WFC": "Wells Fargo - Banking",
    "GS": "Goldman Sachs - Investment bank",
    "MS": "Morgan Stanley - Investment bank",
    "C": "Citigroup - Banking",
    "V": "Visa - Payments",
    "MA": "Mastercard - Payments",
    "AXP": "American Express - Payments",
    "BRK-B": "Berkshire Hathaway - Conglomerate",
}

# Healthcare & Biotech
HEALTHCARE_STOCKS = {
    "UNH": "UnitedHealth - Health insurance",
    "JNJ": "Johnson & Johnson - Pharma/Medical devices",
    "PFE": "Pfizer - Pharmaceuticals",
    "MRK": "Merck - Pharmaceuticals",
    "ABBV": "AbbVie - Pharmaceuticals",
    "LLY": "Eli Lilly - Pharmaceuticals",
    "TMO": "Thermo Fisher - Lab equipment",
    "ABT": "Abbott - Medical devices",
    "AMGN": "Amgen - Biotech",
    "GILD": "Gilead - Biotech",
}

# Consumer/Retail stocks
CONSUMER_STOCKS = {
    "WMT": "Walmart - Retail",
    "COST": "Costco - Warehouse retail",
    "TGT": "Target - Retail",
    "HD": "Home Depot - Home improvement",
    "LOW": "Lowe's - Home improvement",
    "MCD": "McDonald's - Fast food",
    "SBUX": "Starbucks - Coffee",
    "NKE": "Nike - Sportswear",
    "DIS": "Disney - Entertainment",
    "NFLX": "Netflix - Streaming",
}


# ============================================================
# MAJOR INDICES
# ============================================================
# These are index symbols for tracking overall market
MAJOR_INDICES = {
    "^GSPC": "S&P 500 - Top 500 US companies",
    "^DJI": "Dow Jones Industrial Average - 30 blue chips",
    "^IXIC": "NASDAQ Composite - Tech-heavy index",
    "^RUT": "Russell 2000 - Small cap stocks",
    "^VIX": "VIX - Volatility/Fear Index",
    "^TNX": "10-Year Treasury Yield",
}


# ============================================================
# SECTOR ETFs (SPDR Sectors)
# ============================================================
# Each ETF tracks a specific sector of the S&P 500
SECTOR_ETFS = {
    "XLK": "Technology - FAANG, semiconductors",
    "XLF": "Financials - Banks, insurance",
    "XLE": "Energy - Oil & gas companies",
    "XLV": "Healthcare - Pharma, insurance",
    "XLY": "Consumer Discretionary - Retail, auto",
    "XLP": "Consumer Staples - Food, household",
    "XLI": "Industrials - Aerospace, machinery",
    "XLB": "Materials - Chemicals, mining",
    "XLRE": "Real Estate - REITs",
    "XLC": "Communication Services - Media, telecom",
    "XLU": "Utilities - Electric, gas, water",
}


# ============================================================
# POPULAR ETFs
# ============================================================
# Widely-traded ETFs for different strategies
POPULAR_ETFS = {
    # Index ETFs
    "SPY": "S&P 500 ETF - Tracks top 500 stocks",
    "QQQ": "NASDAQ 100 ETF - Top 100 NASDAQ stocks",
    "IWM": "Russell 2000 ETF - Small cap stocks",
    "DIA": "Dow Jones ETF - 30 blue chip stocks",

    # Bond ETFs
    "TLT": "20+ Year Treasury - Long-term bonds",
    "BND": "Total Bond Market - All bonds",
    "HYG": "High Yield Corporate - Junk bonds",

    # International
    "EFA": "EAFE - Developed markets (non-US)",
    "EEM": "Emerging Markets - Developing countries",
    "VEU": "All-World ex-US - Global stocks",

    # Commodities
    "GLD": "Gold ETF - Tracks gold price",
    "SLV": "Silver ETF - Tracks silver price",
    "USO": "Oil ETF - Tracks crude oil",

    # Thematic
    "ARKK": "ARK Innovation - Disruptive tech",
    "SOXX": "Semiconductor ETF - Chip stocks",
    "XBI": "Biotech ETF - Biotech stocks",
    "HACK": "Cybersecurity ETF",
    "TAN": "Solar ETF - Solar energy",
    "LIT": "Lithium & Battery ETF",
}


# ============================================================
# CATEGORY MAPPING
# ============================================================
# Maps category names to stock dictionaries for easy lookup
STOCK_CATEGORIES = {
    "magnificent7": MAGNIFICENT_7,
    "mag7": MAGNIFICENT_7,
    "tech": MAGNIFICENT_7,
    "ai": AI_SEMICONDUCTOR,
    "semiconductor": AI_SEMICONDUCTOR,
    "chips": AI_SEMICONDUCTOR,
    "growth": GROWTH_STOCKS,
    "momentum": GROWTH_STOCKS,
    "dividend": DIVIDEND_STOCKS,
    "value": DIVIDEND_STOCKS,
    "income": DIVIDEND_STOCKS,
    "financial": FINANCIAL_STOCKS,
    "banks": FINANCIAL_STOCKS,
    "healthcare": HEALTHCARE_STOCKS,
    "pharma": HEALTHCARE_STOCKS,
    "biotech": HEALTHCARE_STOCKS,
    "consumer": CONSUMER_STOCKS,
    "retail": CONSUMER_STOCKS,
    "sectors": SECTOR_ETFS,
    "etf": POPULAR_ETFS,
    "etfs": POPULAR_ETFS,
    "index": MAJOR_INDICES,
    "indices": MAJOR_INDICES,
}


# ============================================================
# LOOKUP FUNCTIONS
# ============================================================

def get_popular_stocks(category: str = "magnificent7") -> dict:
    """
    Get a list of popular stocks by category.

    Args:
        category: Category name (magnificent7, ai, growth, dividend, etc.)
                  Use get_available_categories() to see all options.

    Returns:
        Dictionary of symbol: description pairs

    Example:
        >>> stocks = get_popular_stocks("ai")
        >>> for symbol, desc in stocks.items():
        ...     print(f"{symbol}: {desc}")
    """
    category_lower = category.lower().strip()
    return STOCK_CATEGORIES.get(category_lower, MAGNIFICENT_7)


def get_sector_etfs() -> dict:
    """
    Get all sector ETFs (SPDR sectors).

    Returns:
        Dictionary of ETF symbol: description

    Example:
        >>> sectors = get_sector_etfs()
        >>> print(sectors["XLK"])  # Technology sector
    """
    return SECTOR_ETFS


def get_major_indices() -> dict:
    """
    Get major market indices.

    Returns:
        Dictionary of index symbol: description
    """
    return MAJOR_INDICES


def get_available_categories() -> list:
    """
    Get list of all available stock categories.

    Returns:
        List of category names

    Example:
        >>> categories = get_available_categories()
        >>> print(categories)
        ['magnificent7', 'ai', 'growth', 'dividend', ...]
    """
    # Return unique categories (many are aliases)
    unique = set()
    for key in STOCK_CATEGORIES.keys():
        if key not in ["mag7", "chips", "etf", "index", "momentum",
                       "value", "income", "banks", "pharma", "biotech", "retail"]:
            unique.add(key)
    return sorted(list(unique))


def search_stocks(query: str) -> list:
    """
    Search for stocks across all categories.

    Args:
        query: Search term (symbol or partial company name)

    Returns:
        List of tuples: [(symbol, description, category), ...]

    Example:
        >>> results = search_stocks("apple")
        >>> for symbol, desc, cat in results:
        ...     print(f"{symbol} ({cat}): {desc}")
    """
    query_upper = query.upper()
    query_lower = query.lower()
    results = []

    # Search through all categories
    all_stocks = {
        "Magnificent 7": MAGNIFICENT_7,
        "AI/Semiconductor": AI_SEMICONDUCTOR,
        "Growth": GROWTH_STOCKS,
        "Dividend": DIVIDEND_STOCKS,
        "Financial": FINANCIAL_STOCKS,
        "Healthcare": HEALTHCARE_STOCKS,
        "Consumer": CONSUMER_STOCKS,
        "Sector ETFs": SECTOR_ETFS,
        "Popular ETFs": POPULAR_ETFS,
        "Indices": MAJOR_INDICES,
    }

    for category, stocks in all_stocks.items():
        for symbol, description in stocks.items():
            # Match symbol or description
            if query_upper in symbol or query_lower in description.lower():
                results.append((symbol, description, category))

    return results


def get_all_symbols() -> list:
    """
    Get a list of all stock symbols in the universe.

    Returns:
        List of all unique stock symbols
    """
    all_symbols = set()

    for category_stocks in STOCK_CATEGORIES.values():
        all_symbols.update(category_stocks.keys())

    return sorted(list(all_symbols))


def format_category_message(category: str) -> str:
    """
    Format a category's stocks into a readable message for Telegram.

    Args:
        category: Category name

    Returns:
        Formatted string for display
    """
    stocks = get_popular_stocks(category)

    # Get display name for category
    display_names = {
        "magnificent7": "Magnificent 7 (Mega-Cap Tech)",
        "ai": "AI & Semiconductors",
        "semiconductor": "AI & Semiconductors",
        "growth": "Growth Stocks",
        "dividend": "Dividend/Value Stocks",
        "financial": "Financial Stocks",
        "healthcare": "Healthcare & Biotech",
        "consumer": "Consumer & Retail",
        "sectors": "Sector ETFs (SPDR)",
        "etfs": "Popular ETFs",
        "indices": "Major Indices",
    }

    title = display_names.get(category.lower(), category.title())

    lines = [f"📊 **{title}**", ""]

    for symbol, description in stocks.items():
        lines.append(f"• **{symbol}** - {description}")

    lines.append("")
    lines.append("Use `/check SYMBOL` for price or `/analyze SYMBOL` for full analysis.")

    return "\n".join(lines)


# ============================================================
# TESTING
# ============================================================
if __name__ == "__main__":
    print("Testing Stock Universe Module")
    print("=" * 50)

    print("\n1. Available categories:")
    for cat in get_available_categories():
        print(f"   - {cat}")

    print("\n2. Magnificent 7:")
    for symbol, desc in get_popular_stocks("magnificent7").items():
        print(f"   {symbol}: {desc}")

    print("\n3. Search for 'nvidia':")
    results = search_stocks("nvidia")
    for symbol, desc, cat in results:
        print(f"   {symbol} ({cat}): {desc}")

    print("\n4. Total unique symbols:", len(get_all_symbols()))

    print("\n" + "=" * 50)
    print("Testing complete!")
