import numpy as np
import pandas as pd


def annualized_volatility(
    returns: pd.Series,
    periods: int = 252,
) -> float:
    """Compute annualized sample volatility."""
    if len(returns) < 2 or periods <= 0:
        raise ValueError("Invalid returns or frequency")

    if not np.isfinite(returns.to_numpy(dtype=float)).all():
        raise ValueError("Returns must be finite")

    return float(returns.std(ddof=1) * np.sqrt(periods))


def rolling_volatility(
    returns: pd.Series,
    window: int = 21,
    periods: int = 252,
) -> pd.Series:
    """Compute rolling annualized volatility."""
    if window < 2 or periods <= 0:
        raise ValueError("Invalid window or frequency")

    return returns.rolling(window).std(ddof=1) * np.sqrt(periods)
