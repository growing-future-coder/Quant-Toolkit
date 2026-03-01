"""Moving Average Crossover strategy backtest.

The module demonstrates a clean and reproducible vectorized backtest pipeline
using pandas and numpy, suitable for educational and portfolio usage.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class BacktestResult:
    total_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    max_drawdown: float


def compute_signals(df: pd.DataFrame, short_window: int = 5, long_window: int = 20) -> pd.DataFrame:
    """Generate MA crossover signals.

    Signal = 1 when short MA > long MA, otherwise 0.
    """
    if short_window >= long_window:
        raise ValueError("short_window must be smaller than long_window")

    out = df.copy()
    out["short_ma"] = out["close"].rolling(window=short_window, min_periods=short_window).mean()
    out["long_ma"] = out["close"].rolling(window=long_window, min_periods=long_window).mean()
    out["signal"] = (out["short_ma"] > out["long_ma"]).astype(int)
    out["position"] = out["signal"].shift(1).fillna(0)
    return out


def run_backtest(df: pd.DataFrame) -> tuple[pd.DataFrame, BacktestResult]:
    """Run a simple long-only MA crossover backtest."""
    bt = df.copy()
    bt["asset_return"] = bt["close"].pct_change().fillna(0)
    bt["strategy_return"] = bt["position"] * bt["asset_return"]

    bt["asset_nav"] = (1 + bt["asset_return"]).cumprod()
    bt["strategy_nav"] = (1 + bt["strategy_return"]).cumprod()

    total_return = bt["strategy_nav"].iloc[-1] - 1
    daily_ret = bt["strategy_return"]
    annualized_return = (1 + total_return) ** (252 / max(len(bt), 1)) - 1
    annualized_volatility = daily_ret.std(ddof=0) * np.sqrt(252)
    sharpe_ratio = annualized_return / annualized_volatility if annualized_volatility > 0 else 0.0

    rolling_max = bt["strategy_nav"].cummax()
    drawdown = bt["strategy_nav"] / rolling_max - 1
    max_drawdown = drawdown.min()

    result = BacktestResult(
        total_return=float(total_return),
        annualized_return=float(annualized_return),
        annualized_volatility=float(annualized_volatility),
        sharpe_ratio=float(sharpe_ratio),
        max_drawdown=float(max_drawdown),
    )
    return bt, result


def load_price_data(path: Path) -> pd.DataFrame:
    """Load CSV data with required fields."""
    df = pd.read_csv(path, parse_dates=["date"])
    required = {"date", "close"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return df.sort_values("date").reset_index(drop=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MA Crossover backtest demo")
    parser.add_argument("--input", default="data/market_data.csv", help="Input market CSV path")
    parser.add_argument("--short", type=int, default=5, help="Short MA window")
    parser.add_argument("--long", type=int, default=20, help="Long MA window")
    parser.add_argument("--output", default="data/ma_backtest_result.csv", help="Backtest output CSV path")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data = load_price_data(Path(args.input))
    data = compute_signals(data, short_window=args.short, long_window=args.long)
    bt_df, metrics = run_backtest(data)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    bt_df.to_csv(output_path, index=False)

    print("Backtest complete.")
    print(f"Total Return        : {metrics.total_return:.2%}")
    print(f"Annualized Return   : {metrics.annualized_return:.2%}")
    print(f"Annualized Volatility: {metrics.annualized_volatility:.2%}")
    print(f"Sharpe Ratio        : {metrics.sharpe_ratio:.3f}")
    print(f"Max Drawdown        : {metrics.max_drawdown:.2%}")
    print(f"Saved detailed output to: {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
