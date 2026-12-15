"""Educational moving-average paper trader; this does not place real orders.

Input CSV must contain Date and Close columns. Historical results do not predict
future performance, and no strategy can guarantee profits.
"""

import argparse
import csv
from datetime import datetime


def load_prices(path):
	prices = []
	with open(path, newline="", encoding="utf-8-sig") as file:
		reader = csv.DictReader(file)
		if not reader.fieldnames or not {"Date", "Close"}.issubset(reader.fieldnames):
			raise ValueError("CSV must have Date and Close columns")
		for row in reader:
			date = datetime.fromisoformat(row["Date"].strip()).date()
			close = float(row["Close"])
			if close <= 0:
				raise ValueError(f"Invalid closing price on {date}")
			prices.append((date, close))
	prices.sort()
	if len(prices) < 2 or len({date for date, _ in prices}) != len(prices):
		raise ValueError("Need at least two rows with unique dates")
	return prices


def backtest(prices, initial_cash, short_window, long_window, fee_rate):
	cash, shares = initial_cash, 0.0
	trades = 0
	for index in range(long_window, len(prices)):
		# Use only data available through the prior close; trade at today's close.
		prior = [price for _, price in prices[:index]]
		short_avg = sum(prior[-short_window:]) / short_window
		long_avg = sum(prior[-long_window:]) / long_window
		price = prices[index][1]

		if short_avg > long_avg and shares == 0:
			shares = cash / (price * (1 + fee_rate))
			cash -= shares * price * (1 + fee_rate)
			trades += 1
		elif short_avg <= long_avg and shares > 0:
			cash += shares * price * (1 - fee_rate)
			shares = 0.0
			trades += 1

	final_value = cash + shares * prices[-1][1]
	return final_value, trades, shares


def main():
	parser = argparse.ArgumentParser(description="Run a moving-average paper-trading backtest")
	parser.add_argument("csv", help="CSV containing Date and Close columns")
	parser.add_argument("--cash", type=float, default=10_000, help="Starting paper balance")
	parser.add_argument("--short", type=int, default=5, help="Short moving-average window")
	parser.add_argument("--long", type=int, default=20, help="Long moving-average window")
	parser.add_argument("--fee", type=float, default=0.001, help="Estimated fee per side (default: 0.1%%)")
	args = parser.parse_args()

	if args.cash <= 0 or args.short < 1 or args.long <= args.short:
		parser.error("cash must be positive and windows must satisfy 1 <= short < long")
	if not 0 <= args.fee < 1:
		parser.error("fee must be between 0 and 1")

	try:
		prices = load_prices(args.csv)
		final_value, trades, open_shares = backtest(
			prices, args.cash, args.short, args.long, args.fee
		)
	except (OSError, ValueError, KeyError) as error:
		parser.error(str(error))

	change = final_value - args.cash
	print(f"Period: {prices[0][0]} to {prices[-1][0]}")
	print(f"Starting paper balance: ${args.cash:,.2f}")
	print(f"Ending paper value:     ${final_value:,.2f}")
	print(f"Paper P/L:              ${change:,.2f} ({change / args.cash:.2%})")
	print(f"Completed trades:       {trades}")
	if open_shares:
		print("An open position is valued at the final close; no real orders were placed.")


if __name__ == "__main__":
	main()
