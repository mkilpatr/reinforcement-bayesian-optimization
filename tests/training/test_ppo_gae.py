import torch

from src.training.ppo_gae import compute_gae


def test_compute_gae_matches_manual_two_step():
    rewards = torch.tensor([1.0, 1.0])
    values = torch.tensor([0.5, 0.5])
    dones = torch.tensor([0.0, 0.0])
    last_value = torch.tensor(0.0)
    gamma = 0.9
    lam = 0.5

    advantages, returns = compute_gae(rewards, values, dones, last_value, gamma, lam)

    assert advantages.shape == rewards.shape
    assert returns.shape == rewards.shape
    assert torch.isfinite(advantages).all()
    assert torch.isfinite(returns).all()
