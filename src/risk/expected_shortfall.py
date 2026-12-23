import numpy as np
import pandas as pd
from scipy.stats import norm

from src.risk.var import validate_returns


def historical_es(
    returns: pd.Series,
    confidence: float = 0.99,
) -> float:
    """Estimate empirical Expected Shortfall."""
    values = validate_returns(returns, confidence)

    losses = np.sort(-values)[::-1]

    tail_size = (1 - confidence) * len(losses)
    whole = int(np.floor(tail_size))
    fraction = tail_size - whole

    tail_sum = losses[:whole].sum()

    if fraction > 0:
        tail_sum += fraction * losses[whole]

    return float(tail_sum / tail_size)


def parametric_es(
    returns: pd.Series,
    confidence: float = 0.99,
) -> float:
    """Estimate Gaussian Expected Shortfall."""
    values = validate_returns(returns, confidence)

    mu = values.mean()
    sigma = values.std(ddof=1)
    z = norm.ppf(confidence)

    return float(-mu + sigma * norm.pdf(z) / (1 - confidence))
