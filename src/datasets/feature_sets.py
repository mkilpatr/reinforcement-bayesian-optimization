import numpy as np
import pandas as pd
import torch
from sklearn.decomposition import PCA

from src.utils.helpers import calculate_indicators


def build_feature_tensor(ohlc_dict, df_market):
    
    tickers = list(ohlc_dict.keys())

    
    #  Build per‑ticker technical features:
   
    feature_list = []
    for ticker in tickers:
        df = ohlc_dict[ticker]
        feats = calculate_indicators(df)
        feats.columns = feats.columns.map(str)
        feature_list.append(feats)

    # MultiIndex panel: (ticker, feature)
    feature_panel = pd.concat(feature_list, axis=1, keys=tickers)
    feature_panel = feature_panel.ffill().bfill()

    # flatten MultiIndex :
    feature_panel.columns = feature_panel.columns.map(lambda x: f"{x[0]}__{x[1]}")

    
    #  Prepare macro features:
   
    df_macro = df_market.copy()
    df_macro.columns = [f"{p}_{t}" for p, t in df_macro.columns]  # flatten
    df_macro = df_macro.reindex(feature_panel.index).ffill().bfill()
    df_macro = (df_macro - df_macro.mean()) / (df_macro.std() + 1e-8)

   
    # Cross‑sectional features (fixed):
    
    cs_frames = []

    # extract base feature names :
    base_features = feature_list[0].columns.map(str)

    for base in base_features:
        # collect same feature across tickers:
        same_feat_cols = [f"{t}__{base}" for t in tickers]
        cs = feature_panel[same_feat_cols]

        # z-score across tickers:
        cs_z = (cs - cs.mean(axis=1).values[:, None]) / (cs.std(axis=1).values[:, None] + 1e-8)
        cs_z.columns = [f"CSZ__{base}__{t}" for t in tickers]
        cs_frames.append(cs_z)

        # rank across tickers:
        cs_rank = cs.rank(axis=1, pct=True)
        cs_rank.columns = [f"CSR__{base}__{t}" for t in tickers]
        cs_frames.append(cs_rank)

    cs_panel = pd.concat(cs_frames, axis=1)

    
    # Residual (idiosyncratic) returns:
    
    spx = df_market['Close', '^GSPC'].reindex(feature_panel.index).ffill().pct_change()

    resid_frames = {}
    for ticker in tickers:
        ret = ohlc_dict[ticker]['Close'].pct_change().reindex(feature_panel.index)
        beta = (ret.rolling(252).cov(spx) / spx.rolling(252).var()).fillna(0)
        resid = ret - beta * spx
        resid_frames[f"RESID__{ticker}"] = resid

    resid_panel = pd.concat(resid_frames.values(), axis=1)
    resid_panel.columns = resid_frames.keys()
    resid_panel = resid_panel.ffill().bfill()

    
    # PCA latent factors (returns):
    
    returns = pd.DataFrame({
        t: ohlc_dict[t]['Close'].pct_change() for t in tickers
    }).reindex(feature_panel.index).fillna(0)

    pca = PCA(n_components=3)
    pca_factors = pd.DataFrame(
        pca.fit_transform(returns),
        index=returns.index,
        columns=[f"PCA_ret_{i+1}" for i in range(3)]
    )

    
    #  Normalize per‑ticker and globally:
    
    # per‑ticker normalization:
    per_ticker_norm = feature_panel.copy()
    for ticker in tickers:
        cols = [c for c in feature_panel.columns if c.startswith(f"{ticker}__")]
        block = per_ticker_norm[cols]
        per_ticker_norm[cols] = (block - block.mean()) / (block.std() + 1e-8)

    # global normalization:
    global_norm = (feature_panel - feature_panel.mean()) / (feature_panel.std() + 1e-8)
    global_norm.columns = [f"GN__{c}" for c in global_norm.columns]

    
    # Combine ticker‑level features:
   
    ticker_features = pd.concat(
        [per_ticker_norm, global_norm, cs_panel, resid_panel],
        axis=1
    )

    
    # Convert to tensors:
   
    T = ticker_features.shape[0]
    N = len(tickers)

    # group columns by ticker prefix:
    ticker_blocks = []
    for ticker in tickers:
        cols = [c for c in ticker_features.columns if f"__{ticker}" in c or c.startswith(f"{ticker}__")]
        # Consistent ordering:
        cols = sorted(cols)
        ticker_blocks.append(ticker_features[cols])

    # stack into (T, N, F_ticker):
    ticker_tensor = torch.tensor(
        np.stack([block.values for block in ticker_blocks], axis=1),
        dtype=torch.float32
    )

    macro_tensor = torch.tensor(df_macro.values, dtype=torch.float32)
    latent_tensor = torch.tensor(pca_factors.values, dtype=torch.float32)

    return ticker_tensor, macro_tensor, latent_tensor, ticker_features.index, tickers