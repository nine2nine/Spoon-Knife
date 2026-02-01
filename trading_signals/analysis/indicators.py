"""
Technical Indicators Module

This module provides a comprehensive set of technical analysis indicators
for stock trading signals. All indicators use standard calculation methods
and are well-documented for educational purposes.

Available Indicators:
- RSI (Relative Strength Index) - Momentum oscillator
- MACD (Moving Average Convergence Divergence) - Trend/momentum
- Bollinger Bands - Volatility bands
- SMA (Simple Moving Average) - Trend following
- EMA (Exponential Moving Average) - Trend following
- Volume Profile - Price/volume distribution
- Volume Delta - Buy/sell pressure approximation

Example usage:
    from analysis.indicators import calculate_rsi, calculate_macd

    # Get RSI for a stock
    rsi = calculate_rsi("NVDA")
    print(f"RSI: {rsi['value']} - {rsi['signal']}")

    # Get MACD
    macd = calculate_macd("NVDA")
    print(f"MACD: {macd['histogram']} - {macd['signal']}")
"""

import sys
import os
from typing import List, Dict, Optional, Tuple
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import yfinance as yf
import pandas as pd
import numpy as np
from config import PRICE_DECIMALS


# ============================================================
# RSI (RELATIVE STRENGTH INDEX)
# ============================================================

def calculate_rsi(symbol: str, period: int = 14, data_period: str = "3mo") -> dict:
    """
    Calculate the Relative Strength Index (RSI) for a stock.

    RSI is a momentum oscillator that measures the speed and magnitude
    of recent price changes to evaluate overbought or oversold conditions.

    Formula (Wilder's Smoothing):
    1. Calculate price changes: change = close - previous_close
    2. Separate gains (positive changes) and losses (negative changes)
    3. Calculate average gain/loss using Wilder's smoothing:
       - First avg = sum of first N values / N
       - Subsequent: ((prev_avg * (N-1)) + current_value) / N
    4. RS = Average Gain / Average Loss
    5. RSI = 100 - (100 / (1 + RS))

    Interpretation:
    - RSI > 70: Overbought (potential sell signal)
    - RSI < 30: Oversold (potential buy signal)
    - RSI = 50: Neutral

    Args:
        symbol: Stock ticker symbol
        period: RSI period (default: 14, standard)
        data_period: How much historical data to fetch

    Returns:
        Dictionary containing:
        - symbol: Stock symbol
        - value: Current RSI value (0-100)
        - signal: "overbought", "oversold", or "neutral"
        - recommendation: Trading recommendation
        - period: RSI period used
        - error: Error message if failed

    Example:
        >>> rsi = calculate_rsi("NVDA")
        >>> print(f"RSI: {rsi['value']} ({rsi['signal']})")
    """
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=data_period)

        if hist.empty or len(hist) < period + 1:
            return {"symbol": symbol.upper(), "error": "Insufficient data"}

        # Calculate price changes
        delta = hist['Close'].diff()

        # Separate gains and losses
        gains = delta.copy()
        losses = delta.copy()
        gains[gains < 0] = 0
        losses[losses > 0] = 0
        losses = abs(losses)

        # Calculate Wilder's smoothed averages
        # First average is simple average of first N values
        first_avg_gain = gains.iloc[1:period+1].mean()
        first_avg_loss = losses.iloc[1:period+1].mean()

        # Apply Wilder's smoothing for subsequent values
        avg_gains = [first_avg_gain]
        avg_losses = [first_avg_loss]

        for i in range(period + 1, len(gains)):
            avg_gain = ((avg_gains[-1] * (period - 1)) + gains.iloc[i]) / period
            avg_loss = ((avg_losses[-1] * (period - 1)) + losses.iloc[i]) / period
            avg_gains.append(avg_gain)
            avg_losses.append(avg_loss)

        # Calculate RS and RSI
        if avg_losses[-1] == 0:
            rsi_value = 100.0
        else:
            rs = avg_gains[-1] / avg_losses[-1]
            rsi_value = 100 - (100 / (1 + rs))

        # Determine signal and action
        if rsi_value >= 80:
            signal = "extremely_overbought"
            action = "TAKE PROFITS"
            recommendation = "Strong sell signal - stock is extremely overbought. Consider taking profits."
        elif rsi_value >= 70:
            signal = "overbought"
            action = "TAKE PROFITS"
            recommendation = "Sell signal - stock is overbought. Consider taking partial profits."
        elif rsi_value <= 20:
            signal = "extremely_oversold"
            action = "BUY"
            recommendation = "Strong buy signal - stock is extremely oversold. Potential bounce opportunity."
        elif rsi_value <= 30:
            signal = "oversold"
            action = "BUY"
            recommendation = "Buy signal - stock is oversold. Consider accumulating."
        elif rsi_value >= 60:
            signal = "bullish"
            action = "HOLD"
            recommendation = "Bullish momentum - hold positions. Not ideal for new entries."
        elif rsi_value <= 40:
            signal = "bearish"
            action = "HOLD/REDUCE"
            recommendation = "Bearish momentum - consider reducing exposure or wait for oversold."
        else:
            signal = "neutral"
            action = "HOLD"
            recommendation = "Neutral zone - no clear signal. Follow other indicators."

        return {
            "symbol": symbol.upper(),
            "value": round(rsi_value, 2),
            "signal": signal,
            "action": action,
            "recommendation": recommendation,
            "period": period,
            "error": None
        }

    except Exception as e:
        return {"symbol": symbol.upper(), "error": str(e)}


# ============================================================
# MACD (MOVING AVERAGE CONVERGENCE DIVERGENCE)
# ============================================================

def calculate_macd(
    symbol: str,
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9,
    data_period: str = "6mo"
) -> dict:
    """
    Calculate MACD (Moving Average Convergence Divergence).

    MACD is a trend-following momentum indicator that shows the
    relationship between two EMAs of a stock's price.

    Components:
    1. MACD Line = 12-period EMA - 26-period EMA
    2. Signal Line = 9-period EMA of MACD Line
    3. Histogram = MACD Line - Signal Line

    Interpretation:
    - MACD crosses above Signal: Bullish (buy signal)
    - MACD crosses below Signal: Bearish (sell signal)
    - Histogram > 0 and increasing: Strong bullish momentum
    - Histogram < 0 and decreasing: Strong bearish momentum

    Args:
        symbol: Stock ticker symbol
        fast_period: Fast EMA period (default: 12)
        slow_period: Slow EMA period (default: 26)
        signal_period: Signal line EMA period (default: 9)
        data_period: Historical data period

    Returns:
        Dictionary containing:
        - symbol: Stock symbol
        - macd_line: Current MACD line value
        - signal_line: Current signal line value
        - histogram: Current histogram value
        - signal: "bullish", "bearish", or "neutral"
        - crossover: Recent crossover event if any
        - recommendation: Trading recommendation
        - error: Error message if failed

    Example:
        >>> macd = calculate_macd("NVDA")
        >>> print(f"MACD: {macd['macd_line']}, Signal: {macd['signal_line']}")
    """
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=data_period)

        if hist.empty or len(hist) < slow_period + signal_period:
            return {"symbol": symbol.upper(), "error": "Insufficient data"}

        close = hist['Close']

        # Calculate EMAs
        ema_fast = close.ewm(span=fast_period, adjust=False).mean()
        ema_slow = close.ewm(span=slow_period, adjust=False).mean()

        # Calculate MACD Line
        macd_line = ema_fast - ema_slow

        # Calculate Signal Line (EMA of MACD)
        signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()

        # Calculate Histogram
        histogram = macd_line - signal_line

        # Get current values
        current_macd = macd_line.iloc[-1]
        current_signal = signal_line.iloc[-1]
        current_histogram = histogram.iloc[-1]

        # Check for crossovers (look at last 3 periods)
        crossover = None
        if len(histogram) >= 3:
            prev_histogram = histogram.iloc[-2]
            if current_histogram > 0 and prev_histogram <= 0:
                crossover = "bullish_crossover"
            elif current_histogram < 0 and prev_histogram >= 0:
                crossover = "bearish_crossover"

        # Determine signal and action
        if current_histogram > 0:
            if crossover == "bullish_crossover":
                signal = "strong_bullish"
                action = "BUY"
                recommendation = "BUY signal - MACD just crossed above signal line. Fresh bullish momentum."
            else:
                # Check if histogram is increasing (momentum building)
                prev_hist = histogram.iloc[-2] if len(histogram) >= 2 else 0
                if current_histogram > prev_hist:
                    signal = "bullish_accelerating"
                    action = "HOLD/BUY"
                    recommendation = "Bullish momentum accelerating. Hold or add to positions."
                else:
                    signal = "bullish_weakening"
                    action = "HOLD"
                    recommendation = "Bullish but momentum slowing. Hold, watch for crossover."
        elif current_histogram < 0:
            if crossover == "bearish_crossover":
                signal = "strong_bearish"
                action = "TAKE PROFITS"
                recommendation = "SELL signal - MACD just crossed below signal. Consider taking profits."
            else:
                prev_hist = histogram.iloc[-2] if len(histogram) >= 2 else 0
                if current_histogram < prev_hist:
                    signal = "bearish_accelerating"
                    action = "REDUCE/SELL"
                    recommendation = "Bearish momentum accelerating. Reduce exposure or sell."
                else:
                    signal = "bearish_weakening"
                    action = "HOLD"
                    recommendation = "Bearish but selling pressure easing. Watch for reversal."
        else:
            signal = "neutral"
            action = "HOLD"
            recommendation = "MACD at signal line - wait for clear direction."

        return {
            "symbol": symbol.upper(),
            "macd_line": round(current_macd, 4),
            "signal_line": round(current_signal, 4),
            "histogram": round(current_histogram, 4),
            "signal": signal,
            "action": action,
            "crossover": crossover,
            "recommendation": recommendation,
            "settings": f"{fast_period}/{slow_period}/{signal_period}",
            "error": None
        }

    except Exception as e:
        return {"symbol": symbol.upper(), "error": str(e)}


# ============================================================
# BOLLINGER BANDS
# ============================================================

def calculate_bollinger_bands(
    symbol: str,
    period: int = 20,
    std_dev: float = 2.0,
    data_period: str = "3mo"
) -> dict:
    """
    Calculate Bollinger Bands for a stock.

    Bollinger Bands are volatility bands placed above and below
    a moving average. They widen during volatile periods and
    contract during calm periods.

    Formula:
    - Middle Band = 20-period SMA
    - Upper Band = Middle Band + (2 × 20-period standard deviation)
    - Lower Band = Middle Band - (2 × 20-period standard deviation)

    Interpretation:
    - Price near Upper Band: Potentially overbought
    - Price near Lower Band: Potentially oversold
    - Bands widening: Increasing volatility
    - Bands contracting: Decreasing volatility (squeeze)
    - Price breaking above Upper: Strong bullish momentum
    - Price breaking below Lower: Strong bearish momentum

    Args:
        symbol: Stock ticker symbol
        period: SMA period (default: 20)
        std_dev: Standard deviation multiplier (default: 2.0)
        data_period: Historical data period

    Returns:
        Dictionary containing:
        - symbol: Stock symbol
        - current_price: Current stock price
        - upper_band: Upper Bollinger Band
        - middle_band: Middle Band (SMA)
        - lower_band: Lower Bollinger Band
        - band_width: Width between bands (volatility measure)
        - percent_b: Position within bands (0-1)
        - signal: Position-based signal
        - recommendation: Trading recommendation
        - error: Error message if failed

    Example:
        >>> bb = calculate_bollinger_bands("NVDA")
        >>> print(f"Price: {bb['current_price']}, Upper: {bb['upper_band']}")
    """
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=data_period)

        if hist.empty or len(hist) < period:
            return {"symbol": symbol.upper(), "error": "Insufficient data"}

        close = hist['Close']
        current_price = close.iloc[-1]

        # Calculate middle band (SMA)
        middle_band = close.rolling(window=period).mean()

        # Calculate standard deviation
        rolling_std = close.rolling(window=period).std()

        # Calculate upper and lower bands
        upper_band = middle_band + (rolling_std * std_dev)
        lower_band = middle_band - (rolling_std * std_dev)

        # Get current values
        current_upper = upper_band.iloc[-1]
        current_middle = middle_band.iloc[-1]
        current_lower = lower_band.iloc[-1]

        # Calculate %B (position within bands)
        # %B = (Price - Lower Band) / (Upper Band - Lower Band)
        band_range = current_upper - current_lower
        if band_range > 0:
            percent_b = (current_price - current_lower) / band_range
        else:
            percent_b = 0.5

        # Calculate band width (volatility indicator)
        band_width = (current_upper - current_lower) / current_middle * 100

        # Check for squeeze (low volatility)
        avg_width = ((upper_band - lower_band) / middle_band * 100).mean()
        is_squeeze = band_width < avg_width * 0.8

        # Determine signal and action
        if current_price > current_upper:
            signal = "above_upper"
            action = "TAKE PROFITS"
            recommendation = "SELL signal - Price broke above upper band. Overbought, consider taking profits."
        elif current_price < current_lower:
            signal = "below_lower"
            action = "BUY"
            recommendation = "BUY signal - Price broke below lower band. Oversold, potential bounce."
        elif percent_b > 0.9:
            signal = "near_upper"
            action = "TAKE PROFITS"
            recommendation = "Near resistance - consider taking partial profits at upper band."
        elif percent_b > 0.8:
            signal = "approaching_upper"
            action = "HOLD"
            recommendation = "Approaching upper band. Watch for reversal or breakout."
        elif percent_b < 0.1:
            signal = "near_lower"
            action = "BUY"
            recommendation = "Near support - good buying opportunity at lower band."
        elif percent_b < 0.2:
            signal = "approaching_lower"
            action = "HOLD/BUY"
            recommendation = "Approaching lower band. Watch for support bounce."
        else:
            signal = "neutral"
            action = "HOLD"
            recommendation = "Price within bands. No extreme signal."

        if is_squeeze:
            recommendation += " ⚡ SQUEEZE: Low volatility, expect big move soon!"

        return {
            "symbol": symbol.upper(),
            "current_price": round(current_price, PRICE_DECIMALS),
            "upper_band": round(current_upper, PRICE_DECIMALS),
            "middle_band": round(current_middle, PRICE_DECIMALS),
            "lower_band": round(current_lower, PRICE_DECIMALS),
            "band_width": round(band_width, 2),
            "percent_b": round(percent_b, 3),
            "is_squeeze": is_squeeze,
            "signal": signal,
            "action": action,
            "recommendation": recommendation,
            "settings": f"{period} SMA, {std_dev}σ",
            "error": None
        }

    except Exception as e:
        return {"symbol": symbol.upper(), "error": str(e)}


# ============================================================
# MOVING AVERAGES (SMA & EMA)
# ============================================================

def calculate_sma(
    symbol: str,
    periods: List[int] = [20, 50, 200],
    data_period: str = "1y"
) -> dict:
    """
    Calculate Simple Moving Averages (SMA) for a stock.

    SMA is the average price over a specified number of periods.
    Common periods are 20 (short-term), 50 (medium-term), 200 (long-term).

    Formula:
    SMA = Sum of closing prices over N periods / N

    Interpretation:
    - Price above SMA: Bullish
    - Price below SMA: Bearish
    - Golden Cross: 50 SMA crosses above 200 SMA (bullish)
    - Death Cross: 50 SMA crosses below 200 SMA (bearish)

    Args:
        symbol: Stock ticker symbol
        periods: List of SMA periods to calculate
        data_period: Historical data period

    Returns:
        Dictionary containing SMA values and signals

    Example:
        >>> sma = calculate_sma("NVDA", periods=[20, 50, 200])
        >>> print(f"SMA20: {sma['sma_20']}, SMA50: {sma['sma_50']}")
    """
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=data_period)

        max_period = max(periods)
        if hist.empty or len(hist) < max_period:
            return {"symbol": symbol.upper(), "error": "Insufficient data"}

        close = hist['Close']
        current_price = close.iloc[-1]

        result = {
            "symbol": symbol.upper(),
            "current_price": round(current_price, PRICE_DECIMALS),
            "sma_values": {},
            "error": None
        }

        # Calculate each SMA
        for period in periods:
            sma = close.rolling(window=period).mean().iloc[-1]
            result["sma_values"][f"sma_{period}"] = round(sma, PRICE_DECIMALS)

        # Determine trend based on SMAs
        if 50 in periods and 200 in periods:
            sma_50 = result["sma_values"]["sma_50"]
            sma_200 = result["sma_values"]["sma_200"]

            if sma_50 > sma_200:
                result["trend"] = "bullish"
                result["cross"] = "golden_cross_territory"
            else:
                result["trend"] = "bearish"
                result["cross"] = "death_cross_territory"

        # Price position relative to SMAs
        above_count = sum(1 for p in periods if current_price > result["sma_values"][f"sma_{p}"])
        result["price_position"] = f"above {above_count}/{len(periods)} SMAs"

        return result

    except Exception as e:
        return {"symbol": symbol.upper(), "error": str(e)}


def calculate_ema(
    symbol: str,
    periods: List[int] = [12, 26, 50],
    data_period: str = "6mo"
) -> dict:
    """
    Calculate Exponential Moving Averages (EMA) for a stock.

    EMA gives more weight to recent prices, making it more responsive
    to new information than SMA.

    Formula:
    EMA = (Price × Multiplier) + (Previous EMA × (1 - Multiplier))
    Multiplier = 2 / (Period + 1)

    Args:
        symbol: Stock ticker symbol
        periods: List of EMA periods to calculate
        data_period: Historical data period

    Returns:
        Dictionary containing EMA values and signals

    Example:
        >>> ema = calculate_ema("NVDA", periods=[12, 26])
        >>> print(f"EMA12: {ema['ema_12']}")
    """
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=data_period)

        max_period = max(periods)
        if hist.empty or len(hist) < max_period:
            return {"symbol": symbol.upper(), "error": "Insufficient data"}

        close = hist['Close']
        current_price = close.iloc[-1]

        result = {
            "symbol": symbol.upper(),
            "current_price": round(current_price, PRICE_DECIMALS),
            "ema_values": {},
            "error": None
        }

        # Calculate each EMA
        for period in periods:
            ema = close.ewm(span=period, adjust=False).mean().iloc[-1]
            result["ema_values"][f"ema_{period}"] = round(ema, PRICE_DECIMALS)

        # Price position relative to EMAs
        above_count = sum(1 for p in periods if current_price > result["ema_values"][f"ema_{p}"])
        result["price_position"] = f"above {above_count}/{len(periods)} EMAs"

        return result

    except Exception as e:
        return {"symbol": symbol.upper(), "error": str(e)}


# ============================================================
# VOLUME PROFILE (VISIBLE RANGE)
# ============================================================

def calculate_volume_profile(
    symbol: str,
    num_bins: int = 10,
    data_period: str = "3mo"
) -> dict:
    """
    Calculate Volume Profile (Visible Range Volume Profile).

    Volume Profile shows the distribution of trading volume at different
    price levels. It helps identify:
    - Point of Control (POC): Price level with highest volume
    - Value Area: Range where 70% of volume occurred
    - High Volume Nodes: Areas of high liquidity (support/resistance)
    - Low Volume Nodes: Areas of low liquidity (price moves quickly)

    This implementation divides the price range into bins and sums
    volume in each bin to create a volume distribution.

    Args:
        symbol: Stock ticker symbol
        num_bins: Number of price bins (default: 10)
        data_period: Historical data period

    Returns:
        Dictionary containing:
        - symbol: Stock symbol
        - poc: Point of Control (highest volume price)
        - value_area_high: Upper bound of value area
        - value_area_low: Lower bound of value area
        - distribution: List of price levels and their volumes
        - error: Error message if failed

    Example:
        >>> vp = calculate_volume_profile("NVDA")
        >>> print(f"POC: ${vp['poc']}")
    """
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=data_period)

        if hist.empty or len(hist) < 5:
            return {"symbol": symbol.upper(), "error": "Insufficient data"}

        # Get price range
        price_high = hist['High'].max()
        price_low = hist['Low'].min()
        price_range = price_high - price_low

        if price_range == 0:
            return {"symbol": symbol.upper(), "error": "No price variation"}

        # Create price bins
        bin_size = price_range / num_bins
        bins = []
        for i in range(num_bins):
            bin_low = price_low + (i * bin_size)
            bin_high = price_low + ((i + 1) * bin_size)
            bins.append({
                "bin_low": round(bin_low, PRICE_DECIMALS),
                "bin_high": round(bin_high, PRICE_DECIMALS),
                "bin_mid": round((bin_low + bin_high) / 2, PRICE_DECIMALS),
                "volume": 0
            })

        # Distribute volume into bins
        # Use typical price (H+L+C)/3 to assign each bar's volume to a bin
        total_volume = 0
        for _, row in hist.iterrows():
            typical_price = (row['High'] + row['Low'] + row['Close']) / 3
            volume = row['Volume']
            total_volume += volume

            # Find which bin this price falls into
            bin_index = int((typical_price - price_low) / bin_size)
            bin_index = max(0, min(num_bins - 1, bin_index))  # Clamp to valid range
            bins[bin_index]['volume'] += volume

        # Calculate percentages and find POC
        max_volume = 0
        poc_bin = None
        for bin_data in bins:
            bin_data['volume_pct'] = round(bin_data['volume'] / total_volume * 100, 2) if total_volume > 0 else 0
            if bin_data['volume'] > max_volume:
                max_volume = bin_data['volume']
                poc_bin = bin_data

        # Calculate Value Area (70% of volume around POC)
        sorted_bins = sorted(bins, key=lambda x: x['volume'], reverse=True)
        value_area_volume = 0
        value_area_bins = []
        target_volume = total_volume * 0.7

        for bin_data in sorted_bins:
            if value_area_volume < target_volume:
                value_area_bins.append(bin_data)
                value_area_volume += bin_data['volume']

        value_area_prices = [b['bin_mid'] for b in value_area_bins]
        value_area_high = max(value_area_prices) if value_area_prices else price_high
        value_area_low = min(value_area_prices) if value_area_prices else price_low

        current_price = hist['Close'].iloc[-1]

        return {
            "symbol": symbol.upper(),
            "current_price": round(current_price, PRICE_DECIMALS),
            "poc": poc_bin['bin_mid'] if poc_bin else None,
            "poc_volume_pct": poc_bin['volume_pct'] if poc_bin else 0,
            "value_area_high": round(value_area_high, PRICE_DECIMALS),
            "value_area_low": round(value_area_low, PRICE_DECIMALS),
            "price_range_high": round(price_high, PRICE_DECIMALS),
            "price_range_low": round(price_low, PRICE_DECIMALS),
            "distribution": bins,
            "period": data_period,
            "error": None
        }

    except Exception as e:
        return {"symbol": symbol.upper(), "error": str(e)}


# ============================================================
# VOLUME DELTA (FOOTPRINT APPROXIMATION)
# ============================================================

def calculate_volume_delta(
    symbol: str,
    data_period: str = "1mo"
) -> dict:
    """
    Calculate Volume Delta (Buy/Sell Pressure Approximation).

    IMPORTANT LIMITATION:
    True Volume Delta requires tick-level data with buy/sell classification,
    which is not available in standard OHLCV data. This implementation uses
    an APPROXIMATION based on price bar analysis:

    Approximation Method:
    1. For each bar, estimate buy vs sell volume using the close position
       within the bar's range:
       - Buy Volume ≈ Volume × ((Close - Low) / (High - Low))
       - Sell Volume ≈ Volume × ((High - Close) / (High - Low))
    2. Delta = Buy Volume - Sell Volume

    This approximation assumes:
    - If price closes near the high, buying pressure dominated
    - If price closes near the low, selling pressure dominated
    - The ratio of close position reflects buy/sell distribution

    Limitations:
    - Does not account for actual trade direction
    - Ignores order flow dynamics
    - May be inaccurate for bars with equal open/close
    - Best used as a relative indicator, not absolute measure

    Args:
        symbol: Stock ticker symbol
        data_period: Historical data period

    Returns:
        Dictionary containing:
        - symbol: Stock symbol
        - current_delta: Latest bar's delta
        - cumulative_delta: Sum of recent deltas
        - delta_trend: Rising/falling cumulative delta
        - buy_pressure: Percentage of buy volume
        - signal: Interpretation of delta
        - error: Error message if failed

    Example:
        >>> delta = calculate_volume_delta("NVDA")
        >>> print(f"Delta: {delta['current_delta']}, Trend: {delta['delta_trend']}")
    """
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=data_period)

        if hist.empty or len(hist) < 5:
            return {"symbol": symbol.upper(), "error": "Insufficient data"}

        deltas = []
        buy_volumes = []
        sell_volumes = []

        for _, row in hist.iterrows():
            high = row['High']
            low = row['Low']
            close = row['Close']
            volume = row['Volume']

            bar_range = high - low
            if bar_range > 0:
                # Calculate buy/sell ratio based on close position
                buy_ratio = (close - low) / bar_range
                sell_ratio = (high - close) / bar_range

                buy_vol = volume * buy_ratio
                sell_vol = volume * sell_ratio
            else:
                # If no range (rare), split evenly
                buy_vol = volume * 0.5
                sell_vol = volume * 0.5

            buy_volumes.append(buy_vol)
            sell_volumes.append(sell_vol)
            deltas.append(buy_vol - sell_vol)

        # Calculate metrics
        current_delta = deltas[-1]
        cumulative_delta = sum(deltas[-10:])  # Last 10 bars
        total_buy = sum(buy_volumes[-10:])
        total_sell = sum(sell_volumes[-10:])
        total_vol = total_buy + total_sell

        buy_pressure = (total_buy / total_vol * 100) if total_vol > 0 else 50

        # Determine trend
        first_half = sum(deltas[-10:-5]) if len(deltas) >= 10 else sum(deltas[:len(deltas)//2])
        second_half = sum(deltas[-5:]) if len(deltas) >= 5 else sum(deltas[len(deltas)//2:])

        if second_half > first_half:
            delta_trend = "rising"
        elif second_half < first_half:
            delta_trend = "falling"
        else:
            delta_trend = "flat"

        # Determine signal and action
        if buy_pressure > 65 and delta_trend == "rising":
            signal = "strong_buying"
            action = "BUY"
            recommendation = "BUY signal - Strong institutional buying. Accumulation phase."
        elif buy_pressure > 60 and delta_trend == "rising":
            signal = "buying"
            action = "HOLD/BUY"
            recommendation = "Buying pressure increasing. Good for entries or adding."
        elif buy_pressure > 55:
            signal = "mild_buying"
            action = "HOLD"
            recommendation = "Mild buying pressure. Trend supportive."
        elif buy_pressure < 35 and delta_trend == "falling":
            signal = "strong_selling"
            action = "TAKE PROFITS"
            recommendation = "SELL signal - Heavy distribution. Consider taking profits."
        elif buy_pressure < 40 and delta_trend == "falling":
            signal = "selling"
            action = "REDUCE"
            recommendation = "Selling pressure accelerating. Reduce exposure."
        elif buy_pressure < 45:
            signal = "mild_selling"
            action = "HOLD"
            recommendation = "Mild selling pressure. Watch for continuation."
        else:
            signal = "neutral"
            action = "HOLD"
            recommendation = "Balanced volume. No clear institutional bias."

        return {
            "symbol": symbol.upper(),
            "current_delta": round(current_delta, 0),
            "cumulative_delta_10bar": round(cumulative_delta, 0),
            "buy_pressure_pct": round(buy_pressure, 1),
            "sell_pressure_pct": round(100 - buy_pressure, 1),
            "delta_trend": delta_trend,
            "signal": signal,
            "action": action,
            "recommendation": recommendation,
            "note": "Approximation using OHLCV data - not actual order flow",
            "error": None
        }

    except Exception as e:
        return {"symbol": symbol.upper(), "error": str(e)}


# ============================================================
# COMPREHENSIVE ANALYSIS
# ============================================================

def get_full_analysis(symbol: str) -> dict:
    """
    Get a comprehensive technical analysis for a stock.

    Combines all indicators into a single report with overall signals.

    Args:
        symbol: Stock ticker symbol

    Returns:
        Dictionary with all indicator values and combined analysis

    Example:
        >>> analysis = get_full_analysis("NVDA")
        >>> print(f"Overall: {analysis['overall_signal']}")
    """
    try:
        rsi = calculate_rsi(symbol)
        macd = calculate_macd(symbol)
        bb = calculate_bollinger_bands(symbol)
        sma = calculate_sma(symbol)
        delta = calculate_volume_delta(symbol)

        # Count bullish/bearish signals and actions
        bullish = 0
        bearish = 0
        buy_signals = 0
        sell_signals = 0

        # RSI
        rsi_action = rsi.get('action', '')
        if rsi.get('signal') in ['oversold', 'extremely_oversold', 'bullish']:
            bullish += 1
        elif rsi.get('signal') in ['overbought', 'extremely_overbought', 'bearish']:
            bearish += 1
        if 'BUY' in rsi_action:
            buy_signals += 1
        if 'TAKE PROFITS' in rsi_action or 'SELL' in rsi_action:
            sell_signals += 1

        # MACD
        macd_action = macd.get('action', '')
        if 'bullish' in str(macd.get('signal', '')):
            bullish += 1
        elif 'bearish' in str(macd.get('signal', '')):
            bearish += 1
        if 'BUY' in macd_action:
            buy_signals += 1
        if 'TAKE PROFITS' in macd_action or 'SELL' in macd_action:
            sell_signals += 1

        # Bollinger Bands
        bb_action = bb.get('action', '')
        if bb.get('signal') in ['below_lower', 'near_lower']:
            bullish += 1
        elif bb.get('signal') in ['above_upper', 'near_upper']:
            bearish += 1
        if 'BUY' in bb_action:
            buy_signals += 1
        if 'TAKE PROFITS' in bb_action or 'SELL' in bb_action:
            sell_signals += 1

        # Volume Delta
        delta_action = delta.get('action', '')
        if 'buying' in str(delta.get('signal', '')):
            bullish += 1
        elif 'selling' in str(delta.get('signal', '')):
            bearish += 1
        if 'BUY' in delta_action:
            buy_signals += 1
        if 'TAKE PROFITS' in delta_action or 'SELL' in delta_action or 'REDUCE' in delta_action:
            sell_signals += 1

        # Determine overall signal and action
        if bullish >= bearish + 2:
            overall = "bullish"
        elif bearish >= bullish + 2:
            overall = "bearish"
        elif bullish > bearish:
            overall = "slightly_bullish"
        elif bearish > bullish:
            overall = "slightly_bearish"
        else:
            overall = "neutral"

        # Determine overall action recommendation
        if buy_signals >= 3:
            overall_action = "STRONG BUY"
            action_detail = "Multiple indicators suggest buying opportunity."
        elif buy_signals >= 2 and sell_signals == 0:
            overall_action = "BUY"
            action_detail = "Good setup for new positions."
        elif sell_signals >= 3:
            overall_action = "STRONG SELL"
            action_detail = "Multiple indicators suggest taking profits."
        elif sell_signals >= 2 and buy_signals == 0:
            overall_action = "TAKE PROFITS"
            action_detail = "Consider reducing exposure."
        elif buy_signals > sell_signals:
            overall_action = "LEAN BUY"
            action_detail = "More buy signals than sell. Watch for confirmation."
        elif sell_signals > buy_signals:
            overall_action = "LEAN SELL"
            action_detail = "More sell signals than buy. Consider profits."
        else:
            overall_action = "HOLD"
            action_detail = "Mixed signals. Wait for clearer setup."

        return {
            "symbol": symbol.upper(),
            "rsi": rsi,
            "macd": macd,
            "bollinger_bands": bb,
            "moving_averages": sma,
            "volume_delta": delta,
            "bullish_signals": bullish,
            "bearish_signals": bearish,
            "buy_signals": buy_signals,
            "sell_signals": sell_signals,
            "overall_signal": overall,
            "overall_action": overall_action,
            "action_detail": action_detail,
            "error": None
        }

    except Exception as e:
        return {"symbol": symbol.upper(), "error": str(e)}


def format_analysis_message(analysis: dict) -> str:
    """
    Format comprehensive analysis into a Telegram message.

    Args:
        analysis: Result from get_full_analysis()

    Returns:
        Formatted string for display
    """
    if analysis.get('error'):
        return f"❌ Error: {analysis['error']}"

    symbol = analysis['symbol']
    rsi = analysis.get('rsi', {})
    macd = analysis.get('macd', {})
    bb = analysis.get('bollinger_bands', {})
    delta = analysis.get('volume_delta', {})
    overall = analysis.get('overall_signal', 'neutral')
    overall_action = analysis.get('overall_action', 'HOLD')
    action_detail = analysis.get('action_detail', '')

    # Action emoji
    if 'BUY' in overall_action:
        action_emoji = "🟢"
    elif 'SELL' in overall_action or 'PROFIT' in overall_action:
        action_emoji = "🔴"
    else:
        action_emoji = "🟡"

    # Overall emoji
    if 'bullish' in overall:
        overall_emoji = "📈"
    elif 'bearish' in overall:
        overall_emoji = "📉"
    else:
        overall_emoji = "➖"

    lines = [
        f"📊 **{symbol} Technical Analysis**",
        f"",
        f"━━━━━━━━━━━━━━━━━━━━━",
        f"🎯 **ACTION: {action_emoji} {overall_action}**",
        f"_{action_detail}_",
        f"━━━━━━━━━━━━━━━━━━━━━",
        f"",
        f"**Trend:** {overall_emoji} {overall.replace('_', ' ').title()}",
        f"Buy Signals: {analysis.get('buy_signals', 0)} | Sell Signals: {analysis.get('sell_signals', 0)}",
        f"",
    ]

    # RSI with action
    if not rsi.get('error'):
        rsi_action = rsi.get('action', 'HOLD')
        rsi_emoji = "🟢" if 'BUY' in rsi_action else "🔴" if 'PROFIT' in rsi_action or 'SELL' in rsi_action else "🟡"
        lines.append(f"**RSI ({rsi['period']}):** {rsi['value']} → {rsi_emoji} {rsi_action}")
        lines.append(f"   _{rsi['recommendation']}_")
        lines.append("")

    # MACD with action
    if not macd.get('error'):
        macd_action = macd.get('action', 'HOLD')
        macd_emoji = "🟢" if 'BUY' in macd_action else "🔴" if 'PROFIT' in macd_action or 'SELL' in macd_action else "🟡"
        lines.append(f"**MACD ({macd['settings']}):** → {macd_emoji} {macd_action}")
        lines.append(f"   Line: {macd['macd_line']} | Signal: {macd['signal_line']} | Hist: {macd['histogram']}")
        if macd.get('crossover'):
            lines.append(f"   ⚡ {macd['crossover'].replace('_', ' ').title()}")
        lines.append(f"   _{macd['recommendation']}_")
        lines.append("")

    # Bollinger Bands with action
    if not bb.get('error'):
        bb_action = bb.get('action', 'HOLD')
        bb_emoji = "🟢" if 'BUY' in bb_action else "🔴" if 'PROFIT' in bb_action or 'SELL' in bb_action else "🟡"
        lines.append(f"**Bollinger Bands:** → {bb_emoji} {bb_action}")
        lines.append(f"   Price ${bb['current_price']} | %B: {bb['percent_b']}")
        lines.append(f"   Range: ${bb['lower_band']} - ${bb['upper_band']}")
        if bb.get('is_squeeze'):
            lines.append(f"   ⚡ SQUEEZE - Expect big move!")
        lines.append(f"   _{bb['recommendation']}_")
        lines.append("")

    # Volume Delta with action
    if not delta.get('error'):
        delta_action = delta.get('action', 'HOLD')
        delta_emoji = "🟢" if 'BUY' in delta_action else "🔴" if 'PROFIT' in delta_action or 'SELL' in delta_action or 'REDUCE' in delta_action else "🟡"
        lines.append(f"**Volume Delta:** → {delta_emoji} {delta_action}")
        lines.append(f"   Buy: {delta['buy_pressure_pct']}% | Sell: {delta['sell_pressure_pct']}% | Trend: {delta['delta_trend']}")
        lines.append(f"   _{delta['recommendation']}_")
        lines.append("")

    lines.append("━━━━━━━━━━━━━━━━━━━━━")
    lines.append(f"⚠️ _Not financial advice. Do your own research._")

    return "\n".join(lines)


# ============================================================
# TESTING
# ============================================================
if __name__ == "__main__":
    print("Testing Technical Indicators Module")
    print("=" * 50)

    symbol = "NVDA"

    print(f"\n1. RSI for {symbol}...")
    rsi = calculate_rsi(symbol)
    print(f"   RSI: {rsi.get('value')} - {rsi.get('signal')}")

    print(f"\n2. MACD for {symbol}...")
    macd = calculate_macd(symbol)
    print(f"   MACD: {macd.get('macd_line')}, Signal: {macd.get('signal_line')}")
    print(f"   Histogram: {macd.get('histogram')} - {macd.get('signal')}")

    print(f"\n3. Bollinger Bands for {symbol}...")
    bb = calculate_bollinger_bands(symbol)
    print(f"   Upper: {bb.get('upper_band')}, Lower: {bb.get('lower_band')}")
    print(f"   Price: {bb.get('current_price')}, %B: {bb.get('percent_b')}")

    print(f"\n4. Volume Delta for {symbol}...")
    delta = calculate_volume_delta(symbol)
    print(f"   Buy Pressure: {delta.get('buy_pressure_pct')}%")
    print(f"   Delta Trend: {delta.get('delta_trend')}")

    print(f"\n5. Full Analysis for {symbol}...")
    analysis = get_full_analysis(symbol)
    print(f"   Overall: {analysis.get('overall_signal')}")
    print(f"   Bullish: {analysis.get('bullish_signals')}, Bearish: {analysis.get('bearish_signals')}")

    print("\n" + "=" * 50)
    print("Testing complete!")
