"""Track stock holdings and append portfolio summaries to a CSV file."""

import csv
import io
import json
import math
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen


SUMMARY_FILE = Path("portfolio_summary.csv")
CONSTITUENTS_URL = (
    "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/"
    "master/data/constituents.csv"
)
CSV_FIELDS = (
    "timestamp",
    "symbol",
    "shares",
    "average_buy_price",
    "current_price",
    "invested_value",
    "market_value",
    "gain_loss",
    "gain_loss_pct",
)


def parse_constituent_symbols(csv_content: str) -> set[str]:
    """Return uppercase ticker symbols from an S&P constituents CSV."""
    reader = csv.DictReader(io.StringIO(csv_content))
    if reader.fieldnames is None or "Symbol" not in reader.fieldnames:
        raise ValueError("The constituents CSV does not contain a Symbol column.")
    return {
        row["Symbol"].strip().upper()
        for row in reader
        if row.get("Symbol") and row["Symbol"].strip()
    }


def load_constituent_symbols() -> set[str]:
    """Download and parse the current S&P constituents list."""
    with urlopen(CONSTITUENTS_URL, timeout=10) as response:
        csv_content = response.read().decode("utf-8-sig")
    symbols = parse_constituent_symbols(csv_content)
    if not symbols:
        raise ValueError("The constituents CSV contains no ticker symbols.")
    return symbols


def load_current_price(symbol: str) -> float:
    """Fetch the latest available regular-market price from Yahoo Finance."""
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        f"{quote(symbol, safe='')}?range=1d&interval=1m"
    )
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))

    chart = payload.get("chart", {})
    if chart.get("error"):
        raise ValueError(f"Yahoo Finance returned an error for {symbol}.")
    results = chart.get("result") or []
    if not results:
        raise ValueError(f"No price data was returned for {symbol}.")
    price = results[0].get("meta", {}).get("regularMarketPrice")
    if not isinstance(price, (int, float)) or not math.isfinite(price) or price < 0:
        raise ValueError(f"No valid current price was returned for {symbol}.")
    return float(price)


@dataclass
class Position:
    shares: float = 0.0
    cost_basis: float = 0.0

    def add_purchase(self, buy_price: float, shares: float) -> None:
        self.shares += shares
        self.cost_basis += buy_price * shares

    @property
    def average_buy_price(self) -> float:
        return self.cost_basis / self.shares


def build_summary_rows(
    positions: dict[str, Position],
    current_prices: dict[str, float],
    timestamp: str,
) -> list[dict[str, str]]:
    """Build per-holding rows followed by a portfolio-total row."""
    rows = []
    total_invested = 0.0
    total_market_value = 0.0

    for symbol, position in positions.items():
        current_price = current_prices[symbol]
        invested_value = position.cost_basis
        market_value = position.shares * current_price
        gain_loss = market_value - invested_value
        gain_loss_pct = gain_loss / invested_value * 100
        total_invested += invested_value
        total_market_value += market_value
        rows.append(
            {
                "timestamp": timestamp,
                "symbol": symbol,
                "shares": f"{position.shares:.8f}".rstrip("0").rstrip("."),
                "average_buy_price": f"{position.average_buy_price:.2f}",
                "current_price": f"{current_price:.2f}",
                "invested_value": f"{invested_value:.2f}",
                "market_value": f"{market_value:.2f}",
                "gain_loss": f"{gain_loss:.2f}",
                "gain_loss_pct": f"{gain_loss_pct:.2f}",
            }
        )

    total_gain_loss = total_market_value - total_invested
    total_gain_loss_pct = total_gain_loss / total_invested * 100
    rows.append(
        {
            "timestamp": timestamp,
            "symbol": "TOTAL",
            "shares": "",
            "average_buy_price": "",
            "current_price": "",
            "invested_value": f"{total_invested:.2f}",
            "market_value": f"{total_market_value:.2f}",
            "gain_loss": f"{total_gain_loss:.2f}",
            "gain_loss_pct": f"{total_gain_loss_pct:.2f}",
        }
    )
    return rows


def append_summary(rows: list[dict[str, str]], file_path: Path = SUMMARY_FILE) -> None:
    """Append summary rows, writing the CSV header for a new file."""
    write_header = not file_path.exists() or file_path.stat().st_size == 0
    with file_path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerows(rows)


def read_positive_number(prompt: str, *, allow_zero: bool = False) -> float:
    """Read a finite positive number, optionally allowing zero."""
    while True:
        value = input(prompt).strip()
        try:
            number = float(value)
        except ValueError:
            print("Enter a valid number.")
            continue
        if not math.isfinite(number) or number < 0 or (number == 0 and not allow_zero):
            qualifier = "zero or greater" if allow_zero else "greater than zero"
            print(f"Enter a number {qualifier}.")
            continue
        return number


def main() -> None:
    """Collect purchases and prices, display results, and log the summary."""
    try:
        supported_symbols = load_constituent_symbols()
    except (OSError, UnicodeDecodeError, csv.Error, ValueError) as error:
        raise SystemExit(f"Could not load the S&P constituents list: {error}") from error

    positions: dict[str, Position] = {}
    print(f"Loaded {len(supported_symbols)} S&P 500 ticker symbols.")
    print("Enter stock purchases. Leave the ticker blank when finished.")

    while True:
        symbol = input("Ticker symbol: ").strip().upper()
        if not symbol:
            break
        if symbol not in supported_symbols:
            print(f"{symbol} is not in the S&P 500 constituents list. Try again.")
            continue
        buy_price = read_positive_number("Buy price per share: ")
        shares = read_positive_number("Number of shares: ")
        positions.setdefault(symbol, Position()).add_purchase(buy_price, shares)

    if not positions:
        print("No holdings entered; nothing to summarize.")
        return

    current_prices = {}
    print("\nFetching the latest available prices from Yahoo Finance.")
    for symbol in positions:
        try:
            current_prices[symbol] = load_current_price(symbol)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
            raise SystemExit(f"Could not load a current price for {symbol}: {error}") from error

    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    rows = build_summary_rows(positions, current_prices, timestamp)

    print("\nPortfolio summary")
    print(
        f"{'Ticker':<10}{'Shares':>12}{'Avg. buy':>14}{'Current':>12}"
        f"{'Market value':>16}{'Gain/loss':>14}{'Gain/loss %':>14}"
    )
    for row in rows:
        if row["symbol"] == "TOTAL":
            print(
                f"\nTotal invested: ${float(row['invested_value']):,.2f}"
                f" | Total market value: ${float(row['market_value']):,.2f}"
                f" | Gain/loss: ${float(row['gain_loss']):,.2f}"
                f" ({float(row['gain_loss_pct']):.2f}%)"
            )
            continue
        print(
            f"{row['symbol']:<10} {float(row['shares']):>10g}"
            f" ${float(row['average_buy_price']):>10,.2f}"
            f" ${float(row['current_price']):>10,.2f}"
            f" ${float(row['market_value']):>13,.2f}"
            f" ${float(row['gain_loss']):>10,.2f}"
            f" {float(row['gain_loss_pct']):>10,.2f}%"
        )

    append_summary(rows)
    print(f"\nSummary appended to {SUMMARY_FILE.resolve()}")


if __name__ == "__main__":
    main()
