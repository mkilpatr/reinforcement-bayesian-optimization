"""Maps reward names (aligned with REWARD_IDS) to reward callables."""

from src.training import rewards as reward_functions

REWARD_FUNCTIONS = {
    "sharpe": reward_functions.reward_long_sharpe,
    "short_only": reward_functions.reward_short_only,
    "spread": reward_functions.reward_spread,
    "rank_ic": reward_functions.reward_rank_ic,
    "vol_target": reward_functions.reward_vol_target,
    " cross sectional": reward_functions.reward_cross_sectional_alpha,
    "kelly": reward_functions.reward_kelly,
    "regime_switch": reward_functions.reward_regime_switch,
    "execution": reward_functions.reward_execution,
    "smooth_pnl": reward_functions.reward_smooth_pnl,
    "drawdown": reward_functions.reward_drawdown,
    "liquidity": reward_functions.reward_liquidity,
    "factor_neutral": reward_functions.reward_factor_neutral,
    "low_turnover": reward_functions.reward_low_turnover,
    "risk_parity_entropy": reward_functions.reward_risk_parity_entropy,
}
