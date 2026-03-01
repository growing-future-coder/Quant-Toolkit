"""LOF arbitrage monitor (mock version).

This module demonstrates how to monitor premium/discount opportunities for
Listed Open-ended Funds (LOFs) by comparing market prices and estimated NAV.
Data here is mocked for demonstration and portfolio purposes.
"""

from __future__ import annotations

import argparse
import random
import time
from dataclasses import dataclass


@dataclass
class LofQuote:
    symbol: str
    market_price: float
    estimated_nav: float

    @property
    def premium_discount_rate(self) -> float:
        return (self.market_price - self.estimated_nav) / self.estimated_nav


def mock_quote(symbol: str, nav_base: float = 1.0) -> LofQuote:
    """Generate a mock LOF quote with random premium/discount."""
    estimated_nav = round(random.uniform(nav_base * 0.98, nav_base * 1.02), 4)
    market_price = round(estimated_nav * random.uniform(0.96, 1.04), 4)
    return LofQuote(symbol=symbol, market_price=market_price, estimated_nav=estimated_nav)


def evaluate_opportunity(quote: LofQuote, threshold: float) -> str:
    """Return a readable monitoring decision based on premium/discount threshold."""
    spread = quote.premium_discount_rate
    if spread >= threshold:
        return "Potential Short Arbitrage (premium too high)"
    if spread <= -threshold:
        return "Potential Long Arbitrage (discount too deep)"
    return "No actionable signal"


def monitor(symbol: str, threshold: float, interval: int, rounds: int) -> None:
    """Run periodic LOF premium/discount monitoring with mock data."""
    print(f"Start monitoring {symbol} | threshold={threshold:.2%} | interval={interval}s")
    for i in range(1, rounds + 1):
        quote = mock_quote(symbol)
        spread = quote.premium_discount_rate
        signal = evaluate_opportunity(quote, threshold)

        print(
            f"[{i:02d}] {symbol} | market={quote.market_price:.4f} | "
            f"iNAV={quote.estimated_nav:.4f} | premium/discount={spread:+.2%} | {signal}"
        )
        time.sleep(interval)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Mock LOF arbitrage monitor")
    parser.add_argument("--symbol", default="SH501018", help="LOF symbol")
    parser.add_argument("--threshold", type=float, default=0.015, help="Alert threshold, e.g. 0.015")
    parser.add_argument("--interval", type=int, default=2, help="Polling interval in seconds")
    parser.add_argument("--rounds", type=int, default=10, help="Number of polling rounds")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    monitor(
        symbol=args.symbol,
        threshold=args.threshold,
        interval=args.interval,
        rounds=args.rounds,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
