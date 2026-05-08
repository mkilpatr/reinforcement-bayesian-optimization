"""Matplotlib/Seaborn charts for multi-strategy portfolio experiments."""

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def plot_average_weights(df_ticker_avg):
    df_ticker_avg.plot(kind="bar", stacked=True, figsize=(16, 8))
    plt.title("Stacked Bar Chart of Average Ticker Weights")
    plt.ylabel("Average Weight")
    plt.xlabel("Ticker")
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.show()


def plot_return_distributions(portfolio_returns: dict):
    plt.figure(figsize=(12, 6))
    for name, series in portfolio_returns.items():
        sns.kdeplot(series, label=name, fill=True, alpha=0.2)
    plt.title("Portfolio Return Distributions")
    plt.xlabel("Daily Return")
    plt.ylabel("Density")
    plt.legend()
    plt.show()

    frame = pd.DataFrame(portfolio_returns)

    plt.figure(figsize=(12, 6))
    sns.violinplot(data=frame, orient="vertical")
    plt.title("Portfolio Return Distributions (Violin Plot)")
    plt.ylabel("Daily Return")
    plt.show()

    plt.figure(figsize=(12, 6))
    sns.boxplot(data=frame)
    plt.title("Portfolio Return Distributions (Boxplot)")
    plt.ylabel("Daily Return")
    plt.show()


def plot_cumulative_returns(frame: pd.DataFrame, title: str):
    cumulative = (1 + frame).cumprod()
    plt.figure(figsize=(12, 6))
    for column in cumulative.columns:
        plt.plot(cumulative[column], label=column)
    plt.title(title)
    plt.ylabel("Growth of $1")
    plt.legend()
    plt.show()


def plot_ensemble_comparison(cumul_bo, cumul_ea, cumul_strats):
    plt.figure(figsize=(14, 7))
    plt.plot(cumul_bo, label="BO Portfolio", linewidth=3, color="blue")
    plt.plot(cumul_ea, label="EA Portfolio", linewidth=3, color="black")
    for column in cumul_strats.columns:
        plt.plot(cumul_strats[column], alpha=0.25, linewidth=1)
    plt.title(" BO vs EA vs PPO Strategies")
    plt.xlabel("Time")
    plt.ylabel("Cumulative Return")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.show()


def plot_weight_comparison(df_weights):
    plt.figure(figsize=(12, 6))
    df_weights.T.plot(kind="bar", stacked=True, figsize=(14, 6))
    plt.title("Stacked Weight Comparison: EA vs BO")
    plt.ylabel("Weight")
    plt.xlabel("Optimizer")
    plt.legend(title="Strategy", bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(14, 6))
    df_weights.plot(kind="bar", stacked=True, figsize=(14, 6))
    plt.title("Stacked Weights by Strategy (EA + BO)")
    plt.ylabel("Weight")
    plt.xlabel("Strategy")
    plt.xticks(rotation=45, ha="right")
    plt.legend(title="Optimizer")
    plt.tight_layout()
    plt.show()
