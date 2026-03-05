"""
report.py - Report generation and export.

Creates formatted text reports of backtest results including
performance metrics, trade logs, and strategy summaries.

Demonstrates: File I/O (writing), string formatting, f-strings, loops, dicts
"""

import os


def format_metrics_report(ticker, strategy_name, metrics, trade_summary):
    """
    Creates a formatted string report of backtest results.

    :param ticker: Stock ticker symbol (str)
    :param strategy_name: Name of the strategy (str)
    :param metrics: Performance metrics dictionary (dict)
    :param trade_summary: Trade summary dictionary (dict)
    :return: Formatted report string (str)
    """
    divider = "=" * 62
    thin = "-" * 62

    r = f"\n{divider}\n"
    r += f"  BACKTEST REPORT: {ticker} - {strategy_name}\n"
    r += f"{divider}\n\n"
    r += f"  Period:           {metrics['start_date']} to {metrics['end_date']}\n"
    r += f"  Trading Days:     {metrics['num_trading_days']}\n"
    r += f"\n{thin}\n  PERFORMANCE SUMMARY\n{thin}\n\n"
    r += f"  Initial Capital:  ${metrics['initial_capital']:>12,.2f}\n"
    r += f"  Final Value:      ${metrics['final_value']:>12,.2f}\n"
    r += f"  Net Profit/Loss:  ${metrics['final_value'] - metrics['initial_capital']:>12,.2f}\n\n"
    r += f"  Total Return:     {metrics['total_return_pct']:>+10.2f}%\n"
    r += f"  Annualized Return:{metrics['annualized_return_pct']:>+10.2f}%\n"
    r += f"  Volatility:       {metrics['volatility_pct']:>10.2f}%\n"
    r += f"  Sharpe Ratio:     {metrics['sharpe_ratio']:>10.2f}\n"
    r += f"  Max Drawdown:     {metrics['max_drawdown_pct']:>10.2f}%\n"
    r += f"\n{thin}\n  BENCHMARK (Buy & Hold)\n{thin}\n\n"
    r += f"  Buy & Hold Return:{metrics['buy_hold_return_pct']:>+10.2f}%\n"
    r += f"  Buy & Hold Value: ${metrics['buy_hold_final_value']:>12,.2f}\n"
    r += f"  Alpha (excess):   {metrics['alpha']:>+10.2f}%\n"

    beat = "YES" if metrics['alpha'] > 0 else "NO"
    r += f"  Beat the Market?  {beat}\n"

    r += f"\n{thin}\n  TRADE STATISTICS\n{thin}\n\n"
    r += f"  Total Trades:     {trade_summary['total_trades']:>10}\n"
    r += f"  Winning Trades:   {trade_summary['winning_trades']:>10}\n"
    r += f"  Losing Trades:    {trade_summary['losing_trades']:>10}\n"
    r += f"  Win Rate:         {trade_summary['win_rate']:>10.1f}%\n"
    r += f"  Avg Profit/Trade: ${trade_summary['average_profit']:>11,.2f}\n"
    r += f"  Best Trade:       ${trade_summary['best_trade']:>11,.2f}\n"
    r += f"  Worst Trade:      ${trade_summary['worst_trade']:>11,.2f}\n"
    r += f"\n{divider}\n"
    return r


def format_trade_log(trades, ticker):
    """
    Creates a formatted trade-by-trade log.

    :param trades: List of trade dictionaries (list of dict)
    :param ticker: Stock ticker symbol (str)
    :return: Formatted trade log string (str)
    """
    if len(trades) == 0:
        return "\n  No trades were executed.\n"

    log = f"\n{'=' * 80}\n  TRADE LOG: {ticker}\n{'=' * 80}\n\n"
    log += f"  {'#':<4} {'Type':<6} {'Date':<12} {'Price':>10} {'Shares':>8} {'Total':>12} {'P/L':>12}\n"
    log += f"  {'-' * 66}\n"

    for i in range(len(trades)):
        t = trades[i]
        profit_str = f"${t['profit']:>+10,.2f}" if "profit" in t else ""
        log += f"  {i+1:<4} {t['type']:<6} {t['date']:<12} ${t['price']:>9,.2f} {t['shares']:>8} ${t['total']:>10,.2f} {profit_str:>12}\n"

    log += f"\n{'=' * 80}\n"
    return log


def save_report(ticker, strategy_name, metrics, trade_summary, trades, output_dir):
    """
    Saves a complete backtest report to a text file.

    :param ticker: Stock ticker symbol (str)
    :param strategy_name: Name of the strategy (str)
    :param metrics: Performance metrics dictionary (dict)
    :param trade_summary: Trade summary dictionary (dict)
    :param trades: List of trade dictionaries (list of dict)
    :param output_dir: Directory to save report (str)
    :return: Path to saved report (str), or None on error
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    safe_name = strategy_name.replace(" ", "_").replace("/", "-").replace("(", "").replace(")", "").replace(",", "")
    filepath = os.path.join(output_dir, f"{ticker}_{safe_name}_report.txt")

    full_report = format_metrics_report(ticker, strategy_name, metrics, trade_summary)
    full_report += format_trade_log(trades, ticker)

    try:
        fd = open(filepath, "w")
        fd.write(full_report)
        fd.close()
        print(f"  [OK] Report saved to: {filepath}")
        return filepath
    except IOError as e:
        print(f"  [ERROR] Could not save report: {e}")
        return None


def print_results_to_console(ticker, strategy_name, metrics, trade_summary):
    """
    Prints results summary to the console.

    :param ticker: Stock ticker symbol (str)
    :param strategy_name: Name of the strategy (str)
    :param metrics: Performance metrics dictionary (dict)
    :param trade_summary: Trade summary dictionary (dict)
    :return: None
    """
    print(format_metrics_report(ticker, strategy_name, metrics, trade_summary))
