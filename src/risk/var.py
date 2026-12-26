import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import gaussian_kde, norm


def validate_returns(
    returns: pd.Series,
    confidence: float,
) -> np.ndarray:
    """Validate risk model inputs."""
    values = returns.to_numpy(dtype=float)

    if len(values) < 2:
        raise ValueError("At least two returns are required")

    if not np.isfinite(values).all():
        raise ValueError("Returns must be finite")

    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between zero and one")

    return values


def historical_var(
    returns: pd.Series,
    confidence: float = 0.99,
) -> float:
    """Estimate one-period historical VaR."""
    values = validate_returns(returns, confidence)

    return float(-np.quantile(values, 1 - confidence))


def parametric_var(
    returns: pd.Series,
    confidence: float = 0.99,
) -> float:
    """Estimate one-period Gaussian VaR."""
    values = validate_returns(returns, confidence)

    mu = values.mean()
    sigma = values.std(ddof=1)

    return float(-mu + sigma * norm.ppf(confidence))


def kde_var(
    returns: pd.Series,
    confidence: float = 0.99,
    bandwidth: float | None = None,
) -> float:
    """Estimate VaR using Gaussian kernel density estimation."""
    values = validate_returns(returns, confidence)

    if bandwidth is not None and bandwidth <= 0:
        raise ValueError("Bandwidth must be positive")

    sigma = values.std(ddof=1)

    if sigma == 0:
        return float(-values[0])

    factor = bandwidth / sigma if bandwidth is not None else None

    kde = gaussian_kde(values, bw_method=factor)
    kernel_sigma = float(np.sqrt(kde.covariance[0, 0]))

    target = 1 - confidence
    padding = kernel_sigma * max(10.0, abs(norm.ppf(target)) + 2.0)

    lower = values.min() - padding
    upper = values.max() + padding

    def objective(x: float) -> float:
        return kde.integrate_box_1d(-np.inf, x) - target

    quantile = brentq(objective, lower, upper)

    return float(-quantile)


def monte_carlo_var(
    returns: pd.Series,
    confidence: float = 0.99,
    simulations: int = 100_000,
    horizon: int = 1,
    seed: int = 42,
) -> float:
    """Estimate VaR using simulated GBM returns."""
    values = validate_returns(returns, confidence)

    if simulations < 1000 or horizon < 1:
        raise ValueError("Invalid simulation parameters")

    if (values <= -1).any():
        raise ValueError("GBM requires returns above -100%")

    log_returns = np.log1p(values)

    log_drift = log_returns.mean()
    sigma = log_returns.std(ddof=1)

    rng = np.random.default_rng(seed)
    z = rng.standard_normal(simulations)

    simulated_returns = np.expm1(log_drift * horizon + sigma * np.sqrt(horizon) * z)

    return float(-np.quantile(simulated_returns, 1 - confidence))
