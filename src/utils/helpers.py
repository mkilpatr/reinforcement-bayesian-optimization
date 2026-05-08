import pandas as pd
import numpy as np
import talib as ta
import torch
import matplotlib.pyplot as plt
from IPython.display import clear_output

REWARD_IDS = {
    "sharpe":0,
    "short_only": 1,
    "spread": 2,
    "rank_ic": 3,
    "vol_target": 4,  
    " cross sectional": 5,
    "kelly": 6,
                          
    "regime_switch": 7,       
    "execution": 8,               
                  
    "smooth_pnl": 9,            
    "drawdown": 10,                 
    "liquidity": 11,               
    "factor_neutral": 12,    
    "low_turnover": 13,         
    "risk_parity_entropy": 14,  
}

def df_to_ohlc_dict(df_ohlc):
    ohlc_dict = {}
    tickers = df_ohlc.columns.get_level_values(0).unique()

    for t in tickers:
        sub = df_ohlc[t].copy()   # columns: Open, High, Low, Close, Adj Close, Volume
        ohlc_dict[t] = sub

    return ohlc_dict, list(tickers)

def calculate_indicators(stock_data):
    """
    Compute a compact set of technical indicators


    stock_data: DataFrame with ['Open','High','Low','Close','Volume']
    Returns: DataFrame of indicators aligned with stock_data.index
    """

    if stock_data is None or stock_data.empty:
        return None

    close = stock_data["Close"].astype(float)
    high = stock_data["High"].astype(float)
    low = stock_data["Low"].astype(float)
    volume = stock_data["Volume"].astype(float)

    # Trend / Momentum :
    macd, macd_signal, macd_hist = ta.MACD(close)
    rsi = ta.RSI(close)
    adx = ta.ADX(high, low, close)
    stoch_k, stoch_d = ta.STOCH(high, low, close)

    # Volatility :
    atr = ta.ATR(high, low, close)

    # Bollinger Band width (more informative than 3 bands):
    bb_upper, bb_middle, bb_lower = ta.BBANDS(close)
    bb_width = bb_upper - bb_lower

    #  Moving averages :
    ema20 = ta.EMA(close, timeperiod=20)
    ema50 = ta.EMA(close, timeperiod=50)

    #  Volume-based :
    mfi = ta.MFI(high, low, close, volume)

    #  Returns & volatility :
    ret_1 = close.pct_change(1)
    ret_5 = close.pct_change(5)
    vol_5 = close.pct_change().rolling(5).std()

    indicators = pd.DataFrame({
        # Momentum / Trend :
        "MACD_Hist": macd_hist,
        "RSI": rsi,
        "ADX": adx,
        "STOCH_K": stoch_k,

        # Volatility:
        "ATR": atr,
        "BB_Width": bb_width,

        # Moving averages:
        "EMA_20": ema20,
        "EMA_50": ema50,

        # Volume-based:
        "MFI": mfi,

        # Returns & short-term vol:
        "Ret_1": ret_1,
        "Ret_5": ret_5,
        "Vol_5": vol_5,
    }, index=stock_data.index)

    # Clean missing values:
    indicators = indicators.replace([np.inf, -np.inf], np.nan).fillna(0.0)

    return indicators

def plot_training(reward_history, entropy_history, scores_history, epoch):
    if epoch % 10 != 0:
        return  # plot every 5 epochs

    clear_output(wait=True)
    fig, axs = plt.subplots(3, 1, figsize=(12, 10))

    #  Reward history:
    axs[0].plot(reward_history, label="Avg Reward")
    axs[0].set_title("Reward History")
    axs[0].legend()

    #  Entropy history:
    axs[1].plot(entropy_history, label="Entropy", color="orange")
    axs[1].set_title("Policy Entropy")
    axs[1].legend()

    #  Score magnitude:
    if len(scores_history) > 0:
        scores_arr = torch.stack(scores_history).cpu().numpy()
        axs[2].plot(scores_arr.mean(axis=1), label="Mean Score")
        axs[2].plot(scores_arr.std(axis=1), label="Score Std")
        axs[2].set_title("Score Magnitude")
        axs[2].legend()

    plt.tight_layout()
    plt.show()