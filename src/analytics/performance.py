import numpy as np
import pandas as pd

from src.analytics.returns import validate_prices


def sharpe_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.0,
    periods: int = 252,
) -> float:
    """Compute annualized Sharpe ratio."""
    if len(returns) < 2 or periods <= 0:
        return float("nan")

    excess = returns - risk_free_rate / periods
    volatility = excess.std(ddof=1)

    if volatility == 0:
        return float("nan")

    return float(excess.mean() / volatility * np.sqrt(periods))


def sortino_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.0,
    periods: int = 252,
) -> float:
    """Compute annualized Sortino ratio."""
    if returns.empty or periods <= 0:
        return float("nan")

    excess = returns - risk_free_rate / periods
    downside = np.minimum(excess, 0)
    downside_deviation = np.sqrt(np.mean(downside**2))

    if downside_deviation == 0:
        return float("nan")

    return float(excess.mean() / downside_deviation * np.sqrt(periods))


def drawdown(prices: pd.Series) -> pd.Series:
    """Compute drawdown relative to historical peak."""
    validate_prices(prices)
    return prices / prices.cummax() - 1


def max_drawdown(prices: pd.Series) -> float:
    """Return maximum drawdown as a negative decimal."""
    return float(drawdown(prices).min())
