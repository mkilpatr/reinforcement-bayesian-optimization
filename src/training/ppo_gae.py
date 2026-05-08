"""Generalized advantage estimation for PPO."""

import torch


def compute_gae(rewards, values, dones, last_value, gamma=0.99, lam=0.95):
    """Compute GAE-Lambda advantages and returns.

    Args:
        rewards: (T,) tensor.
        values: (T,) tensor.
        dones: (T,) tensor of 0/1 episode terminals.
        last_value: scalar tensor for bootstrap after final step.
    """
    horizon = rewards.shape[0]
    advantages = torch.zeros(horizon, device=rewards.device)
    last_adv = torch.zeros(1, device=rewards.device)

    for step in reversed(range(horizon)):
        next_value = last_value if step == horizon - 1 else values[step + 1]
        next_nonterminal = 1.0 - dones[step]
        delta = rewards[step] + gamma * next_value * next_nonterminal - values[step]
        last_adv = delta + gamma * lam * next_nonterminal * last_adv
        advantages[step] = last_adv

    returns = advantages + values
    return advantages, returns
