"""Market data access (yfinance).

Kept behind a small function so tests and future data providers can swap it.
"""

from __future__ import annotations

import pandas as pd


def fetch_prices(
    tickers: list[str], start: str, end: str | None = None
) -> pd.DataFrame:
    """Download daily adjusted close prices for `tickers` between start and end."""
    import yfinance as yf

    data = yf.download(
        tickers,
        start=start,
        end=end,
        auto_adjust=True,
        progress=False,
        group_by="column",
    )
    if data is None or data.empty:
        raise ValueError("No price data returned for the requested tickers/range")

    if isinstance(data.columns, pd.MultiIndex):
        if "Close" not in data.columns.get_level_values(0):
            raise ValueError("Downloaded data did not contain a Close column")
        close = data["Close"]
    elif "Close" in data.columns:
        close = data["Close"]
        if isinstance(close, pd.Series):
            close = close.to_frame(tickers[0] if len(tickers) == 1 else "Close")
    else:
        close = data

    if isinstance(close, pd.Series):
        close = close.to_frame(tickers[0])

    close = close.dropna(how="all")
    if close.empty:
        raise ValueError("No aligned close prices returned for the requested tickers")
    return close
