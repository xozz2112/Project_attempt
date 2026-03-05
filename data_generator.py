"""
data_generator.py - Generates realistic sample stock price data.

Uses a geometric random walk model to create CSV files with simulated
stock prices. Each CSV contains: Date, Open, High, Low, Close, Volume.
"""

import random
import math
import os


def generate_stock_data(ticker, start_price, volatility, drift, num_days):
    """
    Generates daily stock price data using a geometric random walk.

    :param ticker: Stock ticker symbol (str)
    :param start_price: Starting price (float)
    :param volatility: Daily volatility as decimal (float)
    :param drift: Daily drift/trend as decimal (float)
    :param num_days: Number of trading days to generate (int)
    :return: List of dictionaries with OHLCV data
    """
    data = []
    price = start_price
    base_volume = random.randint(20000000, 80000000)

    year = 2022
    month = 1
    day = 3
    day_of_week = 0

    days_in_month = {
        1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30,
        7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31
    }

    days_generated = 0
    while days_generated < num_days:
        if day_of_week >= 5:
            day += 1
            day_of_week = (day_of_week + 1) % 7
            if day > days_in_month[month]:
                day = 1
                month += 1
                if month > 12:
                    month = 1
                    year += 1
            continue

        daily_return = drift + volatility * random.gauss(0, 1)
        new_price = price * math.exp(daily_return)

        intraday_vol = volatility * 0.6
        open_price = price * (1 + random.gauss(0, intraday_vol * 0.3))
        high_price = max(open_price, new_price) * (1 + abs(random.gauss(0, intraday_vol)))
        low_price = min(open_price, new_price) * (1 - abs(random.gauss(0, intraday_vol)))
        close_price = new_price

        vol_multiplier = 1 + abs(daily_return) * 20
        volume = int(base_volume * vol_multiplier * random.uniform(0.7, 1.3))

        date_str = f"{year}-{month:02d}-{day:02d}"

        row = {
            "Date": date_str,
            "Open": round(open_price, 2),
            "High": round(high_price, 2),
            "Low": round(low_price, 2),
            "Close": round(close_price, 2),
            "Volume": volume
        }
        data.append(row)

        price = close_price
        days_generated += 1

        day += 1
        day_of_week = (day_of_week + 1) % 7
        if day > days_in_month[month]:
            day = 1
            month += 1
            if month > 12:
                month = 1
                year += 1

    return data


def save_to_csv(data, filepath):
    """
    Saves generated stock data to a CSV file.

    :param data: List of dictionaries with OHLCV data (list)
    :param filepath: Path where the CSV file will be saved (str)
    :return: None
    """
    headers = ["Date", "Open", "High", "Low", "Close", "Volume"]

    try:
        with open(filepath, "w") as f:
            f.write(",".join(headers) + "\n")
            for row in data:
                values = [str(row[h]) for h in headers]
                f.write(",".join(values) + "\n")
        print(f"  [OK] Saved {len(data)} days of data to {filepath}")
    except IOError as e:
        print(f"  [ERROR] Could not save file {filepath}: {e}")


def generate_sample_datasets(output_dir):
    """
    Generates sample stock datasets with different market characteristics.

    :param output_dir: Directory path to save CSV files (str)
    :return: List of ticker symbols generated (list of str)
    """
    stock_profiles = [
        ("AAPL", 175.0, 0.018, 0.0004, "Blue-chip tech - steady growth"),
        ("TSLA", 280.0, 0.035, 0.0006, "High-growth tech - volatile"),
        ("KO", 60.0, 0.010, 0.0002, "Consumer defensive - stable"),
        ("GME", 25.0, 0.055, -0.0001, "Meme stock - extreme volatility"),
        ("JPM", 140.0, 0.016, 0.0003, "Financial sector - moderate"),
    ]

    num_days = 504

    print("\n" + "=" * 60)
    print("  GENERATING SAMPLE STOCK DATA")
    print("=" * 60)

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    tickers_generated = []

    for ticker, start_price, vol, drift, description in stock_profiles:
        print(f"\n  Generating {ticker} ({description})...")
        seed_value = 0
        for char in ticker:
            seed_value += ord(char)
        random.seed(seed_value * 42)

        data = generate_stock_data(ticker, start_price, vol, drift, num_days)
        filepath = os.path.join(output_dir, f"{ticker}.csv")
        save_to_csv(data, filepath)
        tickers_generated.append(ticker)

    print("\n" + "=" * 60)
    print(f"  Generated {len(tickers_generated)} stock datasets successfully!")
    print("=" * 60 + "\n")

    return tickers_generated
