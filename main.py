"""
main.py - Stock Backtesting Platform (Entry Point)

A quantitative trading strategy backtester that allows users to:
  1. Load historical stock price data from CSV files
  2. Apply classic trading strategies (MA Crossover, RSI, Bollinger Bands)
  3. Simulate trades and analyze performance
  4. Visualize results with professional charts
  5. Export detailed reports to text files

This project demonstrates Python fundamentals: functions, data structures,
file I/O, error handling, loops, conditionals, and external libraries.

Authors: [Your Group Names Here]
Course: Programming for Economists II
Professor: Bogdan Rațiu
Date: [Submission Date]
"""

import os
import sys

# Import our custom modules
from data_generator import generate_sample_datasets
from data_loader import load_stock, get_available_tickers
from strategies import get_available_strategies, run_strategy
from backtester import run_backtest, get_trade_summary
from metrics import calculate_all_metrics
from visualizer import generate_all_charts
from report import save_report, print_results_to_console


# =============================================================================
#  CONFIGURATION
# =============================================================================

# This makes sure paths always point to the project folder,
# no matter where you run the script from (fixes PyCharm issues)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "sample_data")
REPORTS_DIR = os.path.join(SCRIPT_DIR, "reports")
CHARTS_DIR = os.path.join(SCRIPT_DIR, "reports")
DEFAULT_CAPITAL = 10000.0


# =============================================================================
#  DISPLAY FUNCTIONS
# =============================================================================

def display_banner():
    """
    Displays the application title banner.

    :return: None
    """
    print("\n")
    print("=" * 66)
    print("        QUANT - Stock Backtesting Platform v1.0")
    print("        Quantitative Trading Strategy Analyzer")
    print("=" * 66)
    print()


def display_main_menu():
    """
    Displays the main menu options and returns the user's choice.

    :return: User's menu selection (str)
    """
    print("\n" + "=" * 50)
    print("  MAIN MENU")
    print("=" * 50)
    print("  1. Run a Backtest")
    print("  2. Compare Strategies (same stock)")
    print("  3. Compare Stocks (same strategy)")
    print("  4. View Available Stocks")
    print("  5. Generate Sample Data")
    print("  6. About / How It Works")
    print("  7. Exit")
    print("=" * 50)

    choice = input("\n  Enter your choice (1-7): ").strip()
    return choice


def display_stock_selector():
    """
    Shows available stocks and lets the user pick one.

    :return: Selected ticker symbol (str), or None if cancelled
    """
    tickers = get_available_tickers(DATA_DIR)

    if len(tickers) == 0:
        print("\n  [!] No stock data found. Please generate sample data first (option 5).")
        return None

    print("\n  Available stocks:")
    for i in range(len(tickers)):
        print(f"    {i + 1}. {tickers[i]}")
    print(f"    0. Cancel")

    while True:
        try:
            choice = input(f"\n  Select a stock (1-{len(tickers)}): ").strip()
            if choice == "0":
                return None
            idx = int(choice) - 1
            if 0 <= idx < len(tickers):
                return tickers[idx]
            else:
                print(f"  [!] Please enter a number between 1 and {len(tickers)}.")
        except ValueError:
            print("  [!] Please enter a valid number.")


def display_strategy_selector():
    """
    Shows available strategies and lets the user pick one.

    :return: Selected strategy ID (str), or None if cancelled
    """
    strategies = get_available_strategies()

    print("\n  Available strategies:")
    for key in strategies:
        name, description = strategies[key]
        print(f"    {key}. {name}")
        print(f"       {description}")
    print(f"    0. Cancel")

    while True:
        choice = input(f"\n  Select a strategy (1-{len(strategies)}): ").strip()
        if choice == "0":
            return None
        if choice in strategies:
            return choice
        print(f"  [!] Please enter a number between 1 and {len(strategies)}.")


def get_initial_capital():
    """
    Prompts the user for their starting capital amount.

    Uses try/except to handle invalid inputs gracefully.

    :return: Initial capital amount (float)
    """
    while True:
        try:
            user_input = input(f"\n  Initial capital (default ${DEFAULT_CAPITAL:,.0f}): $").strip()
            if user_input == "":
                return DEFAULT_CAPITAL
            capital = float(user_input)
            if capital <= 0:
                print("  [!] Capital must be positive.")
                continue
            return capital
        except ValueError:
            print("  [!] Please enter a valid number.")


# =============================================================================
#  CORE WORKFLOW FUNCTIONS
# =============================================================================

def run_single_backtest():
    """
    Complete workflow for running a single backtest.

    Guides the user through selecting a stock, strategy, and capital,
    then runs the backtest, displays results, generates charts and report.

    :return: None
    """
    # Step 1: Select stock
    ticker = display_stock_selector()
    if ticker is None:
        return

    # Step 2: Load data
    try:
        stock_data = load_stock(ticker, DATA_DIR)
    except (FileNotFoundError, ValueError) as e:
        print(f"\n  [ERROR] Could not load data: {e}")
        return

    # Step 3: Select strategy
    strategy_id = display_strategy_selector()
    if strategy_id is None:
        return

    # Step 4: Get initial capital
    capital = get_initial_capital()

    # Step 5: Run strategy to generate signals
    prices = stock_data["close"]
    dates = stock_data["dates"]

    try:
        signals, strategy_data = run_strategy(strategy_id, prices)
    except ValueError as e:
        print(f"\n  [ERROR] Strategy error: {e}")
        return

    strategy_name = strategy_data["name"]

    # Step 6: Run backtest
    portfolio = run_backtest(prices, dates, signals, capital)

    # Step 7: Calculate metrics
    metrics = calculate_all_metrics(portfolio, prices, dates)
    trade_summary = get_trade_summary(portfolio)

    # Step 8: Display results
    print_results_to_console(ticker, strategy_name, metrics, trade_summary)

    # Step 9: Generate charts
    print("\n  Generating charts...")
    chart_paths = generate_all_charts(
        ticker, prices, dates, signals, strategy_data,
        portfolio, metrics, trade_summary, CHARTS_DIR
    )

    # Step 10: Save report
    report_path = save_report(
        ticker, strategy_name, metrics, trade_summary,
        portfolio["trades"], REPORTS_DIR
    )

    # Summary
    print(f"\n  {'=' * 50}")
    print(f"  BACKTEST COMPLETE!")
    print(f"  {'=' * 50}")
    print(f"  Stock:      {ticker}")
    print(f"  Strategy:   {strategy_name}")
    print(f"  Result:     {metrics['total_return_pct']:+.2f}% "
          f"(vs Buy&Hold {metrics['buy_hold_return_pct']:+.2f}%)")
    print(f"  Charts:     {len(chart_paths)} charts generated")
    if report_path:
        print(f"  Report:     {report_path}")
    print(f"  {'=' * 50}")


def compare_strategies():
    """
    Runs all three strategies on the same stock for comparison.

    This lets the user see which strategy performs best on a
    particular stock's historical data.

    :return: None
    """
    # Select stock
    ticker = display_stock_selector()
    if ticker is None:
        return

    # Load data
    try:
        stock_data = load_stock(ticker, DATA_DIR)
    except (FileNotFoundError, ValueError) as e:
        print(f"\n  [ERROR] Could not load data: {e}")
        return

    capital = get_initial_capital()

    prices = stock_data["close"]
    dates = stock_data["dates"]

    strategies = get_available_strategies()

    print(f"\n{'=' * 62}")
    print(f"  STRATEGY COMPARISON: {ticker}")
    print(f"{'=' * 62}")

    results = []

    for strategy_id in strategies:
        name, _ = strategies[strategy_id]

        try:
            signals, strategy_data = run_strategy(strategy_id, prices)
            portfolio = run_backtest(prices, dates, signals, capital)
            metrics = calculate_all_metrics(portfolio, prices, dates)
            trade_summary = get_trade_summary(portfolio)

            results.append({
                "name": strategy_data["name"],
                "return": metrics["total_return_pct"],
                "sharpe": metrics["sharpe_ratio"],
                "max_dd": metrics["max_drawdown_pct"],
                "trades": trade_summary["total_trades"],
                "win_rate": trade_summary["win_rate"]
            })

            # Generate charts for each strategy
            generate_all_charts(
                ticker, prices, dates, signals, strategy_data,
                portfolio, metrics, trade_summary, CHARTS_DIR
            )

            save_report(
                ticker, strategy_data["name"], metrics, trade_summary,
                portfolio["trades"], REPORTS_DIR
            )

        except ValueError as e:
            print(f"  [ERROR] {name}: {e}")
            continue

    # Print comparison table
    if len(results) > 0:
        print(f"\n{'=' * 78}")
        print(f"  COMPARISON RESULTS: {ticker} (Initial: ${capital:,.0f})")
        print(f"{'=' * 78}")
        print(f"  {'Strategy':<30} {'Return':>10} {'Sharpe':>8} {'Max DD':>10} {'Trades':>8} {'Win %':>8}")
        print(f"  {'-' * 74}")

        for r in results:
            print(f"  {r['name']:<30} {r['return']:>+9.2f}% {r['sharpe']:>8.2f} "
                  f"{r['max_dd']:>9.2f}% {r['trades']:>8} {r['win_rate']:>7.1f}%")

        # Find the best strategy by return
        best = results[0]
        for r in results:
            if r["return"] > best["return"]:
                best = r

        print(f"\n  >> BEST PERFORMER: {best['name']} ({best['return']:+.2f}%)")
        print(f"{'=' * 78}")


def compare_stocks():
    """
    Runs the same strategy across all available stocks for comparison.

    This helps identify which stocks respond best to a particular
    trading strategy.

    :return: None
    """
    # Select strategy
    strategy_id = display_strategy_selector()
    if strategy_id is None:
        return

    capital = get_initial_capital()

    tickers = get_available_tickers(DATA_DIR)
    if len(tickers) == 0:
        print("\n  [!] No stock data found. Please generate sample data first.")
        return

    strategies = get_available_strategies()
    strategy_name = strategies[strategy_id][0]

    print(f"\n{'=' * 62}")
    print(f"  STOCK COMPARISON: {strategy_name} Strategy")
    print(f"{'=' * 62}")

    results = []

    for ticker in tickers:
        try:
            stock_data = load_stock(ticker, DATA_DIR)
            prices = stock_data["close"]
            dates = stock_data["dates"]

            signals, strategy_data = run_strategy(strategy_id, prices)
            portfolio = run_backtest(prices, dates, signals, capital)
            metrics = calculate_all_metrics(portfolio, prices, dates)
            trade_summary = get_trade_summary(portfolio)

            results.append({
                "ticker": ticker,
                "return": metrics["total_return_pct"],
                "buy_hold": metrics["buy_hold_return_pct"],
                "alpha": metrics["alpha"],
                "sharpe": metrics["sharpe_ratio"],
                "max_dd": metrics["max_drawdown_pct"]
            })

            generate_all_charts(
                ticker, prices, dates, signals, strategy_data,
                portfolio, metrics, trade_summary, CHARTS_DIR
            )

        except (FileNotFoundError, ValueError) as e:
            print(f"  [ERROR] {ticker}: {e}")
            continue

    # Print comparison table
    if len(results) > 0:
        print(f"\n{'=' * 82}")
        print(f"  STOCK COMPARISON: {strategy_name} (Initial: ${capital:,.0f})")
        print(f"{'=' * 82}")
        print(f"  {'Ticker':<8} {'Strategy':>10} {'Buy&Hold':>10} {'Alpha':>10} {'Sharpe':>8} {'Max DD':>10}")
        print(f"  {'-' * 78}")

        for r in results:
            print(f"  {r['ticker']:<8} {r['return']:>+9.2f}% {r['buy_hold']:>+9.2f}% "
                  f"{r['alpha']:>+9.2f}% {r['sharpe']:>8.2f} {r['max_dd']:>9.2f}%")

        # Sort by alpha (strategy outperformance)
        best = results[0]
        for r in results:
            if r["alpha"] > best["alpha"]:
                best = r

        print(f"\n  >> HIGHEST ALPHA: {best['ticker']} ({best['alpha']:+.2f}% over buy & hold)")
        print(f"{'=' * 82}")


def view_available_stocks():
    """
    Displays information about all available stock datasets.

    Loads each stock and prints a summary of the data.

    :return: None
    """
    tickers = get_available_tickers(DATA_DIR)

    if len(tickers) == 0:
        print("\n  [!] No stock data found. Please generate sample data first (option 5).")
        return

    print(f"\n{'=' * 62}")
    print(f"  AVAILABLE STOCK DATA")
    print(f"{'=' * 62}")

    for ticker in tickers:
        try:
            stock_data = load_stock(ticker, DATA_DIR)
            prices = stock_data["close"]
            min_price = min(prices)
            max_price = max(prices)
            avg_price = sum(prices) / len(prices)

            print(f"  {ticker}: ${min_price:.2f} - ${max_price:.2f} "
                  f"(avg ${avg_price:.2f})")
        except (FileNotFoundError, ValueError) as e:
            print(f"  {ticker}: [ERROR] {e}")

    print(f"\n{'=' * 62}")


def display_about():
    """
    Shows information about how the backtester works.

    :return: None
    """
    print(f"""
{'=' * 62}
  ABOUT THIS PLATFORM
{'=' * 62}

  This is a quantitative stock trading backtester. It tests
  how well trading strategies would have performed on
  historical stock data.

  HOW IT WORKS:
    1. Load historical stock prices from CSV files
    2. Apply a trading strategy that generates BUY/SELL signals
    3. Simulate executing those trades with a virtual portfolio
    4. Calculate performance metrics (return, risk, etc.)
    5. Compare against a simple buy-and-hold benchmark

  AVAILABLE STRATEGIES:

    MA Crossover:
      Uses two moving averages (fast & slow). When the fast MA
      crosses above the slow MA, it signals a trend change and
      triggers a BUY. When it crosses below, it triggers a SELL.

    RSI (Relative Strength Index):
      Measures momentum on a 0-100 scale. When RSI drops below
      30, the stock is "oversold" (BUY). When RSI rises above
      70, it's "overbought" (SELL).

    Bollinger Bands:
      Creates bands around the price based on volatility. When
      price touches the lower band, BUY (oversold). When it
      touches the upper band, SELL (overbought).

  KEY METRICS:
    - Total Return: Overall profit/loss percentage
    - Sharpe Ratio: Return per unit of risk (higher = better)
    - Max Drawdown: Worst peak-to-trough decline
    - Alpha: Excess return vs buy-and-hold benchmark

{'=' * 62}
""")


def ensure_directories():
    """
    Creates necessary directories if they don't exist.

    :return: None
    """
    for directory in [DATA_DIR, REPORTS_DIR]:
        if not os.path.exists(directory):
            try:
                os.makedirs(directory)
            except OSError as e:
                print(f"  [WARNING] Could not create directory {directory}: {e}")


def check_data_exists():
    """
    Checks if sample data exists and offers to generate it.

    :return: None
    """
    tickers = get_available_tickers(DATA_DIR)
    if len(tickers) == 0:
        print("\n  [INFO] No stock data found. Generating sample datasets...")
        generate_sample_datasets(DATA_DIR)


# =============================================================================
#  MAIN PROGRAM LOOP
# =============================================================================

def main():
    """
    Main program entry point.

    Runs the interactive menu loop. The user can run backtests,
    compare strategies, and generate reports until they choose to exit.

    :return: None
    """
    ensure_directories()
    display_banner()
    check_data_exists()

    while True:
        choice = display_main_menu()

        if choice == "1":
            run_single_backtest()

        elif choice == "2":
            compare_strategies()

        elif choice == "3":
            compare_stocks()

        elif choice == "4":
            view_available_stocks()

        elif choice == "5":
            generate_sample_datasets(DATA_DIR)

        elif choice == "6":
            display_about()

        elif choice == "7":
            print("\n  Thank you for using the Stock Backtesting Platform!")
            print("  Happy trading! (with fake money, of course)\n")
            break

        else:
            print("\n  [!] Invalid choice. Please enter a number between 1 and 7.")

        # Pause before showing menu again
        input("\n  Press Enter to continue...")


if __name__ == "__main__":
    main()
