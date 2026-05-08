"""Roll out a trained policy on an environment."""

import torch


def evaluate_policy(env, policy, device="cpu"):
    """Run one full episode; collect rewards, scores, preds, and weights."""
    obs_dict = env.reset()

    ticker = obs_dict["ticker"].to(device)
    macro = obs_dict["macro"].to(device)
    latent = obs_dict["latent"].to(device)
    rid = obs_dict["reward_id"].to(device)

    rewards = []
    scores_over_time = []
    preds_over_time = []
    weights_over_time = []

    done = False
    while not done:
        with torch.no_grad():
            z, _value, _dist = policy(
                ticker.unsqueeze(0),
                macro.unsqueeze(0),
                latent.unsqueeze(0),
                rid.unsqueeze(0),
            )

        scores = torch.tanh(z.squeeze(0))
        next_obs_dict, reward, done, info = env.step(scores.detach().cpu())
        rewards.append(reward)

        if "scores" not in info or "pred" not in info or "weights" not in info:
            raise ValueError("env.step() must return 'scores', 'pred', and 'weights'")

        scores_over_time.append(info["scores"].detach().cpu().numpy().copy())
        preds_over_time.append(info["pred"].detach().cpu().numpy().copy())
        weights_over_time.append(info["weights"].detach().cpu().numpy().copy())

        if not done:
            ticker = next_obs_dict["ticker"].to(device)
            macro = next_obs_dict["macro"].to(device)
            latent = next_obs_dict["latent"].to(device)
            rid = next_obs_dict["reward_id"].to(device)

    return rewards, scores_over_time, preds_over_time, weights_over_time


def scores_to_weights(scores):
    """Map raw scores to a softmax portfolio weight vector."""
    scores_t = torch.tensor(scores, dtype=torch.float32)
    return torch.softmax(scores_t, dim=0)
