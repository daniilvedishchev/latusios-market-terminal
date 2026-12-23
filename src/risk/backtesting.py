from collections.abc import Callable

import numpy as np
import pandas as pd
from scipy.special import xlogy
from scipy.stats import chi2

from src.risk.var import historical_var, validate_returns


def rolling_backtest(
    returns: pd.Series,
    window: int = 250,
    confidence: float = 0.99,
    model: Callable = historical_var,
) -> pd.DataFrame:
    """Backtest one-period VaR without look-ahead bias."""
    validate_returns(returns, confidence)

    if window < 2 or len(returns) <= window:
        raise ValueError("Insufficient observations")

    if not returns.index.is_unique:
        raise ValueError("Duplicate observations")

    if not returns.index.is_monotonic_increasing:
        raise ValueError("Returns must be sorted")

    forecasts = [
        model(
            returns.iloc[i - window : i],
            confidence=confidence,
        )
        for i in range(window, len(returns))
    ]

    result = pd.DataFrame(
        {
            "loss": -returns.iloc[window:],
            "var": forecasts,
        },
        index=returns.index[window:],
    )

    result["breach"] = result["loss"] > result["var"]

    return result


def _log_likelihood(
    failures: int,
    successes: int,
    probability: float,
) -> float:
    return float(xlogy(successes, probability) + xlogy(failures, 1 - probability))


def _validate_breaches(
    breaches: pd.Series,
) -> np.ndarray:
    if breaches.empty:
        raise ValueError("Empty backtest")

    if not breaches.isin([0, 1]).all():
        raise ValueError("Breaches must be binary")

    return breaches.to_numpy(dtype=int)


def kupiec_test(
    breaches: pd.Series,
    confidence: float = 0.99,
) -> dict[str, float]:
    """Test unconditional VaR coverage."""
    values = _validate_breaches(breaches)

    if not 0 < confidence < 1:
        raise ValueError("Invalid confidence")

    n = len(values)
    x = int(values.sum())

    expected = 1 - confidence
    observed = x / n

    null = _log_likelihood(n - x, x, expected)
    alternative = _log_likelihood(n - x, x, observed)

    statistic = max(0.0, 2 * (alternative - null))

    return {
        "statistic": statistic,
        "p_value": float(chi2.sf(statistic, df=1)),
        "observed_rate": observed,
        "expected_rate": expected,
        "breaches": float(x),
        "observations": float(n),
    }


def christoffersen_test(
    breaches: pd.Series,
) -> dict[str, float]:
    """Test independence of consecutive VaR breaches."""
    values = _validate_breaches(breaches)

    if len(values) < 2:
        raise ValueError("Insufficient observations")

    previous = values[:-1]
    current = values[1:]

    n00 = int(((previous == 0) & (current == 0)).sum())
    n01 = int(((previous == 0) & (current == 1)).sum())
    n10 = int(((previous == 1) & (current == 0)).sum())
    n11 = int(((previous == 1) & (current == 1)).sum())

    p = (n01 + n11) / (len(values) - 1)

    if n00 + n01 == 0 or n10 + n11 == 0:
        return {
            "statistic": float("nan"),
            "p_value": float("nan"),
        }

    p01 = n01 / (n00 + n01)
    p11 = n11 / (n10 + n11)

    null = _log_likelihood(n00 + n10, n01 + n11, p)

    alternative = _log_likelihood(n00, n01, p01) + _log_likelihood(n10, n11, p11)

    statistic = max(0.0, 2 * (alternative - null))

    return {
        "statistic": statistic,
        "p_value": float(chi2.sf(statistic, df=1)),
    }
