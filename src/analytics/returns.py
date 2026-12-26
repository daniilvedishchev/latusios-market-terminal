import numpy as np
import pandas as pd


def validate_prices(prices: pd.Series) -> None:
    """Validate a positive, ordered price series."""
    if len(prices) < 2:
        raise ValueError("At least two prices are required")

    if not np.isfinite(prices.to_numpy(dtype=float)).all():
        raise ValueError("Prices must be finite")

    if (prices <= 0).any():
        raise ValueError("Prices must be positive")

    if prices.index.has_duplicates:
        raise ValueError("Duplicate observations")

    if not prices.index.is_monotonic_increasing:
        raise ValueError("Prices must be sorted")


def simple_returns(prices: pd.Series) -> pd.Series:
    """Compute simple returns."""
    validate_prices(prices)
    return prices.pct_change(fill_method=None).dropna()


def log_returns(prices: pd.Series) -> pd.Series:
    """Compute continuously compounded returns."""
    validate_prices(prices)
    return np.log(prices).diff().dropna()


def cumulative_returns(returns: pd.Series) -> pd.Series:
    """Compute compounded cumulative returns."""
    return (1 + returns).cumprod() - 1


def annualized_return(
    returns: pd.Series,
    periods: int = 252,
) -> float:
    """Compute geometric annualized return."""
    if returns.empty or periods <= 0:
        raise ValueError("Invalid returns or frequency")

    if not np.isfinite(returns.to_numpy(dtype=float)).all():
        raise ValueError("Returns must be finite")

    if (returns <= -1).any():
        raise ValueError("Returns must exceed -100%")

    return float(np.expm1(np.log1p(returns).mean() * periods))
