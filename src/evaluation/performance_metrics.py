"""Quantstats-based performance summaries for return series."""

from typing import Optional

import numpy as np
import pandas as pd
import quantstats as qs

METRIC_NAMES = [
    "Annual Return",
    "Sharpe Ratio",
    "Omega Ratio",
    "Volatility",
    "Max Drawdown",
    "Sortino Ratio",
    "Calmar Ratio",
    "Tail Ratio",
    "Risk Return",
    "Skew",
    "Kurtosis",
    "CVaR_10day",
]


def calculate_performance_metrics(
    returns,
    risk_free_rate: float = 0.0354,
    start_date: Optional[str] = None,
):
    """Compute a standard panel of risk/return metrics."""
    returns_series = pd.Series(returns).dropna()
    if len(returns_series) == 0:
        raise ValueError("The returns series is empty.")

    if start_date is None:
        returns_series.index = pd.RangeIndex(len(returns_series))
    else:
        returns_series.index = pd.date_range(
            start=start_date, periods=len(returns_series), freq="D"
        )

    annualized_return = qs.stats.comp(returns_series)

    sharpe_ratio = qs.stats.sharpe(
        returns_series, rf=risk_free_rate, periods=252, annualize=True
    )
    try:
        omega_ratio = qs.stats.omega(
            returns_series.to_frame(),
            required_return=0,
            rf=risk_free_rate,
            periods=252,
        )
    except AttributeError:
        omega_ratio = float("nan")

    volatility = qs.stats.volatility(returns_series)
    max_drawdown = qs.stats.max_drawdown(returns_series)
    sortino_ratio = qs.stats.sortino(returns_series, rf=risk_free_rate, periods=252)
    calmar_ratio = qs.stats.calmar(returns_series, prepare_returns=True)
    tail_ratio = qs.stats.tail_ratio(returns_series, cutoff=0.95, prepare_returns=True)
    risk_return = qs.stats.risk_return_ratio(returns_series)
    skew = qs.stats.skew(returns_series)
    kurtosis = qs.stats.kurtosis(returns_series)

    returns_10d = (1 + returns_series).rolling(10).apply(np.prod, raw=True) - 1
    cvar_10day = qs.stats.cvar(returns_10d.dropna(), sigma=0.05)

    return {
        "Annual Return": annualized_return,
        "Sharpe Ratio": sharpe_ratio,
        "Omega Ratio": omega_ratio,
        "Volatility": volatility,
        "Max Drawdown": max_drawdown,
        "Sortino Ratio": sortino_ratio,
        "Calmar Ratio": calmar_ratio,
        "Tail Ratio": tail_ratio,
        "Risk Return": risk_return,
        "Skew": skew,
        "Kurtosis": kurtosis,
        "CVaR_10day": cvar_10day,
    }
