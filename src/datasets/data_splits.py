"""Align labels with features and create train/test tensor splits."""

import pandas as pd
import torch


def prepare_future_returns(
    ticker_tensor: torch.Tensor,
    macro_tensor: torch.Tensor,
    latent_tensor: torch.Tensor,
    dates,
    df_close: pd.DataFrame,
    horizon: int,
):
    """Build forward returns at ``horizon`` and trim tensors to match.

    ``df_close`` must be wide (one column per ticker), aligned with ``dates``.
    """
    df_close = df_close.reindex(dates)
    future_ret_df = df_close.shift(-horizon) / df_close - 1
    future_ret_df = future_ret_df.iloc[:-horizon]

    end = len(future_ret_df)
    ticker_tensor = ticker_tensor[:end]
    macro_tensor = macro_tensor[:end]
    latent_tensor = latent_tensor[:end]
    dates_out = dates[:end]
    future_ret = torch.tensor(future_ret_df.values, dtype=torch.float32)
    return ticker_tensor, macro_tensor, latent_tensor, dates_out, future_ret


def train_test_split_tensors(
    ticker_tensor,
    macro_tensor,
    latent_tensor,
    future_ret,
    dates,
    train_fraction: float = 0.8,
):
    """Split along time for supervised targets and features."""
    total = len(dates)
    split = int(total * train_fraction)
    return {
        "split_index": split,
        "ticker_train": ticker_tensor[:split],
        "ticker_test": ticker_tensor[split:],
        "macro_train": macro_tensor[:split],
        "macro_test": macro_tensor[split:],
        "latent_train": latent_tensor[:split],
        "latent_test": latent_tensor[split:],
        "future_ret_train": future_ret[:split],
        "future_ret_test": future_ret[split:],
        "train_dates": dates[:split],
        "test_dates": dates[split:],
    }
