import numpy as np
import pandas as pd


def validate_weights(
    returns: pd.DataFrame,
    weights: pd.Series,
) -> pd.Series:
    """Validate and align portfolio weights."""
    if returns.empty:
        raise ValueError("Empty returns")

    if not returns.columns.is_unique or not weights.index.is_unique:
        raise ValueError("Duplicate asset identifiers")

    if set(returns.columns) != set(weights.index):
        raise ValueError("Weights must match portfolio assets")

    if not np.isfinite(weights.to_numpy(dtype=float)).all():
        raise ValueError("Weights must be finite")

    if not np.isfinite(returns.to_numpy(dtype=float)).all():
        raise ValueError("Returns must be finite")

    if not np.isclose(weights.sum(), 1.0):
        raise ValueError("Weights must sum to one")

    return weights.reindex(returns.columns)


def portfolio_returns(
    returns: pd.DataFrame,
    weights: pd.Series,
) -> pd.Series:
    """Compute constant-weight portfolio returns."""
    weights = validate_weights(returns, weights)
    return returns @ weights


def covariance_matrix(
    returns: pd.DataFrame,
    periods: int = 252,
) -> pd.DataFrame:
    """Compute annualized covariance matrix."""
    if periods <= 0:
        raise ValueError("Invalid frequency")

    return returns.cov() * periods


def correlation_matrix(
    returns: pd.DataFrame,
) -> pd.DataFrame:
    """Compute asset correlation matrix."""
    return returns.corr()


def portfolio_volatility(
    returns: pd.DataFrame,
    weights: pd.Series,
    periods: int = 252,
) -> float:
    """Compute annualized portfolio volatility."""
    weights = validate_weights(returns, weights)
    covariance = covariance_matrix(returns, periods)

    w = weights.to_numpy()
    variance = float(w @ covariance.to_numpy() @ w)

    return float(np.sqrt(max(variance, 0.0)))
