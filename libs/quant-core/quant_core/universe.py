"""Point-in-time index membership utilities."""

from __future__ import annotations

import numpy as np
import pandas as pd


def membership_panel(
    membership_history: pd.DataFrame, dates: pd.DatetimeIndex
) -> pd.DataFrame:
    """Build a boolean point-in-time membership panel.

    Parameters
    ----------
    membership_history : pd.DataFrame
        Must contain `date` (effective date) and `tickers` (comma-separated
        list of index members effective from that date). A ticker is a member
        on date D if D falls in the last row with effective date <= D.
    dates : pd.DatetimeIndex
        Evaluation dates (e.g. month-ends).

    Returns
    -------
    pd.DataFrame
        Boolean DataFrame indexed by `dates`, columns = all tickers seen in
        the history, True where the ticker was a member on that date.
    """
    if "date" not in membership_history.columns or "tickers" not in membership_history.columns:
        raise ValueError("membership_history must have 'date' and 'tickers' columns")
    hist = membership_history.copy()
    hist["date"] = pd.to_datetime(hist["date"])
    hist = hist.sort_values("date").reset_index(drop=True)

    dates = pd.DatetimeIndex(pd.to_datetime(dates)).sort_values()
    tickers = sorted(
        {
            t.strip()
            for s in hist["tickers"].dropna().astype(str)
            for t in s.split(",")
            if t.strip()
        }
    )
    panel = pd.DataFrame(False, index=dates, columns=tickers)

    effective_dates = hist["date"].to_numpy(dtype="datetime64[ns]")
    query_dates = dates.to_numpy(dtype="datetime64[ns]")
    positions = np.searchsorted(effective_dates, query_dates, side="right") - 1

    for dt, pos in zip(dates, positions):
        if pos < 0:
            continue
        members = {
            t.strip() for t in str(hist.iloc[pos]["tickers"]).split(",") if t.strip()
        }
        if members:
            panel.loc[dt, list(members)] = True

    return panel
