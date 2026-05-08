"""Proximal policy optimization training loop for portfolio environments."""

import numpy as np
import torch

from src.training.ppo_gae import compute_gae
from src.training.ppo_update import ppo_minibatch_updates
from src.utils.helpers import plot_training


def train_ppo(
    env,
    policy,
    optimizer,
    num_epochs=20,
    rollout_steps=256,
    minibatch_size=64,
    gamma=0.99,
    lam=0.95,
    clip_eps=0.1,
    policy_epochs=5,
    entropy_coef=0.01,
    value_coef=0.1,
    max_grad_norm=0.1,
    device="cpu",
):
    """Train policy with PPO on ``env`` (must expose rollout tensors)."""
    reward_history = []
    entropy_history = []
    scores_history = []

    ticker_all = env.ticker_tensor.to(device)
    macro_all = env.macro_tensor.to(device)
    latent_all = env.latent_tensor.to(device)

    ticker_mean = ticker_all.mean(dim=0)
    ticker_std = ticker_all.std(dim=0) + 1e-6
    macro_mean = macro_all.mean(dim=0)
    macro_std = macro_all.std(dim=0) + 1e-6
    latent_mean = latent_all.mean(dim=0)
    latent_std = latent_all.std(dim=0) + 1e-6

    def normalize_obs(obs_dict):
        ticker_loc = (obs_dict["ticker"].to(device) - ticker_mean) / ticker_std
        macro_loc = (obs_dict["macro"].to(device) - macro_mean) / macro_std
        latent_loc = (obs_dict["latent"].to(device) - latent_mean) / latent_std
        rid_loc = obs_dict["reward_id"].to(device)
        return ticker_loc, macro_loc, latent_loc, rid_loc

    for epoch in range(num_epochs):
        policy_losses = []
        value_losses = []
        entropies = []

        ticker_buf = []
        macro_buf = []
        latent_buf = []
        rid_buf = []
        scores_buf = []
        logp_buf = []
        rew_buf = []
        val_buf = []
        done_buf = []
        entropy_buf = []
        act_buf = []

        obs_dict = env.reset()
        ticker, macro, latent, rid = normalize_obs(obs_dict)

        for _step in range(rollout_steps):
            z, value, dist = policy(
                ticker.unsqueeze(0),
                macro.unsqueeze(0),
                latent.unsqueeze(0),
                rid.unsqueeze(0),
            )
            z = z.squeeze(0)
            value = value.squeeze(0)
            scores = torch.tanh(z)

            scores_history.append(scores.detach().cpu())

            logp_z = dist.log_prob(z).sum(dim=-1)
            logp_action = logp_z - torch.log(1 - scores**2 + 1e-6).sum(dim=-1)
            entropy_step = dist.entropy().sum(dim=-1)

            next_obs_dict, reward, done, _info = env.step(scores.detach().cpu())

            ticker_buf.append(ticker.detach())
            macro_buf.append(macro.detach())
            latent_buf.append(latent.detach())
            rid_buf.append(rid.detach())
            act_buf.append(z.detach())
            scores_buf.append(scores.detach())
            logp_buf.append(logp_action.detach())
            rew_buf.append(torch.tensor(reward * 1.0, device=device))
            val_buf.append(value.detach())
            done_buf.append(torch.tensor(float(done), device=device))
            entropy_buf.append(entropy_step.detach().item())

            if done:
                obs_dict = env.reset()
                ticker, macro, latent, rid = normalize_obs(obs_dict)
            else:
                ticker, macro, latent, rid = normalize_obs(next_obs_dict)

        ticker_buf = torch.stack(ticker_buf)
        macro_buf = torch.stack(macro_buf)
        latent_buf = torch.stack(latent_buf)
        rid_buf = torch.stack(rid_buf)
        act_buf = torch.stack(act_buf)
        scores_buf = torch.stack(scores_buf)
        logp_buf = torch.stack(logp_buf)
        rew_buf = torch.stack(rew_buf)
        val_buf = torch.stack(val_buf)
        done_buf = torch.stack(done_buf)

        with torch.no_grad():
            _z_last, last_value, _ = policy(
                ticker.unsqueeze(0),
                macro.unsqueeze(0),
                latent.unsqueeze(0),
                rid.unsqueeze(0),
            )
            last_value = last_value.squeeze()

        advantages, returns = compute_gae(
            rew_buf, val_buf, done_buf, last_value, gamma=gamma, lam=lam
        )
        advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-6)

        pl, vl, ent = ppo_minibatch_updates(
            policy,
            optimizer,
            ticker_buf,
            macro_buf,
            latent_buf,
            rid_buf,
            act_buf,
            logp_buf,
            val_buf,
            advantages,
            returns,
            rollout_steps,
            minibatch_size,
            policy_epochs,
            clip_eps,
            value_coef,
            entropy_coef,
            max_grad_norm,
            device,
        )
        policy_losses.extend(pl)
        value_losses.extend(vl)
        entropies.extend(ent)

        reward_history.append(rew_buf.sum().item())
        entropy_history.append(torch.tensor(entropy_buf).mean().item())

        avg_policy_loss = np.mean(policy_losses) if policy_losses else 0.0
        avg_value_loss = np.mean(value_losses) if value_losses else 0.0
        avg_reward = rew_buf.mean().item() if len(rew_buf) > 0 else 0.0
        avg_entropy = np.mean(entropies) if entropies else 0.0

        print(
            f"Epoch {epoch:03d} | "
            f"Policy: {avg_policy_loss:.4f} | "
            f"Value: {avg_value_loss:.4f} | "
            f"Reward: {avg_reward:.4f} | "
            f"Entropy: {avg_entropy:.4f}"
        )
        plot_training(reward_history, entropy_history, scores_history, epoch)

    return reward_history, entropy_history, scores_history
