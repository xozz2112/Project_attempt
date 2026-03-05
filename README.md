# QuantBacktest — Stock Backtesting Platform

A Python-based quantitative trading strategy backtesting engine built for the Programming for Economists II final project at IE University.

## What It Does

QuantBacktest lets you test **4 professional trading strategies** against historical stock price data and see how they would have performed with real money — without risking a cent.

### Trading Strategies
1. **Moving Average Crossover** — Trend-following using Golden Cross / Death Cross signals
2. **RSI (Relative Strength Index)** — Mean-reversion detecting overbought/oversold conditions
3. **Bollinger Bands** — Statistical mean-reversion using price standard deviation bands
4. **MACD** — Momentum strategy using EMA convergence/divergence

### Features
- Load and explore stock data from CSV files
- Run backtests with customizable parameters
- Performance analytics: Sharpe Ratio, Max Drawdown, Win Rate, Profit Factor
- Compare all 4 strategies head-to-head
- Professional matplotlib charts with buy/sell signals
- Detailed text reports exported to file
- Benchmark against Buy & Hold

## How to Run

```bash
# 1. Generate sample stock data (only needed once)
python generate_sample_data.py

# 2. Run the main program
python main.py
```

## Project Structure

```
stock_backtester/
├── main.py                  # Entry point — interactive menu system
├── generate_sample_data.py  # Creates realistic stock price CSV files
├── data_loader.py           # CSV file reading and data validation
├── strategies.py            # 4 trading strategy implementations
├── backtester.py            # Core backtesting simulation engine
├── metrics.py               # Performance analytics
├── visualizer.py            # matplotlib chart generation
├── report_generator.py      # Text report file creation
├── data/                    # Stock price CSV files
└── reports/                 # Generated charts and reports
```

## Python Concepts Used

| Concept | Where Used |
|---|---|
| File I/O | data_loader, report_generator, generate_sample_data |
| Dictionaries | Portfolio state, trade records, metrics |
| Lists | Price arrays, signal lists, trade history |
| Tuples | Bollinger band returns, streak calculations |
| Functions w/ Docstrings | Every function in every module |
| Try/Except | File loading, user input, data parsing |
| For/While Loops | Moving averages, RSI, backtesting |
| If/Elif/Else | Signal generation, menu navigation |
| String Methods | CSV parsing, date formatting |
| Modular Imports | 8-file architecture |

## Team
- [Member A] — Data module & sample data generation
- [Member B] — Strategy engine & backtesting
- [Member C] — Analytics, visualization & reports

## Course
Programming for Economists II — IE University | Professor: Bogdan Rațiu
