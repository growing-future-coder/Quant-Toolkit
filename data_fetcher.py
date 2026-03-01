"""Data fetching module for Chinese A-share stocks and ETFs.

This script uses baostock to query daily historical market data and saves
cleaned results to CSV for downstream research and backtesting.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

import baostock as bs
import pandas as pd


DEFAULT_FIELDS = (
    "date,code,open,high,low,close,preclose,volume,amount,"
    "adjustflag,turn,tradestatus,pctChg,isST"
)


def login_baostock() -> None:
    """Login to baostock and raise a clear error if authentication fails."""
    lg = bs.login()
    if lg.error_code != "0":
        raise ConnectionError(f"Baostock login failed: {lg.error_code} - {lg.error_msg}")


def logout_baostock() -> None:
    """Logout from baostock gracefully."""
    bs.logout()


def fetch_history_k_data(
    code: str,
    start_date: str,
    end_date: str,
    frequency: str = "d",
    adjustflag: str = "2",
    fields: str = DEFAULT_FIELDS,
) -> pd.DataFrame:
    """Fetch historical k-line data from baostock.

    Args:
        code: Security code (e.g., "sh.510300", "sz.159915").
        start_date: Inclusive start date in YYYY-MM-DD format.
        end_date: Inclusive end date in YYYY-MM-DD format.
        frequency: Data frequency, default daily ("d").
        adjustflag: Price adjustment flag: 1-post, 2-pre, 3-unadjusted.
        fields: Comma-separated field names requested from baostock.

    Returns:
        A cleaned pandas DataFrame sorted by date.
    """
    rs = bs.query_history_k_data_plus(
        code,
        fields,
        start_date=start_date,
        end_date=end_date,
        frequency=frequency,
        adjustflag=adjustflag,
    )

    if rs.error_code != "0":
        raise RuntimeError(f"Query failed: {rs.error_code} - {rs.error_msg}")

    rows = []
    while rs.next():
        rows.append(rs.get_row_data())

    if not rows:
        return pd.DataFrame(columns=fields.split(","))

    df = pd.DataFrame(rows, columns=rs.fields)

    numeric_columns = [
        "open",
        "high",
        "low",
        "close",
        "preclose",
        "volume",
        "amount",
        "turn",
        "pctChg",
    ]
    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    return df


def save_to_csv(df: pd.DataFrame, output_path: Path) -> Path:
    """Save DataFrame to CSV with parent directory auto-created."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch historical data via baostock.")
    parser.add_argument("--code", required=True, help='Instrument code, e.g. "sh.510300"')
    parser.add_argument("--start", required=True, help="Start date: YYYY-MM-DD")
    parser.add_argument("--end", required=True, help="End date: YYYY-MM-DD")
    parser.add_argument(
        "--output",
        default="data/market_data.csv",
        help="Output CSV path (default: data/market_data.csv)",
    )
    parser.add_argument("--frequency", default="d", help="K-line frequency (default: d)")
    parser.add_argument(
        "--adjustflag",
        default="2",
        choices=["1", "2", "3"],
        help="Price adjustment: 1-post, 2-pre, 3-unadjusted",
    )
    return parser.parse_args()


def main() -> Optional[int]:
    args = parse_args()
    output_path = Path(args.output)

    login_baostock()
    try:
        df = fetch_history_k_data(
            code=args.code,
            start_date=args.start,
            end_date=args.end,
            frequency=args.frequency,
            adjustflag=args.adjustflag,
        )
    finally:
        logout_baostock()

    save_to_csv(df, output_path)
    print(f"Fetched {len(df)} rows for {args.code}. Saved to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
