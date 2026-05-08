"""PPO clipped surrogate loss and minibatch updates."""

import torch


def ppo_minibatch_updates(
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
):
    """Run several epochs of PPO updates over shuffled rollout data."""
    policy_losses = []
    value_losses = []
    entropies = []

    for _ in range(policy_epochs):
        perm = torch.randperm(rollout_steps, device=device)
        for start in range(0, rollout_steps, minibatch_size):
            mb = perm[start : start + minibatch_size]
            if mb.numel() == 0:
                continue

            z_old_mb = act_buf[mb]
            logp_old_mb = logp_buf[mb]
            adv_mb = advantages[mb]
            ret_mb = returns[mb]
            val_old_mb = val_buf[mb]

            z_new, value_new, dist_new = policy(
                ticker_buf[mb],
                macro_buf[mb],
                latent_buf[mb],
                rid_buf[mb],
            )
            scores_new = torch.tanh(z_new)

            logp_z_new = dist_new.log_prob(z_new).sum(dim=-1)
            logp_new = logp_z_new - torch.log(1 - scores_new.pow(2) + 1e-6).sum(dim=-1)

            ratio = torch.exp(logp_new - logp_old_mb)

            surr1 = ratio * adv_mb
            surr2 = torch.clamp(ratio, 1 - clip_eps, 1 + clip_eps) * adv_mb
            policy_loss = -torch.min(surr1, surr2).mean()

            value_squeezed = value_new.squeeze()
            value_clipped = val_old_mb + (value_squeezed - val_old_mb).clamp(-0.2, 0.2)
            value_loss = torch.max(
                (value_squeezed - ret_mb) ** 2,
                (value_clipped - ret_mb) ** 2,
            ).mean()

            entropy_mb = dist_new.entropy().sum(dim=-1).mean()

            policy_losses.append(policy_loss.item())
            value_losses.append(value_loss.item())
            entropies.append(entropy_mb.item())

            loss = policy_loss + value_coef * value_loss - entropy_coef * entropy_mb

            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(policy.parameters(), max_grad_norm)
            optimizer.step()

    return policy_losses, value_losses, entropies
