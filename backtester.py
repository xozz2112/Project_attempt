"""
backtester.py - Core backtesting engine.

Simulates executing trades based on strategy signals. Tracks portfolio
state, handles buying/selling shares, and records all trades.

Demonstrates: Dictionaries, lists, for loops, if/elif, functions
"""


def create_portfolio(initial_capital):
    """
    Creates a new portfolio state dictionary.

    :param initial_capital: Starting cash amount in dollars (float)
    :return: Portfolio state dictionary (dict)
    """
    return {
        "initial_capital": initial_capital,
        "cash": initial_capital,
        "shares": 0,
        "trades": [],
        "daily_values": [],
        "daily_returns": [],
        "position_open": False,
        "commission": 0.001
    }


def execute_buy(portfolio, price, date, index):
    """
    Executes a buy order: spends cash to purchase shares.

    :param portfolio: Portfolio state dictionary (dict)
    :param price: Current stock price (float)
    :param date: Current date string (str)
    :param index: Current time step index (int)
    :return: Updated portfolio dictionary (dict)
    """
    if portfolio["position_open"] or portfolio["cash"] <= 0:
        return portfolio

    effective_cash = portfolio["cash"] / (1 + portfolio["commission"])
    num_shares = int(effective_cash / price)
    if num_shares <= 0:
        return portfolio

    cost = num_shares * price
    commission = cost * portfolio["commission"]
    total_cost = cost + commission

    portfolio["cash"] -= total_cost
    portfolio["shares"] += num_shares
    portfolio["position_open"] = True

    trade = {
        "type": "BUY", "date": date, "index": index,
        "price": price, "shares": num_shares,
        "commission": round(commission, 2), "total": round(total_cost, 2)
    }
    portfolio["trades"].append(trade)
    return portfolio


def execute_sell(portfolio, price, date, index):
    """
    Executes a sell order: sells all held shares for cash.

    :param portfolio: Portfolio state dictionary (dict)
    :param price: Current stock price (float)
    :param date: Current date string (str)
    :param index: Current time step index (int)
    :return: Updated portfolio dictionary (dict)
    """
    if not portfolio["position_open"] or portfolio["shares"] <= 0:
        return portfolio

    revenue = portfolio["shares"] * price
    commission = revenue * portfolio["commission"]
    net_revenue = revenue - commission

    buy_trade = None
    for i in range(len(portfolio["trades"]) - 1, -1, -1):
        if portfolio["trades"][i]["type"] == "BUY":
            buy_trade = portfolio["trades"][i]
            break

    profit = net_revenue - buy_trade["total"] if buy_trade else 0

    trade = {
        "type": "SELL", "date": date, "index": index,
        "price": price, "shares": portfolio["shares"],
        "commission": round(commission, 2), "total": round(net_revenue, 2),
        "profit": round(profit, 2)
    }
    portfolio["trades"].append(trade)

    portfolio["cash"] += net_revenue
    portfolio["shares"] = 0
    portfolio["position_open"] = False
    return portfolio


def run_backtest(prices, dates, signals, initial_capital=10000.0):
    """
    Runs the full backtest simulation.

    :param prices: List of closing prices (list of float)
    :param dates: List of date strings (list of str)
    :param signals: List of "BUY"/"SELL"/"HOLD" signals (list of str)
    :param initial_capital: Starting cash amount (float)
    :return: Completed portfolio dictionary (dict)
    """
    portfolio = create_portfolio(initial_capital)

    print(f"\n  Running backtest with ${initial_capital:,.2f} initial capital...")
    print(f"  Simulating {len(prices)} trading days...\n")

    for i in range(len(prices)):
        price = prices[i]
        date = dates[i]
        signal = signals[i]

        if signal == "BUY":
            execute_buy(portfolio, price, date, i)
        elif signal == "SELL":
            execute_sell(portfolio, price, date, i)

        portfolio_value = portfolio["cash"] + (portfolio["shares"] * price)
        portfolio["daily_values"].append(round(portfolio_value, 2))

        if i == 0:
            portfolio["daily_returns"].append(0.0)
        else:
            prev_value = portfolio["daily_values"][i - 1]
            if prev_value > 0:
                daily_return = (portfolio_value - prev_value) / prev_value
                portfolio["daily_returns"].append(round(daily_return, 6))
            else:
                portfolio["daily_returns"].append(0.0)

    if portfolio["position_open"] and portfolio["shares"] > 0:
        execute_sell(portfolio, prices[-1], dates[-1], len(prices) - 1)
        portfolio["daily_values"][-1] = round(portfolio["cash"], 2)
        print("  [INFO] Closed open position at end of backtest period.")

    return portfolio


def get_trade_summary(portfolio):
    """
    Generates a summary of all trades executed during the backtest.

    :param portfolio: Completed portfolio dictionary (dict)
    :return: Trade summary dictionary (dict)
    """
    sell_trades = []
    for trade in portfolio["trades"]:
        if trade["type"] == "SELL":
            sell_trades.append(trade)

    total_trades = len(sell_trades)
    winning_trades = 0
    losing_trades = 0
    total_profit = 0
    best_trade = None
    worst_trade = None
    profits = []

    for trade in sell_trades:
        profit = trade.get("profit", 0)
        profits.append(profit)
        total_profit += profit

        if profit > 0:
            winning_trades += 1
        else:
            losing_trades += 1

        if best_trade is None or profit > best_trade:
            best_trade = profit
        if worst_trade is None or profit < worst_trade:
            worst_trade = profit

    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    avg_profit = (total_profit / total_trades) if total_trades > 0 else 0

    return {
        "total_trades": total_trades,
        "winning_trades": winning_trades,
        "losing_trades": losing_trades,
        "win_rate": round(win_rate, 1),
        "total_profit": round(total_profit, 2),
        "average_profit": round(avg_profit, 2),
        "best_trade": round(best_trade, 2) if best_trade is not None else 0,
        "worst_trade": round(worst_trade, 2) if worst_trade is not None else 0,
        "profits": profits
    }
