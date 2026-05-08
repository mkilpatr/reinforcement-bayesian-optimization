import torch
import torch.nn.functional as F

'''
Some different reward styles, each producing a different PPO agent.
Below are examples of reward functions that will produce different trading  strategies and portfolio styles. 
'''

# Helper functions:

def stable_vol(y, eps=1e-6):
    #  L2 norm as a smooth volatility proxy:
    return torch.sqrt((y**2).mean() + eps)

def turnover_penalty(w, prev_w, scale=0.001):
    return scale * torch.sum(torch.abs(w - prev_w))

def concentration_penalty(w, scale=0.001):
    return scale * torch.sum(w**2)
    
# This function reduces variance, smooths gradients, and avoids reward explosions — all of which PPO is sensitive to.
    
def ewma_vol(r, alpha=0.94, eps=1e-6):
    """
     EWMA volatility 
    If r is a scalar, returns sqrt(r^2) with smoothing.
    This  keeps the reward stable.
    """
    # r is a scalar return:
    r2 = r * r

    # EWMA  for scalar input:
    var = (1 - alpha) * r2 + alpha * r2

    return torch.sqrt(torch.clamp(var, min=eps))

# 1) Pure long‑only Sharpe reward


# Behavior:Produces a trend‑following, long‑biased agent.

def stable_downside_vol(r, eps=1e-6):
    downside = torch.clamp(-r, min=0.0)
    var = (downside * downside).mean()
    return torch.sqrt(torch.clamp(var, min=eps))

def reward_long_sharpe(
    w, y, scores, prev_w,
    cost=0.001,
    conc_penalty=0.1,
    target_vol=0.02,
    **kwargs
):
    # Portfolio return:
    port_ret = (w * y).sum()

    # Volatility :
    vol = stable_vol(port_ret)

    # Sharpe-like:
    sharpe_like = torch.tanh(port_ret / (vol + 1e-6))
    #sharpe_like = port_ret / (vol + 1e-6)

    # Downside volatility :
    downside = stable_downside_vol(port_ret)
    sortino_like = torch.tanh(port_ret / (downside + 1e-6))

    # Risk targeting:
    vol_penalty = 0.05 * torch.abs(vol - target_vol)

    # Turnover:
    pen_turnover = cost * torch.nn.functional.smooth_l1_loss(w, prev_w)

    # Concentration:
    conc_raw = (w**2).sum()
    pen_conc = conc_penalty * torch.relu(conc_raw - 0.15)

    # Long-only encouragement:
    long_only_penalty = 0.001 * torch.relu(-w).sum()

    # Stability penalty:
    pen_stability = 0.001 * (w - prev_w).pow(2).sum()

    reward = (
        1 * sharpe_like +
        1* sortino_like -
        vol_penalty -
        pen_turnover -
        pen_conc -
        long_only_penalty -
        pen_stability
    )

    return reward

# 2) Pure short‑only reward


# Behavior: Produces a mean‑reversion, short‑biased agent.

def reward_short_only(w, y, scores, prev_w, cost, conc_penalty, **kwargs):
    # Smooth short-only weights:
    short_w = -torch.softmax(-scores, dim=0)

    # Portfolio return:
    ret = (short_w * y).sum()

    # Smooth volatility:
    vol = stable_vol(y)

    # Sharpe-like reward:
    sharpe_like = ret /( vol+1e-6)

    # Penalties:
    pen_turnover = turnover_penalty(short_w, prev_w, scale=cost)
    pen_conc = concentration_penalty(short_w, scale=conc_penalty)
    reward=sharpe_like - pen_turnover - pen_conc

    return reward

# 3) Market‑neutral spread reward

# Behavior: Produces a cross‑sectional long/short spread trader.
def reward_spread(
    w, y, scores, prev_w, cost, conc_penalty,
    temp=0.1, conc_thresh=0.20, **kwargs
):
    N = len(scores)

    # Rank stocks:
    ranks = torch.argsort(scores)
    k = int(0.3 * N)  # example: top/bottom 30%
    long_idx = ranks[-k:]
    short_idx = ranks[:k]

    # Softmax weights:
    long_scores = scores[long_idx] / temp
    short_scores = -scores[short_idx] / temp

    long_w = torch.zeros_like(scores)
    short_w = torch.zeros_like(scores)

    long_w[long_idx] = torch.softmax(long_scores, dim=0)
    short_w[short_idx] = -torch.softmax(short_scores, dim=0)

    # Normalize each leg:
    long_w /= long_w.abs().sum() + 1e-6
    short_w /= short_w.abs().sum() + 1e-6

    # Spread portfolio:
    w_spread = long_w + short_w
    w_spread -= w_spread.mean()  # enforce neutrality

    # Portfolio return and volatility:
    port_ret = (w_spread * y).sum()
    port_vol = stable_vol(port_ret)

    # Sharpe-like reward:
    
    sharpe_like = port_ret / (port_vol + 1e-6)

    # Turnover penalty:
    pen_turnover = cost * ((w_spread - prev_w).abs().sum())

    # Concentration penalty:
    conc_raw = (w_spread**2).sum()
    pen_conc = conc_penalty * torch.relu(conc_raw - conc_thresh)

    # Entropy regularization:
    entropy = -(torch.softmax(scores, dim=0) * torch.log_softmax(scores, dim=0)).sum()
    pen_entropy = -0.05* entropy

    # Final reward:
    reward = sharpe_like - pen_turnover - pen_conc + pen_entropy
    return reward

def soft_rank(x, temp=0.5):
    diff = x.unsqueeze(0) - x.unsqueeze(1)
    P = torch.softmax(-diff / temp, dim=1)
    return P.sum(dim=1)
    
def reward_rank_ic(w, y, scores, prev_w, cost, conc_penalty, k=10.0, eps=1e-6, **kwargs):
    #  Soft ranks :
    ranks = soft_rank(scores)
    ranks_centered = ranks - ranks.mean()

    #  Centered returns:
    y_centered = y - y.mean()

    # Smooth rank IC :
    ic = torch.sum(ranks_centered * y_centered) / (
        torch.sqrt(torch.sum(ranks_centered**2)) *
        torch.sqrt(torch.sum(y_centered**2)) + eps
    )

    #  Portfolio alpha :
    portfolio_alpha = (w * y).sum()

    #  Raw signal reward:
    reward_signal = portfolio_alpha * torch.tanh(ic)

    #  Penalties :
    pen_turnover = turnover_penalty(w, prev_w, scale=cost)
    pen_conc = concentration_penalty(w, scale=conc_penalty)

    raw_reward = reward_signal - pen_turnover - pen_conc

    # Signed reward :
    #signed_reward = raw_reward * torch.tanh(ic)

    #  Final reward :
    # reward = torch.tanh(k * raw_reward)
    reward = k * raw_reward

    return reward

# 5) Volatility‑targeted reward:

# Behavior: Produces a risk‑parity‑like agent.

def reward_vol_target(
    w, y, scores, prev_w, cost, conc_penalty,
    target_vol=0.02, ewma_alpha=0.94, eps=1e-6, **kwargs
):
    # Portfolio return:
    port_ret = (w * y).sum()
    ret = torch.tanh(port_ret)

    # Volatility: EWMA of portfolio returns
    vol = ewma_vol(port_ret, alpha=ewma_alpha)

    # Soft volatility penalty:
    target_vol_t = torch.tensor(target_vol, device=vol.device)
    vol_penalty = torch.nn.functional.smooth_l1_loss(vol, target_vol_t)

    # Turnover penalty:
    turnover = torch.nn.functional.smooth_l1_loss(w, prev_w)

    # Concentration penalty (only above threshold):
    conc_raw = (w**2).sum()
    conc = torch.relu(conc_raw - 0.15)

    reward = ret - vol_penalty - cost * turnover - conc_penalty * conc
    return reward
# 6) Cross‑Sectional Alpha Reward

# Reward the agent for ranking assets correctly within the cross‑section.

def reward_cross_sectional_alpha(
    w, y, scores, prev_w, cost, conc_penalty,
    eps=1e-6, tau=0.1, k=1.0, **kwargs
):
    #  Soft ranking :
    def soft_rank(x, tau):
        scale = x.std().clamp_min(1e-6)
        diff = (x.unsqueeze(-1) - x.unsqueeze(0)) / (tau * scale)
        P = torch.sigmoid(-diff)
        return P.sum(dim=-1)

    score_rank = soft_rank(scores, tau)
    y_rank = soft_rank(y, tau)

    score_norm = (score_rank - score_rank.mean()) / (score_rank.std() + eps)
    y_norm = (y_rank - y_rank.mean()) / (y_rank.std() + eps)

    rank_alignment = (score_norm * y_norm).mean()
    ic = torch.corrcoef(torch.stack([scores, y]))[0, 1]

    pnl = (w * y).sum()
    turnover = torch.abs(w - prev_w).sum()
    entropy = -(w * torch.log(w + eps)).sum()

    signal_term = 0.5 * rank_alignment + 0.5* ic
    portfolio_term = pnl + conc_penalty * entropy - 1* cost * turnover

    raw_reward = 0.5 * portfolio_term + 0.5 * signal_term

    # Alternating sign :
    sign_driver = torch.sign(ic + 1e-6)

    #reward = torch.tanh(k * raw_reward * sign_driver)
    reward = k * raw_reward * sign_driver

    return reward
# 7) Kelly‑like Reward (Growth‑Optimal)

# A more aggressive version of Sharpe.

def reward_kelly(
    w, y, cov, prev_w,
    cost=0.001,
    conc_penalty=0.01,
    alpha_kelly=1.0
):
    # Portfolio return :
    ret = (w * y).sum()

    # Portfolio variance (correct Kelly denominator):
    port_var = w @ cov @ w + 1e-6

    #  Stabilized Kelly ratio :
    kelly = ret / torch.sqrt(port_var)

    #  Smooth turnover penalty :
    turnover = torch.norm(w - prev_w, p=2)

    #  Concentration penalty (normalized HHI):
    conc = (w.pow(2)).sum() / (w.sum().pow(2) + 1e-6)
    reward= (
    alpha_kelly * kelly
    - cost * turnover
    - conc_penalty * conc
    )

    return reward


# 8) Regime‑Switching Reward (State‑Dependent):
'''
Behavior: Learns different policies in different volatility regimes. This agent learns contextual behavior, not a single universal policy.
This  optimizes conditional behavior. 
'''
def reward_regime_switch(
    w, y, vol_state_value, prev_w,
    alpha_risk=0.1,
    alpha_turnover=0.1,
    alpha_exposure=0.1
):
    """
    w: current weights (tensor)
    y: asset returns (tensor)
    vol_state_value: continuous volatility signal in [0,1]
                     0 = low vol, 1 = high vol
    prev_w: previous weights
    """

    # Portfolio return :
    port_ret = (w * y).sum()

    # Smooth regime probability :
    # vol_state_value is continuous, e.g. normalized realized vol
    high_vol_prob = torch.clamp(vol_state_value, 0.0, 1.0)

    # Risk proxy: variance-like:
    risk = port_ret**2

    # Low-vol regime: reward raw returns 
    reward_low = port_ret

    #  High-vol regime: reward risk-adjusted returns :
    reward_high = port_ret - alpha_risk * risk

    # Smooth blend :
    reward = (1 - high_vol_prob) * reward_low + high_vol_prob * reward_high

    #  Exposure adjustment reward :
    # Encourage reducing exposure in high vol
    exposure = w.abs().mean()
    reward -= alpha_exposure * high_vol_prob * exposure

    # Turnover penalty :
    turnover = torch.abs(w - prev_w).mean()
    reward -= alpha_turnover * turnover

    return reward

# 9) Execution‑aware reward (Market impact minimization):
'''
Behavior: Learns to trade in a way that minimizes slippage. This agent learns how to trade, not what to trade. This  optimizes execution quality, not alpha.

'''

def reward_execution(
    w, y, spreads, prev_w,
    liquidity=None,
    impact_coeff=0.1,
    spread_coeff=0.1,
    turnover_coeff=0.001,
    **kwargs
):
    #  Portfolio return :
    port_ret = (w * y).sum()

    # Trade vector:
    trade = w - prev_w
    abs_trade = torch.abs(trade)

    #  Spread cost (linear) :
    spread_cost = (abs_trade * spreads).sum()

    #  Market impact (nonlinear) :
    if liquidity is None:
        # fallback: square-root impact without liquidity
        impact = torch.sqrt(abs_trade + 1e-6).sum()
    else:
        # liquidity-aware impact:
        impact = torch.sqrt(abs_trade / (liquidity + 1e-6)).sum()

    #  Smooth turnover penalty (L2) :
    turnover = torch.norm(trade, p=2)

    #  Final reward :
    return (
        port_ret
        - spread_coeff * spread_cost
        - impact_coeff * impact
        - turnover_coeff * turnover
    )

# 10) Temporal‑Consistency Reward (Smooth PnL Path)
'''
Behavior: Learns to produce stable, low‑variance time‑series PnL. This agent learns to avoid volatility clustering and produce smooth equity curves. This  optimizes path smoothness, not instantaneous return.
'''

def reward_smooth_pnl(
    w, y, prev_pnl, prev_w,
    alpha_smooth=0.5,
    alpha_turnover=0.01
):
    #  PnL :
    pnl = (w * y).sum()

    #  Smoothness reward: high when pnl ≈ prev_pnl :
    # Convert difference into a similarity score in [0, 1]
    diff = torch.abs(pnl - prev_pnl)
    smoothness = torch.exp(-diff)   # 1 when diff=0, decays smoothly

    #  Turnover penalty (smooth L2):
    turnover = torch.norm(w - prev_w, p=2)

    #  Final reward 
    reward= pnl + alpha_smooth * smoothness - alpha_turnover * turnover
    return reward

# 11) Drawdown‑controlled reward (Pathdependent risk control)
'''
Behavior: Learns to avoid large equity‑curve drawdowns, even if it sacrifices returns. Sharpe rewards don’t care when losses occur. This one does.
This  optimizes path stability, not instantaneous PnL or volatility. Why it’s orthogonal:


'''
def reward_drawdown(w, y, prev_nav, prev_w, cost=0.001):
    pnl = (w * y).sum()
    nav = prev_nav + pnl

    # Drawdown = peak - current NAV
    peak = torch.max(prev_nav, nav)
    drawdown = (peak - nav).clamp_min(0)

    turnover = torch.abs(w - prev_w).sum()
    reward= pnl - 0.1 * drawdown - cost * turnover

    return reward

# 12) Liquidity weighted reward (Trade only liquid assets)
'''
Behavior: Learns to overweight liquid assets and avoid illiquid ones. This agent learns a market‑making / liquidity‑seeking style.
This optimizes market microstructure, not returns.

'''
def reward_liquidity(w, y, liquidity, prev_w, cost=0.001):
    
    # Portfolio return (scalar):
    pnl = (w * y).sum()

    # Normalize liquidity to [0,1]:
    liq_norm = liquidity / (liquidity.max() + 1e-6)

    # Reward holding liquid assets:
    liq_score = (w * liq_norm).sum()

    # Turnover penalty:
    turnover = torch.abs(w - prev_w).sum()

    # Liquidity-adjusted trading cost (illiquid assets cost more):
    liq_cost = (torch.abs(w - prev_w) * (1 - liq_norm)).sum()

    reward = (
        pnl
        + 0.1 * liq_score
        - cost * turnover
        - 0.01 * liq_cost
    )

    return reward

# 13) Factor‑Neutral Reward (Neutralize Beta, Size, Value, etc.)
'''
Behavior: Learns to generate alpha orthogonal to known risk factors.This agent learns to avoid beta, value, momentum, etc., and produce pure alpha.
This  optimizes pure idiosyncratic alpha.

'''
def reward_factor_neutral(
    w, y, factor_loadings, prev_w,
    cost=0.001,
    alpha_factor=0.5,
    alpha_turnover=0.5
):
    #  PnL :
    pnl = (w * y).sum()

    #  Factor exposures :
    # exposures: (F,)
    exposures = (w.unsqueeze(1) * factor_loadings).sum(dim=0)

    #  Normalize exposures (scale-invariant) :
    exp_norm = exposures / (exposures.abs().mean() + 1e-6)

    #  Penalize factor exposure (L2) :
    factor_penalty = (exp_norm.pow(2)).mean()

    #  Smooth turnover penalty (L2) :
    turnover = torch.norm(w - prev_w, p=2)

    # Final reward :
    reward=  (
    pnl
    - alpha_factor * factor_penalty
    - alpha_turnover * turnover
    )
    return  reward

# 14)  Turnoverminimizingreward (Ultra‑low‑frequency trading)
'''
Behavior: Learns to trade extremely infrequently. This agent behaves like a long‑term allocator, not a trader.
This optimizes holding stability, not alpha. Why it’s orthogonal:

'''
def reward_low_turnover(
    w, y, prev_w,
    turnover_target=0.05,
    turnover_strength=2.0
):
    # Portfolio PnL
    pnl = (w * y).sum()

    # Mean absolute turnover:
    turnover = torch.abs(w - prev_w).mean()

    # Excess turnover (ReLU ensures no penalty below target):
    excess = F.relu(turnover - turnover_target)

    # Smooth penalty using softplus :
    turnover_penalty = F.softplus(excess)

    # Final reward:
    reward = pnl - turnover_strength * turnover_penalty
    return reward

# 15) Entropy‑regularized risk‑paritization (Structure‑driven)
'''
Behavior: Learns to equalize marginal risk contributions while maximizing entropy. This agent learns a risk‑parity + diversification hybrid, not a return‑maximizer.
This optimizes risk distribution, not alpha or ranking. Why it’s orthogonal:

'''
def reward_risk_parity_entropy(
    w, y, cov, prev_w, cost=0.001, 
    alpha_entropy=0.1, 
    alpha_rp=0.1,
    alpha_turnover=0.1,
    alpha_vol=0.0
):
    # PnL:
    pnl = (w * y).sum()

    #  Risk Parity :
    risk = cov @ w
    mrc = w * risk
    mrc_norm = mrc / (mrc.sum() + 1e-6)
    target = torch.full_like(mrc_norm, 1.0 / len(w))
    risk_parity_penalty = (mrc_norm - target).pow(2).sum()

    #  Entropy (normalized) :
    eps = 1e-8
    entropy = -(w * torch.log(w + eps)).sum()
    entropy = entropy / torch.log(torch.tensor(len(w), dtype=w.dtype))

    #  Turnover :
    turnover = torch.norm(w - prev_w, p=2)

    #  Optional volatility penalty :
    portfolio_var = w @ cov @ w
    vol_penalty = portfolio_var
    reward=(
    pnl
    + alpha_entropy * entropy
    - alpha_rp * risk_parity_penalty
    - alpha_turnover * turnover
    - alpha_vol * vol_penalty
    )

    return reward