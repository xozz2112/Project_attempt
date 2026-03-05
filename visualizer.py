"""
visualizer.py - Data visualization with matplotlib.

Creates professional charts: price with signals, portfolio performance,
drawdown chart, and trade profit/loss distribution.

Demonstrates: External library usage (matplotlib), lists, loops, functions
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os


def _get_tick_positions_and_labels(dates, max_ticks=10):
    """
    Selects evenly spaced dates for x-axis labels.

    :param dates: List of date strings (list of str)
    :param max_ticks: Maximum number of ticks (int)
    :return: Tuple of (positions list, labels list)
    """
    if len(dates) <= max_ticks:
        return list(range(len(dates))), dates
    step = len(dates) // max_ticks
    positions = []
    labels = []
    for i in range(0, len(dates), step):
        positions.append(i)
        labels.append(dates[i])
    return positions, labels


def plot_price_and_signals(prices, dates, signals, strategy_data, ticker, output_path):
    """
    Creates price chart with buy/sell signals overlaid.

    :param prices: List of closing prices (list of float)
    :param dates: List of date strings (list of str)
    :param signals: List of signal strings (list of str)
    :param strategy_data: Dictionary with indicator data (dict)
    :param ticker: Stock ticker symbol (str)
    :param output_path: File path to save chart (str)
    :return: None
    """
    fig, ax = plt.subplots(figsize=(14, 7))
    x = list(range(len(prices)))

    ax.plot(x, prices, color="#2196F3", linewidth=1.2, label=f"{ticker} Price", zorder=2)

    if "short_ma" in strategy_data:
        short_ma = strategy_data["short_ma"]
        long_ma = strategy_data["long_ma"]
        short_x = [i for i in range(len(short_ma)) if short_ma[i] is not None]
        short_y = [short_ma[i] for i in short_x]
        long_x = [i for i in range(len(long_ma)) if long_ma[i] is not None]
        long_y = [long_ma[i] for i in long_x]
        ax.plot(short_x, short_y, color="#FF9800", linewidth=1, alpha=0.8,
                label=f"SMA {strategy_data['short_window']}", linestyle="--")
        ax.plot(long_x, long_y, color="#9C27B0", linewidth=1, alpha=0.8,
                label=f"SMA {strategy_data['long_window']}", linestyle="--")

    elif "upper_band" in strategy_data:
        upper = strategy_data["upper_band"]
        lower = strategy_data["lower_band"]
        middle = strategy_data["middle_band"]
        valid_x = [i for i in range(len(upper)) if upper[i] is not None]
        upper_y = [upper[i] for i in valid_x]
        lower_y = [lower[i] for i in valid_x]
        middle_y = [middle[i] for i in valid_x]
        ax.plot(valid_x, middle_y, color="#FF9800", linewidth=1, alpha=0.6, label="Middle Band", linestyle="--")
        ax.plot(valid_x, upper_y, color="#F44336", linewidth=0.8, alpha=0.5, label="Upper Band", linestyle=":")
        ax.plot(valid_x, lower_y, color="#4CAF50", linewidth=0.8, alpha=0.5, label="Lower Band", linestyle=":")
        ax.fill_between(valid_x, lower_y, upper_y, alpha=0.08, color="#9C27B0")

    buy_x = [i for i in range(len(signals)) if signals[i] == "BUY"]
    buy_y = [prices[i] for i in buy_x]
    sell_x = [i for i in range(len(signals)) if signals[i] == "SELL"]
    sell_y = [prices[i] for i in sell_x]

    ax.scatter(buy_x, buy_y, marker="^", color="#4CAF50", s=100, zorder=5,
               label=f"BUY ({len(buy_x)})", edgecolors="darkgreen", linewidth=0.5)
    ax.scatter(sell_x, sell_y, marker="v", color="#F44336", s=100, zorder=5,
               label=f"SELL ({len(sell_x)})", edgecolors="darkred", linewidth=0.5)

    ax.set_title(f"{ticker} - {strategy_data.get('name', '')}", fontsize=16, fontweight="bold")
    ax.set_ylabel("Price ($)")
    ax.set_xlabel("Date")
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(True, alpha=0.3)

    tick_pos, tick_labels = _get_tick_positions_and_labels(dates)
    ax.set_xticks(tick_pos)
    ax.set_xticklabels(tick_labels, rotation=45, ha="right", fontsize=8)
    fig.tight_layout()

    try:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"  [OK] Price chart saved to: {output_path}")
    except IOError as e:
        print(f"  [ERROR] Could not save chart: {e}")
    plt.close(fig)


def plot_portfolio_performance(daily_values, buy_hold_values, dates, metrics, ticker, output_path):
    """
    Creates portfolio performance chart comparing strategy vs buy-and-hold.

    :param daily_values: Strategy daily portfolio values (list of float)
    :param buy_hold_values: Buy-and-hold daily values (list of float)
    :param dates: List of date strings (list of str)
    :param metrics: Performance metrics dictionary (dict)
    :param ticker: Stock ticker symbol (str)
    :param output_path: File path to save chart (str)
    :return: None
    """
    fig, ax = plt.subplots(figsize=(14, 6))
    x = list(range(len(daily_values)))

    ax.plot(x, daily_values, color="#2196F3", linewidth=1.5,
            label=f"Strategy: {metrics['total_return_pct']:+.1f}%")
    if len(buy_hold_values) == len(x):
        ax.plot(x, buy_hold_values, color="#9E9E9E", linewidth=1.2, linestyle="--", alpha=0.7,
                label=f"Buy & Hold: {metrics['buy_hold_return_pct']:+.1f}%")

    ax.axhline(y=metrics["initial_capital"], color="#FF9800", linewidth=0.8, linestyle=":", alpha=0.5,
               label=f"Initial: ${metrics['initial_capital']:,.0f}")

    ax.set_title(f"{ticker} - Portfolio Performance", fontsize=16, fontweight="bold")
    ax.set_ylabel("Portfolio Value ($)")
    ax.set_xlabel("Date")
    ax.legend(loc="upper left", fontsize=10)
    ax.grid(True, alpha=0.3)

    tick_pos, tick_labels = _get_tick_positions_and_labels(dates)
    ax.set_xticks(tick_pos)
    ax.set_xticklabels(tick_labels, rotation=45, ha="right", fontsize=8)
    fig.tight_layout()

    try:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"  [OK] Portfolio chart saved to: {output_path}")
    except IOError as e:
        print(f"  [ERROR] Could not save chart: {e}")
    plt.close(fig)


def plot_drawdown(daily_values, dates, ticker, output_path):
    """
    Creates drawdown chart showing portfolio declines from peaks.

    :param daily_values: Daily portfolio values (list of float)
    :param dates: List of date strings (list of str)
    :param ticker: Stock ticker symbol (str)
    :param output_path: File path to save chart (str)
    :return: None
    """
    fig, ax = plt.subplots(figsize=(14, 4))
    x = list(range(len(daily_values)))

    drawdowns = []
    peak = daily_values[0]
    for i in range(len(daily_values)):
        if daily_values[i] > peak:
            peak = daily_values[i]
        dd = ((daily_values[i] - peak) / peak) * 100 if peak > 0 else 0
        drawdowns.append(dd)

    ax.fill_between(x, drawdowns, 0, color="#F44336", alpha=0.3)
    ax.plot(x, drawdowns, color="#F44336", linewidth=0.8)

    min_dd = min(drawdowns)
    min_dd_idx = drawdowns.index(min_dd)
    ax.scatter([min_dd_idx], [min_dd], color="#B71C1C", s=80, zorder=5)
    ax.annotate(f"Max: {min_dd:.1f}%", xy=(min_dd_idx, min_dd),
                xytext=(min_dd_idx + 15, min_dd - 2), fontsize=9, color="#B71C1C", fontweight="bold")

    ax.set_title(f"{ticker} - Drawdown", fontsize=14, fontweight="bold")
    ax.set_ylabel("Drawdown (%)")
    ax.set_xlabel("Date")
    ax.grid(True, alpha=0.3)

    tick_pos, tick_labels = _get_tick_positions_and_labels(dates)
    ax.set_xticks(tick_pos)
    ax.set_xticklabels(tick_labels, rotation=45, ha="right", fontsize=8)
    fig.tight_layout()

    try:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"  [OK] Drawdown chart saved to: {output_path}")
    except IOError as e:
        print(f"  [ERROR] Could not save chart: {e}")
    plt.close(fig)


def plot_trade_distribution(trade_profits, ticker, strategy_name, output_path):
    """
    Creates a bar chart showing profit/loss of each trade.

    :param trade_profits: List of profit/loss amounts (list of float)
    :param ticker: Stock ticker symbol (str)
    :param strategy_name: Name of the strategy (str)
    :param output_path: File path to save chart (str)
    :return: None
    """
    if len(trade_profits) == 0:
        return

    fig, ax = plt.subplots(figsize=(12, 5))
    x = list(range(1, len(trade_profits) + 1))
    colors = ["#4CAF50" if p >= 0 else "#F44336" for p in trade_profits]

    ax.bar(x, trade_profits, color=colors, edgecolor="white", linewidth=0.5)
    ax.axhline(y=0, color="black", linewidth=0.8)
    ax.set_title(f"{ticker} - Trade P/L ({strategy_name})", fontsize=14, fontweight="bold")
    ax.set_xlabel("Trade Number")
    ax.set_ylabel("Profit/Loss ($)")
    ax.grid(True, alpha=0.3, axis="y")
    fig.tight_layout()

    try:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"  [OK] Trade chart saved to: {output_path}")
    except IOError as e:
        print(f"  [ERROR] Could not save chart: {e}")
    plt.close(fig)


def plot_rsi_chart(prices, rsi_values, dates, signals, ticker, strategy_data, output_path):
    """
    Creates dual-panel chart: price on top, RSI indicator below.

    :param prices: List of closing prices (list of float)
    :param rsi_values: List of RSI values (list of float/None)
    :param dates: List of date strings (list of str)
    :param signals: List of signal strings (list of str)
    :param ticker: Stock ticker symbol (str)
    :param strategy_data: Strategy data dictionary (dict)
    :param output_path: File path to save chart (str)
    :return: None
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), height_ratios=[2, 1], sharex=True)
    x = list(range(len(prices)))

    ax1.plot(x, prices, color="#2196F3", linewidth=1.2, label=f"{ticker} Price")
    buy_x = [i for i in range(len(signals)) if signals[i] == "BUY"]
    buy_y = [prices[i] for i in buy_x]
    sell_x = [i for i in range(len(signals)) if signals[i] == "SELL"]
    sell_y = [prices[i] for i in sell_x]
    ax1.scatter(buy_x, buy_y, marker="^", color="#4CAF50", s=80, zorder=5, label="BUY", edgecolors="darkgreen")
    ax1.scatter(sell_x, sell_y, marker="v", color="#F44336", s=80, zorder=5, label="SELL", edgecolors="darkred")
    ax1.set_title(f"{ticker} - RSI Strategy", fontsize=16, fontweight="bold")
    ax1.set_ylabel("Price ($)")
    ax1.legend(loc="upper left", fontsize=9)
    ax1.grid(True, alpha=0.3)

    valid_x = [i for i in range(len(rsi_values)) if rsi_values[i] is not None]
    valid_rsi = [rsi_values[i] for i in valid_x]
    oversold = strategy_data.get("oversold", 30)
    overbought = strategy_data.get("overbought", 70)

    ax2.plot(valid_x, valid_rsi, color="#9C27B0", linewidth=1)
    ax2.axhline(y=overbought, color="#F44336", linewidth=0.8, linestyle="--", alpha=0.7)
    ax2.axhline(y=oversold, color="#4CAF50", linewidth=0.8, linestyle="--", alpha=0.7)
    ax2.fill_between(valid_x, valid_rsi, overbought, where=[r > overbought for r in valid_rsi], color="#F44336", alpha=0.2)
    ax2.fill_between(valid_x, valid_rsi, oversold, where=[r < oversold for r in valid_rsi], color="#4CAF50", alpha=0.2)
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("RSI")
    ax2.set_xlabel("Date")
    ax2.grid(True, alpha=0.3)

    tick_pos, tick_labels = _get_tick_positions_and_labels(dates)
    ax2.set_xticks(tick_pos)
    ax2.set_xticklabels(tick_labels, rotation=45, ha="right", fontsize=8)
    fig.tight_layout()

    try:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"  [OK] RSI chart saved to: {output_path}")
    except IOError as e:
        print(f"  [ERROR] Could not save chart: {e}")
    plt.close(fig)


def generate_all_charts(ticker, prices, dates, signals, strategy_data,
                        portfolio, metrics, trade_summary, output_dir):
    """
    Generates all charts for a completed backtest.

    :param ticker: Stock ticker symbol (str)
    :param prices: List of closing prices (list of float)
    :param dates: List of date strings (list of str)
    :param signals: List of signal strings (list of str)
    :param strategy_data: Strategy indicator data (dict)
    :param portfolio: Completed portfolio dictionary (dict)
    :param metrics: Performance metrics dictionary (dict)
    :param trade_summary: Trade summary dictionary (dict)
    :param output_dir: Directory to save charts (str)
    :return: List of saved chart file paths (list of str)
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    chart_paths = []
    strategy_name = strategy_data.get("name", "Strategy")
    safe_name = strategy_name.replace(" ", "_").replace("/", "-").replace("(", "").replace(")", "").replace(",", "")

    print(f"\n  Generating charts for {ticker} - {strategy_name}...")

    if "rsi" in strategy_data:
        path = os.path.join(output_dir, f"{ticker}_{safe_name}_rsi_chart.png")
        plot_rsi_chart(prices, strategy_data["rsi"], dates, signals, ticker, strategy_data, path)
        chart_paths.append(path)
    else:
        path = os.path.join(output_dir, f"{ticker}_{safe_name}_price_signals.png")
        plot_price_and_signals(prices, dates, signals, strategy_data, ticker, path)
        chart_paths.append(path)

    path = os.path.join(output_dir, f"{ticker}_{safe_name}_portfolio.png")
    plot_portfolio_performance(portfolio["daily_values"], metrics.get("buy_hold_daily_values", []),
                               dates, metrics, ticker, path)
    chart_paths.append(path)

    path = os.path.join(output_dir, f"{ticker}_{safe_name}_drawdown.png")
    plot_drawdown(portfolio["daily_values"], dates, ticker, path)
    chart_paths.append(path)

    if trade_summary["total_trades"] > 0:
        path = os.path.join(output_dir, f"{ticker}_{safe_name}_trades.png")
        plot_trade_distribution(trade_summary["profits"], ticker, strategy_name, path)
        chart_paths.append(path)

    return chart_paths
