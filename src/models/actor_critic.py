"""Actor–critic policy for portfolio PPO."""

import torch
import torch.nn as nn


class ActorCritic(nn.Module):
    def __init__(
        self,
        n_assets,
        f_ticker,
        f_macro,
        f_latent,
        reward_dim,
        hidden=128,
        dropout_p=0.1,
        init_log_std=-0.5,
    ):
        super().__init__()

        self.n_assets = n_assets
        self.f_ticker = f_ticker
        self.f_macro = f_macro
        self.f_latent = f_latent
        self.reward_dim = reward_dim

        self.ticker_encoder = nn.Sequential(
            nn.Linear(f_ticker, hidden),
            nn.ReLU(),
            nn.Dropout(dropout_p),
        )

        self.macro_encoder = nn.Sequential(
            nn.Linear(f_macro, hidden),
            nn.ReLU(),
            nn.Dropout(dropout_p),
        )

        self.latent_encoder = nn.Sequential(
            nn.Linear(f_latent, hidden),
            nn.ReLU(),
            nn.Dropout(dropout_p),
        )

        self.actor_head = nn.Linear(hidden, 1)

        critic_input_dim = (
            n_assets * hidden + hidden + hidden + reward_dim
        )

        self.critic_net = nn.Sequential(
            nn.Linear(critic_input_dim, hidden),
            nn.ReLU(),
            nn.Dropout(dropout_p),
            nn.Linear(hidden, 1),
        )

        self.log_std = nn.Parameter(torch.full((n_assets,), init_log_std))

    def forward(self, ticker_tensor, macro_tensor, latent_tensor, reward_id):
        batch = ticker_tensor.size(0)

        x_ticker = self.ticker_encoder(ticker_tensor)
        mean = self.actor_head(x_ticker).squeeze(-1)

        std = torch.exp(self.log_std).unsqueeze(0).expand(batch, self.n_assets)
        dist = torch.distributions.Normal(mean, std)
        z = dist.rsample()

        x_macro = self.macro_encoder(macro_tensor)
        x_latent = self.latent_encoder(latent_tensor)

        critic_in = torch.cat(
            [x_ticker.reshape(batch, -1), x_macro, x_latent, reward_id],
            dim=-1,
        )

        value = self.critic_net(critic_in).squeeze(-1)

        return z, value, dist

    def log_prob(self, dist, z):
        return dist.log_prob(z).sum(dim=-1)

    def entropy(self, dist):
        return dist.entropy().sum(dim=-1)
