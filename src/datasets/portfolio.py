import inspect

import torch

from src.utils.helpers import REWARD_IDS


class PPOPortfolioEnv:
    def __init__(
        self,
        ticker_tensor,      # (T, N, F_ticker)
        macro_tensor,       # (T, M)
        latent_tensor,      # (T, L)
        future_ret,         # (T, N)
        reward_fn,
        reward_name,
        device="cpu",
        cost=0.001,
        conc_penalty=0.1,
        exposure_penalty=0.1,
        prev_var=1e-3,
       
    ):
        self.ticker_tensor = ticker_tensor.to(device)
        self.macro_tensor  = macro_tensor.to(device)
        self.latent_tensor = latent_tensor.to(device)
        self.future_ret    = future_ret.to(device)

        self.reward_fn = reward_fn
        self.device = device

        self.T, self.N, self.F_ticker = ticker_tensor.shape
        self.M = macro_tensor.shape[1]
        self.L = latent_tensor.shape[1]

        assert self.future_ret.shape == (self.T, self.N)

        # penalties:
        self.cost = cost
        self.conc_penalty = conc_penalty
        self.exposure_penalty = exposure_penalty

        # state trackers:
        self.ret_history = []
        self.vol_threshold = 0.02
        self.spreads = 0.001 * torch.ones(self.N, device=device)
        self.prev_pnl = torch.tensor(0.0, device=device)
        self.liquidity = 1.0 / (self.spreads + 1e-6)

        # reward conditioning:
        reward_name = reward_name.lower()
        self.reward_name = reward_name
        self.reward_id = REWARD_IDS[reward_name]
        self.num_rewards = len(REWARD_IDS)

        # factor loadings :
        self.factor_loadings = self.macro_tensor[-1].repeat(self.N, 1)

        # covariance of returns:
        X = self.future_ret[:-1]
        X = X - X.mean(dim=0)
        self.cov = (X.T @ X) / (X.shape[0] - 1)

        self.reset()

   
    # Reset:
    
    def reset(self):
        self.t = 0
        self.prev_w = torch.zeros(self.N, device=self.device)
        self.prev_nav = torch.tensor(1.0, device=self.device)
        self.prev_max_nav = torch.tensor(1.0, device=self.device)
        self.weight_history = []
        self.prev_var = 1e-4

        return self._build_obs()

    
    # Build observation dict:
    
    def _build_obs(self):
        return {
            "ticker": self.ticker_tensor[self.t],     # (N, F_ticker)
            "macro":  self.macro_tensor[self.t],      # (M,)
            "latent": self.latent_tensor[self.t],     # (L,)
            "reward_id": torch.nn.functional.one_hot(
                torch.tensor(self.reward_id, device=self.device),
                num_classes=self.num_rewards
            ).float()
        }

    # Step:
    
    def step(self, action):
        scores = action.to(self.device)
        
        #  Portfolio weights :
        w = torch.softmax(scores, dim=0)
       
        #  Prediction signal (can be negative):
        pred = torch.tanh(scores)
                
        # single-period return:

        y = self.future_ret[self.t]
        port_ret = (w * y).sum()
        pnl = port_ret
        self.ret_history.append(port_ret.detach())

       
        #  Prediction reward:
        reward_pred = (pred * y).mean()
       
        
        #  Market volatility regime (not portfolio volatility) :
        
        if self.t < 20:
              vol_state = torch.tensor(0.0, device=self.device)   # low
        else:
              window = self.future_ret[self.t-20:self.t]          # (20, N)
              realized_vol = window.std(dim=0).mean()
              vol_state = torch.sigmoid(10 * (realized_vol - self.vol_threshold))

        # Build reward args :

        # reward args:
        args = {
            "w": w,
            "y": y,
            "scores": scores,
            "prev_w": self.prev_w,
            "cost": self.cost,
            "conc_penalty": self.conc_penalty,
            "exposure_penalty": self.exposure_penalty,
            "prev_nav": self.prev_nav,
            "prev_max_nav": self.prev_max_nav,
            
            "vol_state_value": vol_state,
            
            "spreads": self.spreads,
            "prev_pnl": self.prev_pnl,
            "liquidity": self.liquidity,
            "factor_loadings": self.factor_loadings,
            "cov": self.cov,
        }

        # filter args:
        sig = inspect.signature(self.reward_fn)
        filtered_args = {k: args[k] for k in sig.parameters if k in args}

        result = self.reward_fn(**filtered_args)
        if result is None:
            raise ValueError(f"Reward function {self.reward_fn.__name__} returned None")

        if isinstance(result, tuple):
            reward_port = result[0]
            if len(result) > 1:
                self.prev_nav = result[1]
            if len(result) > 2:
                self.prev_max_nav = result[2]
        else:
            reward_port = result

        reward = reward_pred + reward_port

        reward *= 10

        # update state:
        self.weight_history.append(w.detach().cpu().numpy())
        self.prev_w = w
        self.prev_pnl = port_ret

        self.t += 1
        done = self.t >= self.T - 1

        next_obs = self._build_obs() if not done else None
        return next_obs, reward, done, {"scores": scores, "weights": w, "pred": pred}