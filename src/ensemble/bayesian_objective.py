"""Optuna objective matching the evolutionary ensemble fitness."""

import numpy as np

from src.ensemble.evolution import (
    fitness_from_meta,
    noisy_metrics,
    portfolio_weight_entropy,
)


def softmax_np(logits):
    """Stable softmax for NumPy vectors."""
    shifted = logits - np.max(logits)
    exp_logits = np.exp(shifted)
    return exp_logits / exp_logits.sum()


def make_bayesian_objective(
    metrics_matrix,
    correlation_matrix,
    *,
    lambda_entropy: float,
    gamma_corr: float,
    metric_noise: float,
    alpha_l2: float,
):
    """Build a minimization objective (negative fitness) for Optuna."""
    n_strat = metrics_matrix.shape[1]

    def objective(trial):
        logits = np.array([trial.suggest_float(f"x{i}", -3, 3) for i in range(n_strat)])
        weights = softmax_np(logits)
        noisy_m = noisy_metrics(metrics_matrix, noise=metric_noise)
        blended = noisy_m @ weights
        base_fit = fitness_from_meta(blended)
        diversity = lambda_entropy * portfolio_weight_entropy(weights)
        corr_pen = gamma_corr * (weights @ correlation_matrix @ weights)
        l2_pen = alpha_l2 * np.sum(weights * weights)
        fitness = base_fit + diversity - corr_pen - l2_pen
        return -fitness

    return objective
