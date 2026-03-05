"""
strategies.py - Trading strategy implementations.

Contains three classic quantitative trading strategies:
  1. Moving Average Crossover - Trend-following strategy
  2. RSI (Relative Strength Index) - Momentum strategy
  3. Bollinger Bands - Volatility-based strategy

Each strategy generates a list of "BUY", "SELL", or "HOLD" signals.

Demonstrates: Lists, for/while loops, if/elif/else, functions, math operations
"""

import math


def simple_moving_average(prices, window):
    """
    Calculates the Simple Moving Average (SMA) for a list of prices.

    :param prices: List of closing prices (list of float)
    :param window: Number of days to average over (int)
    :return: List of SMA values (list of float/None)
    """
    sma = []
    for i in range(len(prices)):
        if i < window - 1:
            sma.append(None)
        else:
            total = 0
            for j in range(i - window + 1, i + 1):
                total += prices[j]
            sma.append(round(total / window, 4))
    return sma


def standard_deviation(values):
    """
    Calculates the standard deviation of a list of numbers.

    :param values: List of numeric values (list of float)
    :return: Standard deviation (float)
    """
    if len(values) == 0:
        return 0.0
    total = 0
    for v in values:
        total += v
    mean = total / len(values)
    variance_sum = 0
    for v in values:
        variance_sum += (v - mean) ** 2
    return math.sqrt(variance_sum / len(values))


def strategy_ma_crossover(prices, short_window=20, long_window=50):
    """
    Moving Average Crossover Strategy.

    BUY when short MA crosses above long MA.
    SELL when short MA crosses below long MA.

    :param prices: List of closing prices (list of float)
    :param short_window: Period for the fast MA (int)
    :param long_window: Period for the slow MA (int)
    :return: Tuple of (signals list, strategy_data dict)
    """
    short_ma = simple_moving_average(prices, short_window)
    long_ma = simple_moving_average(prices, long_window)
    signals = []

    for i in range(len(prices)):
        if short_ma[i] is None or long_ma[i] is None:
            signals.append("HOLD")
            continue
        if i == 0 or short_ma[i - 1] is None or long_ma[i - 1] is None:
            signals.append("HOLD")
            continue

        prev_diff = short_ma[i - 1] - long_ma[i - 1]
        curr_diff = short_ma[i] - long_ma[i]

        if prev_diff <= 0 and curr_diff > 0:
            signals.append("BUY")
        elif prev_diff >= 0 and curr_diff < 0:
            signals.append("SELL")
        else:
            signals.append("HOLD")

    strategy_data = {
        "name": f"MA Crossover ({short_window}/{long_window})",
        "short_ma": short_ma,
        "long_ma": long_ma,
        "short_window": short_window,
        "long_window": long_window
    }
    return signals, strategy_data


def calculate_rsi(prices, period=14):
    """
    Calculates the Relative Strength Index (RSI).

    :param prices: List of closing prices (list of float)
    :param period: Lookback period (int)
    :return: List of RSI values (list of float/None)
    """
    rsi_values = []
    if len(prices) < period + 1:
        return [None] * len(prices)

    changes = [None]
    for i in range(1, len(prices)):
        changes.append(prices[i] - prices[i - 1])

    for i in range(len(prices)):
        if i < period:
            rsi_values.append(None)
            continue

        avg_gain = 0
        avg_loss = 0
        count = 0
        for j in range(i - period + 1, i + 1):
            if changes[j] is not None:
                if changes[j] > 0:
                    avg_gain += changes[j]
                elif changes[j] < 0:
                    avg_loss += abs(changes[j])
                count += 1

        if count > 0:
            avg_gain = avg_gain / count
            avg_loss = avg_loss / count

        if avg_loss == 0:
            rsi = 100.0
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))

        rsi_values.append(round(rsi, 2))
    return rsi_values


def strategy_rsi(prices, period=14, oversold=30, overbought=70):
    """
    RSI Strategy. BUY when oversold, SELL when overbought.

    :param prices: List of closing prices (list of float)
    :param period: RSI calculation period (int)
    :param oversold: RSI level below which to buy (float)
    :param overbought: RSI level above which to sell (float)
    :return: Tuple of (signals list, strategy_data dict)
    """
    rsi_values = calculate_rsi(prices, period)
    signals = []

    for i in range(len(prices)):
        if rsi_values[i] is None:
            signals.append("HOLD")
        elif rsi_values[i] < oversold:
            signals.append("BUY")
        elif rsi_values[i] > overbought:
            signals.append("SELL")
        else:
            signals.append("HOLD")

    strategy_data = {
        "name": f"RSI ({period}, {oversold}/{overbought})",
        "rsi": rsi_values,
        "period": period,
        "oversold": oversold,
        "overbought": overbought
    }
    return signals, strategy_data


def strategy_bollinger_bands(prices, window=20, num_std=2):
    """
    Bollinger Bands Strategy. BUY at lower band, SELL at upper band.

    :param prices: List of closing prices (list of float)
    :param window: Period for SMA and standard deviation (int)
    :param num_std: Number of standard deviations for bands (float)
    :return: Tuple of (signals list, strategy_data dict)
    """
    middle_band = simple_moving_average(prices, window)
    upper_band = []
    lower_band = []

    for i in range(len(prices)):
        if middle_band[i] is None:
            upper_band.append(None)
            lower_band.append(None)
        else:
            window_prices = prices[i - window + 1: i + 1]
            std = standard_deviation(window_prices)
            upper_band.append(round(middle_band[i] + num_std * std, 4))
            lower_band.append(round(middle_band[i] - num_std * std, 4))

    signals = []
    for i in range(len(prices)):
        if upper_band[i] is None or lower_band[i] is None:
            signals.append("HOLD")
        elif prices[i] <= lower_band[i]:
            signals.append("BUY")
        elif prices[i] >= upper_band[i]:
            signals.append("SELL")
        else:
            signals.append("HOLD")

    strategy_data = {
        "name": f"Bollinger Bands ({window}, {num_std}std)",
        "middle_band": middle_band,
        "upper_band": upper_band,
        "lower_band": lower_band,
        "window": window,
        "num_std": num_std
    }
    return signals, strategy_data


def get_available_strategies():
    """
    Returns a dictionary of available strategies.

    :return: Dictionary mapping strategy ID to (name, description) tuple
    """
    return {
        "1": ("MA Crossover", "Uses two moving averages to detect trend changes"),
        "2": ("RSI", "Buys oversold stocks, sells overbought stocks"),
        "3": ("Bollinger Bands", "Trades based on price volatility bands")
    }


def run_strategy(strategy_id, prices):
    """
    Runs a selected strategy on the given price data.

    :param strategy_id: Strategy identifier "1", "2", or "3" (str)
    :param prices: List of closing prices (list of float)
    :return: Tuple of (signals list, strategy_data dict)
    """
    if strategy_id == "1":
        return strategy_ma_crossover(prices)
    elif strategy_id == "2":
        return strategy_rsi(prices)
    elif strategy_id == "3":
        return strategy_bollinger_bands(prices)
    else:
        raise ValueError(f"Unknown strategy ID: {strategy_id}")
