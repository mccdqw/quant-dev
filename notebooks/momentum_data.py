"""Data helpers for the Phase 1 momentum research notebook.

Downloads and caches:
  1. Point-in-time S&P 500 membership history (fja05680/sp500 on GitHub).
  2. Daily adjusted close prices from yfinance for every ticker that was an
     S&P 500 member at any point in the research window.

Run directly to pre-populate the cache:

    python notebooks/momentum_data.py
"""

from __future__ import annotations

import io
import time
from pathlib import Path

import pandas as pd
import requests

NOTEBOOK_DIR = Path(__file__).resolve().parent
DATA_DIR = NOTEBOOK_DIR / "data"
HISTORY_URL = (
    "https://raw.githubusercontent.com/fja05680/sp500/master/"
    "S%26P%20500%20Historical%20Components.csv"
)
DEFAULT_START = "2009-01-01"
DEFAULT_END = "2024-12-31"


def to_yahoo_ticker(ticker: str) -> str:
    """Yahoo Finance uses '-' for share-class dots (BRK.B -> BRK-B)."""
    return ticker.replace(".", "-")


def load_membership_history(
    cache_path: Path = DATA_DIR / "sp500_history.csv",
    url: str = HISTORY_URL,
) -> pd.DataFrame:
    """Load point-in-time S&P 500 membership history, caching locally."""
    if cache_path.exists():
        hist = pd.read_csv(cache_path)
    else:
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(response.text, encoding="utf-8")
        hist = pd.read_csv(io.StringIO(response.text))

    hist["date"] = pd.to_datetime(hist["date"])
    return hist.sort_values("date").reset_index(drop=True)


def universe_tickers(
    history: pd.DataFrame, start: str = DEFAULT_START, end: str = DEFAULT_END
) -> list[str]:
    """Every ticker that was an index member at any time in [start, end]."""
    subset = history[
        (history["date"] >= pd.Timestamp(start)) & (history["date"] <= pd.Timestamp(end))
    ]
    tickers = {
        t.strip()
        for tickers in subset["tickers"].dropna().astype(str)
        for t in tickers.split(",")
        if t.strip()
    }
    return sorted(tickers)


def _extract_close(data: pd.DataFrame, chunk: list[str]) -> pd.DataFrame:
    if data is None or data.empty:
        return pd.DataFrame()
    if isinstance(data.columns, pd.MultiIndex):
        if "Close" not in data.columns.get_level_values(0):
            return pd.DataFrame()
        close = data["Close"].copy()
    elif "Close" in data.columns:
        close = data["Close"].to_frame()
    else:
        close = data.copy()

    # Map Yahoo symbols back to dataset symbols (BRK-B -> BRK.B).
    yahoo_to_ticker = {to_yahoo_ticker(t): t for t in chunk}
    close = close.rename(columns=lambda c: yahoo_to_ticker.get(c, c))
    return close


def download_prices(
    tickers: list[str],
    start: str = DEFAULT_START,
    end: str = DEFAULT_END,
    cache_path: Path = DATA_DIR / "sp500_prices.parquet",
    chunk_size: int = 40,
    pause_seconds: float = 1.0,
    force: bool = False,
) -> pd.DataFrame:
    """Download daily adjusted closes for `tickers`, caching to parquet."""
    if cache_path.exists() and not force:
        return pd.read_parquet(cache_path)

    import yfinance as yf

    frames: list[pd.DataFrame] = []
    failed_chunks: list[int] = []
    for i in range(0, len(tickers), chunk_size):
        chunk = tickers[i : i + chunk_size]
        yahoo_chunk = [to_yahoo_ticker(t) for t in chunk]
        try:
            data = yf.download(
                yahoo_chunk,
                start=start,
                end=end,
                auto_adjust=True,
                progress=False,
                group_by="column",
            )
        except Exception as exc:  # noqa: BLE001  # pragma: no cover - network dependent
            print(f"Chunk {i}-{i + len(chunk)} failed: {exc}")
            failed_chunks.append(i)
            continue

        close = _extract_close(data, chunk)
        if close.empty:
            failed_chunks.append(i)
            continue
        frames.append(close)
        print(
            f"Downloaded {min(i + chunk_size, len(tickers))}/{len(tickers)} tickers "
            f"({close.shape[0]} dates, {close.shape[1]} symbols)"
        )
        time.sleep(pause_seconds)

    if not frames:
        raise RuntimeError("yfinance returned no price data")

    prices = pd.concat(frames, axis=1)
    prices = prices.loc[:, ~prices.columns.duplicated()]
    prices = prices.sort_index()
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    prices.to_parquet(cache_path)
    if failed_chunks:
        print(f"{len(failed_chunks)} chunk(s) failed; retry with force=True if needed.")
    return prices


def download_benchmark(
    ticker: str = "SPY",
    start: str = DEFAULT_START,
    end: str = DEFAULT_END,
    cache_path: Path | None = None,
    force: bool = False,
) -> pd.Series:
    """Download monthly month-end adjusted close for a benchmark ETF."""
    if cache_path is None:
        cache_path = DATA_DIR / f"{ticker.lower()}_monthly_prices.parquet"
    if cache_path.exists() and not force:
        df = pd.read_parquet(cache_path)
        return df.iloc[:, 0]

    import yfinance as yf

    data = yf.download(
        ticker,
        start=start,
        end=end,
        auto_adjust=True,
        progress=False,
        group_by="column",
    )
    if data is None or data.empty:
        raise RuntimeError(f"No benchmark data returned for {ticker}")
    if isinstance(data.columns, pd.MultiIndex):
        close = data["Close"].iloc[:, 0]
    else:
        close = data["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
    monthly = close.resample("ME").last().to_frame(ticker)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    monthly.to_parquet(cache_path)
    return monthly.iloc[:, 0]


if __name__ == "__main__":
    history = load_membership_history()
    tickers = universe_tickers(history)
    print(f"{len(tickers)} unique S&P 500 tickers in {DEFAULT_START}..{DEFAULT_END}")
    prices = download_prices(tickers)
    print(f"Saved prices: {prices.shape[0]} dates x {prices.shape[1]} tickers")
    coverage = prices.notna().any(axis=0).sum()
    print(f"Tickers with at least one price: {coverage}/{len(tickers)}")
    spy = download_benchmark()
    print(f"Saved SPY benchmark: {len(spy)} months")
