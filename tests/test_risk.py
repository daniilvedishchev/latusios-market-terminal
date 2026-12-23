import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm

from src.risk.backtesting import (
    christoffersen_test,
    kupiec_test,
    rolling_backtest,
)
from src.risk.expected_shortfall import (
    historical_es,
    parametric_es,
)
from src.risk.var import (
    historical_var,
    kde_var,
    monte_carlo_var,
    parametric_var,
)


@pytest.fixture
def returns():
    rng = np.random.default_rng(42)
    return pd.Series(rng.normal(0.0002, 0.015, 1000))


def test_historical_var(returns):
    expected = -np.quantile(returns, 0.01)

    assert historical_var(returns) == pytest.approx(expected)


def test_parametric_var(returns):
    expected = -returns.mean() + returns.std() * norm.ppf(0.99)

    assert parametric_var(returns) == pytest.approx(expected)


def test_kde_var(returns):
    assert kde_var(returns) > 0


def test_kde_bandwidth(returns):
    assert kde_var(returns, bandwidth=0.003) > 0


def test_monte_carlo_reproducibility(returns):
    first = monte_carlo_var(returns, seed=42)
    second = monte_carlo_var(returns, seed=42)

    assert first == second


def test_monte_carlo_gaussian_limit(returns):
    result = monte_carlo_var(returns)

    assert result == pytest.approx(parametric_var(returns), abs=0.003)


def test_historical_es(returns):
    assert historical_es(returns) >= historical_var(returns)


def test_parametric_es(returns):
    assert parametric_es(returns) >= parametric_var(returns)


def test_invalid_confidence(returns):
    with pytest.raises(ValueError):
        historical_var(returns, confidence=1.5)


def test_constant_returns():
    values = pd.Series([-0.01] * 100)

    assert kde_var(values) == pytest.approx(0.01)


def test_rolling_backtest(returns):
    result = rolling_backtest(returns, window=250)

    assert len(result) == 750
    assert list(result.columns) == ["loss", "var", "breach"]


def test_no_lookahead(returns):
    result = rolling_backtest(returns, window=250)

    expected = historical_var(returns.iloc[:250])

    assert result["var"].iloc[0] == pytest.approx(expected)


def test_kupiec():
    breaches = pd.Series([False] * 990 + [True] * 10)

    result = kupiec_test(breaches)

    assert result["observed_rate"] == pytest.approx(0.01)
    assert result["p_value"] == pytest.approx(1.0)


def test_christoffersen():
    breaches = pd.Series([0, 0, 1, 0, 0, 1, 1, 0])

    result = christoffersen_test(breaches)

    assert 0 <= result["p_value"] <= 1
