"""Evolutionary ensemble weighting over strategy metric columns."""

import numpy as np

METRIC_IDX = {
    "annual": 0,
    "sharpe": 1,
    "omega": 2,
    "vol": 3,
    "maxdd": 4,
    "sortino": 5,
    "calmar": 6,
    "tail": 7,
    "riskret": 8,
    "skew": 9,
    "kurt": 10,
    "cvar": 11,
}


def fitness_from_meta(metrics_row):
    """Scalar fitness from one row of meta-metrics (higher is better)."""
    reward = (
        2 * metrics_row[METRIC_IDX["sharpe"]]
        + 1.5 * metrics_row[METRIC_IDX["sortino"]]
        + 1.5 * metrics_row[METRIC_IDX["calmar"]]
        + 1.0 * metrics_row[METRIC_IDX["tail"]]
        + 1.0 * metrics_row[METRIC_IDX["annual"]]
        + 0.5 * metrics_row[METRIC_IDX["omega"]]
        + 0.5 * metrics_row[METRIC_IDX["riskret"]]
    )
    penalty = (
        1.0 * metrics_row[METRIC_IDX["vol"]]
        + 1.0 * abs(metrics_row[METRIC_IDX["maxdd"]])
        + 0.5 * max(-metrics_row[METRIC_IDX["skew"]], 0)
        + 0.5 * metrics_row[METRIC_IDX["cvar"]]
    )
    return reward - penalty


def random_weights(count):
    """Sample from the probability simplex."""
    return np.random.dirichlet(np.ones(count))


def repair_weights(weights):
    """Project onto non-negative simplex."""
    weights = np.maximum(weights, 0)
    total = weights.sum()
    return weights / total if total > 0 else random_weights(len(weights))


def portfolio_weight_entropy(weights, eps=1e-12):
    """Shannon entropy of portfolio weights."""
    clipped = np.clip(weights, eps, 1.0)
    return -np.sum(clipped * np.log(clipped))


def noisy_metrics(metrics_matrix, noise=0.02):
    """Multiplicative Gaussian noise for robustness tests."""
    return metrics_matrix * (1 + np.random.normal(0, noise, metrics_matrix.shape))


def evolve(
    metrics_matrix,
    returns_matrix=None,
    n_pop=80,
    n_gen=300,
    elite_frac=0.10,
    mut_sigma=0.08,
    metric_noise=0.02,
    lambda_entropy=0.05,
    gamma_corr=0.5,
    alpha_l2=0.5,
):
    """Evolve simplex weights over strategies using tournament selection."""
    n_strat = metrics_matrix.shape[1]
    population = np.array([random_weights(n_strat) for _ in range(n_pop)])

    correlation = None
    if returns_matrix is not None:
        correlation = np.corrcoef(returns_matrix.T)
        correlation = np.nan_to_num(correlation, nan=0.0)

    for _generation in range(n_gen):
        fitness_values = []

        for weights in population:
            noisy_m = noisy_metrics(metrics_matrix, noise=metric_noise)
            blended = noisy_m @ weights
            base_fit = fitness_from_meta(blended)
            div_reward = lambda_entropy * portfolio_weight_entropy(weights)

            corr_pen = 0.0
            if correlation is not None:
                corr_pen = gamma_corr * (weights @ correlation @ weights)

            fitness_values.append(base_fit + div_reward - corr_pen)

        fitness_values = np.array(fitness_values)
        order = np.argsort(-fitness_values)
        population = population[order]
        fitness_values = fitness_values[order]

        n_elite = max(1, int(elite_frac * n_pop))
        new_population = [population[i].copy() for i in range(n_elite)]

        def tournament_select(k=3):
            cand_idx = np.random.choice(n_pop, size=k, replace=False)
            best_idx = cand_idx[np.argmax(fitness_values[cand_idx])]
            return population[best_idx]

        while len(new_population) < n_pop:
            parent_a = tournament_select()
            parent_b = tournament_select()
            blend = np.random.rand()
            child = blend * parent_a + (1 - blend) * parent_b
            child += np.random.normal(0, mut_sigma, size=n_strat)
            child = repair_weights(child)
            new_population.append(child)

        population = np.array(new_population)

    final_fitness = []
    for weights in population:
        blended = metrics_matrix @ weights
        base_fit = fitness_from_meta(blended)
        div_reward = lambda_entropy * portfolio_weight_entropy(weights)

        corr_pen = 0.0
        if correlation is not None:
            corr_pen = gamma_corr * (weights @ correlation @ weights)

        l2_pen = alpha_l2 * np.sum(weights * weights)
        final_fitness.append(base_fit + div_reward - corr_pen - l2_pen)

    final_fitness = np.array(final_fitness)
    best_idx = np.argmax(final_fitness)
    best_weights = population[best_idx]
    best_meta = metrics_matrix @ best_weights

    return best_weights, best_meta, final_fitness[best_idx]
