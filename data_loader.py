"""
data_loader.py - Loads and validates stock price data from CSV files.

Handles all file I/O for reading stock data. Reads CSV files with
OHLCV data, validates contents, and returns clean Python data structures.

Demonstrates: File I/O, try/except, dictionaries, lists, string methods, loops
"""

import os


def load_csv(filepath):
    """
    Reads a CSV file and returns its contents as a list of dictionaries.

    :param filepath: Path to the CSV file (str)
    :return: List of dictionaries, one per row of data
    """
    data = []

    try:
        fd = open(filepath, "r")
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {filepath}")

    header_line = fd.readline().strip()
    if not header_line:
        fd.close()
        raise ValueError(f"File is empty: {filepath}")

    headers = header_line.split(",")

    line_number = 1
    for line in fd:
        line_number += 1
        line = line.strip()
        if not line:
            continue

        values = line.split(",")
        if len(values) != len(headers):
            continue

        row = {}
        for i in range(len(headers)):
            row[headers[i]] = values[i]
        data.append(row)

    fd.close()
    return data


def validate_stock_data(raw_data):
    """
    Validates and converts raw CSV data into properly typed stock data.

    :param raw_data: List of dictionaries from load_csv() (list)
    :return: Dictionary with keys 'dates', 'open', 'high', 'low', 'close', 'volume'
    """
    required_columns = ["Date", "Open", "High", "Low", "Close", "Volume"]

    if len(raw_data) == 0:
        raise ValueError("No data rows found in file.")

    first_row_keys = list(raw_data[0].keys())
    for col in required_columns:
        if col not in first_row_keys:
            raise ValueError(f"Missing required column: '{col}'")

    validated = {
        "dates": [],
        "open": [],
        "high": [],
        "low": [],
        "close": [],
        "volume": []
    }

    skipped = 0
    for i in range(len(raw_data)):
        row = raw_data[i]
        try:
            date = row["Date"]
            open_price = float(row["Open"])
            high_price = float(row["High"])
            low_price = float(row["Low"])
            close_price = float(row["Close"])
            volume = int(row["Volume"])

            if open_price <= 0 or close_price <= 0:
                skipped += 1
                continue
            if low_price > high_price:
                skipped += 1
                continue

            validated["dates"].append(date)
            validated["open"].append(open_price)
            validated["high"].append(high_price)
            validated["low"].append(low_price)
            validated["close"].append(close_price)
            validated["volume"].append(volume)

        except (ValueError, KeyError):
            skipped += 1
            continue

    if skipped > 0:
        print(f"  [INFO] Skipped {skipped} invalid rows during validation.")

    if len(validated["dates"]) == 0:
        raise ValueError("No valid data rows after validation.")

    return validated


def load_stock(ticker, data_dir):
    """
    High-level function to load stock data by ticker symbol.

    :param ticker: Stock ticker symbol (str), e.g. "AAPL"
    :param data_dir: Directory containing CSV files (str)
    :return: Validated data dictionary with dates, OHLCV lists
    """
    filename = f"{ticker.upper()}.csv"
    filepath = os.path.join(data_dir, filename)

    print(f"\n  Loading {ticker.upper()} from {filepath}...")

    raw_data = load_csv(filepath)
    validated = validate_stock_data(raw_data)

    num_days = len(validated["dates"])
    start_date = validated["dates"][0]
    end_date = validated["dates"][-1]
    start_price = validated["close"][0]
    end_price = validated["close"][-1]
    price_change = ((end_price - start_price) / start_price) * 100

    print(f"  [OK] Loaded {num_days} trading days ({start_date} to {end_date})")
    print(f"  [OK] Price range: ${start_price:.2f} -> ${end_price:.2f} ({price_change:+.1f}%)")

    return validated


def get_available_tickers(data_dir):
    """
    Scans the data directory and returns a list of available stock tickers.

    :param data_dir: Directory to scan for CSV files (str)
    :return: Sorted list of available ticker symbols (list of str)
    """
    tickers = []

    try:
        files = os.listdir(data_dir)
    except FileNotFoundError:
        return tickers

    for filename in files:
        if filename.endswith(".csv") or filename.endswith(".CSV"):
            ticker = filename[:-4].upper()
            tickers.append(ticker)

    tickers.sort()
    return tickers
