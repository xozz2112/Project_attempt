"""
metrics.py - Performance metrics calculation.

Calculates key financial performance indicators:
  - Total Return, Annualized Return
  - Sharpe Ratio, Maximum Drawdown, Volatility
  - Buy & Hold comparison

Demonstrates: Math operations, lists, loops, dictionaries, functions
"""

import math


def calculate_total_return(initial_capital, final_value):
    """
    Calculates the total return as a percentage.

    :param initial_capital: Starting portfolio value (float)
    :param final_value: Ending portfolio value (float)
    :return: Total return as percentage (float)
    """
    if initial_capital <= 0:
        return 0.0
    return round(((final_value - initial_capital) / initial_capital) * 100, 2)


def calculate_annualized_return(total_return_pct, num_trading_days):
    """
    Converts total return to annualized equivalent. Uses 252 trading days/year.

    :param total_return_pct: Total return as percentage (float)
    :param num_trading_days: Number of trading days (int)
    :return: Annualized return as percentage (float)
    """
    if num_trading_days <= 0:
        return 0.0
    years = num_trading_days / 252
    total_return_dec = total_return_pct / 100
    try:
        if total_return_dec <= -1:
            return -100.0
        annualized = ((1 + total_return_dec) ** (1 / years) - 1) * 100
        return round(annualized, 2)
    except (ValueError, ZeroDivisionError):
        return 0.0


def calculate_volatility(daily_returns):
    """
    Calculates annualized volatility of daily returns.

    :param daily_returns: List of daily return decimals (list of float)
    :return: Annualized volatility as percentage (float)
    """
    if len(daily_returns) < 2:
        return 0.0
    total = 0
    count = 0
    for r in daily_returns:
        if r is not None:
            total += r
            count += 1
    if count == 0:
        return 0.0
    mean = total / count
    variance_sum = 0
    for r in daily_returns:
        if r is not None:
            variance_sum += (r - mean) ** 2
    daily_std = math.sqrt(variance_sum / count)
    return round(daily_std * math.sqrt(252) * 100, 2)


def calculate_sharpe_ratio(daily_returns, risk_free_rate=0.04):
    """
    Calculates the Sharpe Ratio (risk-adjusted return).

    :param daily_returns: List of daily return decimals (list of float)
    :param risk_free_rate: Annual risk-free rate (float)
    :return: Sharpe ratio (float)
    """
    if len(daily_returns) < 2:
        return 0.0
    total = 0
    count = 0
    for r in daily_returns:
        if r is not None:
            total += r
            count += 1
    if count == 0:
        return 0.0
    mean_daily = total / count
    daily_rf = risk_free_rate / 252
    variance_sum = 0
    for r in daily_returns:
        if r is not None:
            variance_sum += (r - mean_daily) ** 2
    daily_std = math.sqrt(variance_sum / count)
    if daily_std == 0:
        return 0.0
    return round(((mean_daily - daily_rf) / daily_std) * math.sqrt(252), 2)


def calculate_max_drawdown(daily_values):
    """
    Calculates the Maximum Drawdown (worst peak-to-trough decline).

    :param daily_values: List of daily portfolio values (list of float)
    :return: Dictionary with max drawdown info
    """
    if len(daily_values) == 0:
        return {"max_drawdown": 0.0, "peak_index": 0, "trough_index": 0}

    peak = daily_values[0]
    peak_index = 0
    max_drawdown = 0.0
    max_dd_peak = 0
    max_dd_trough = 0

    for i in range(len(daily_values)):
        if daily_values[i] > peak:
            peak = daily_values[i]
            peak_index = i
        if peak > 0:
            drawdown = (daily_values[i] - peak) / peak
            if drawdown < max_drawdown:
                max_drawdown = drawdown
                max_dd_peak = peak_index
                max_dd_trough = i

    return {
        "max_drawdown": round(max_drawdown * 100, 2),
        "peak_index": max_dd_peak,
        "trough_index": max_dd_trough
    }


def calculate_buy_and_hold(prices, initial_capital):
    """
    Calculates the return of a simple buy-and-hold strategy.

    :param prices: List of closing prices (list of float)
    :param initial_capital: Starting amount (float)
    :return: Dictionary with buy & hold performance
    """
    if len(prices) == 0 or prices[0] <= 0:
        return {"final_value": initial_capital, "return_pct": 0.0, "daily_values": []}

    shares = int(initial_capital / prices[0])
    leftover_cash = initial_capital - (shares * prices[0])

    daily_values = []
    for price in prices:
        value = leftover_cash + (shares * price)
        daily_values.append(round(value, 2))

    final_value = daily_values[-1]
    return_pct = ((final_value - initial_capital) / initial_capital) * 100

    return {
        "final_value": round(final_value, 2),
        "return_pct": round(return_pct, 2),
        "daily_values": daily_values
    }


def calculate_all_metrics(portfolio, prices, dates):
    """
    Calculates all performance metrics for a completed backtest.

    :param portfolio: Completed portfolio dictionary (dict)
    :param prices: List of closing prices (list of float)
    :param dates: List of date strings (list of str)
    :return: Dictionary containing all calculated metrics
    """
    initial = portfolio["initial_capital"]
    final = portfolio["daily_values"][-1] if portfolio["daily_values"] else initial
    daily_returns = portfolio["daily_returns"]
    daily_values = portfolio["daily_values"]
    num_days = len(prices)

    total_return = calculate_total_return(initial, final)
    annualized_return = calculate_annualized_return(total_return, num_days)
    volatility = calculate_volatility(daily_returns)
    sharpe = calculate_sharpe_ratio(daily_returns)
    drawdown_info = calculate_max_drawdown(daily_values)
    buy_hold = calculate_buy_and_hold(prices, initial)

    return {
        "initial_capital": initial,
        "final_value": round(final, 2),
        "total_return_pct": total_return,
        "annualized_return_pct": annualized_return,
        "volatility_pct": volatility,
        "sharpe_ratio": sharpe,
        "max_drawdown_pct": drawdown_info["max_drawdown"],
        "num_trading_days": num_days,
        "start_date": dates[0] if dates else "N/A",
        "end_date": dates[-1] if dates else "N/A",
        "buy_hold_return_pct": buy_hold["return_pct"],
        "buy_hold_final_value": buy_hold["final_value"],
        "buy_hold_daily_values": buy_hold["daily_values"],
        "alpha": round(total_return - buy_hold["return_pct"], 2)
    }
