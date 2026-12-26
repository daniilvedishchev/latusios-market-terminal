import numpy as np
import pandas as pd
import pytest

from src.analytics.performance import (
    drawdown,
    max_drawdown,
    sharpe_ratio,
)
from src.analytics.portfolio import (
    portfolio_returns,
    portfolio_volatility,
)
from src.analytics.returns import (
    annualized_return,
    cumulative_returns,
    log_returns,
    simple_returns,
)
from src.analytics.volatility import (
    annualized_volatility,
    rolling_volatility,
)


def test_simple_returns():
    prices = pd.Series([100.0, 110.0, 121.0])
    assert np.allclose(simple_returns(prices), [0.1, 0.1])


def test_log_returns():
    prices = pd.Series([100.0, 110.0])
    assert log_returns(prices).iloc[0] == pytest.approx(np.log(1.1))


def test_invalid_prices():
    with pytest.raises(ValueError):
        simple_returns(pd.Series([100.0, 0.0]))


def test_cumulative_returns():
    returns = pd.Series([0.1, 0.1])
    assert cumulative_returns(returns).iloc[-1] == pytest.approx(0.21)


def test_annualized_return():
    returns = pd.Series([0.1, 0.1])
    assert annualized_return(returns, periods=2) == pytest.approx(0.21)


def test_annualized_volatility():
    returns = pd.Series([0.01, -0.01, 0.02])
    expected = returns.std() * np.sqrt(252)
    assert annualized_volatility(returns) == pytest.approx(expected)


def test_rolling_volatility():
    returns = pd.Series([0.01, -0.01, 0.02])
    result = rolling_volatility(returns, window=2)
    assert np.isnan(result.iloc[0])
    assert result.iloc[1] > 0


def test_drawdown():
    prices = pd.Series([100.0, 120.0, 90.0, 150.0])
    assert (drawdown(prices) <= 0).all()
    assert max_drawdown(prices) == pytest.approx(-0.25)


def test_sharpe_ratio():
    returns = pd.Series([0.01, 0.02, -0.005])
    expected = returns.mean() / returns.std() * np.sqrt(252)
    assert sharpe_ratio(returns) == pytest.approx(expected)


def test_portfolio_returns():
    returns = pd.DataFrame(
        {
            "A": [0.01, 0.02],
            "B": [0.03, 0.04],
        }
    )
    weights = pd.Series({"A": 0.5, "B": 0.5})

    assert np.allclose(
        portfolio_returns(returns, weights),
        [0.02, 0.03],
    )


def test_portfolio_volatility():
    returns = pd.DataFrame(
        {
            "A": [0.01, -0.02, 0.03],
            "B": [0.02, 0.01, -0.01],
        }
    )
    weights = pd.Series({"A": 0.5, "B": 0.5})

    expected = portfolio_returns(returns, weights).std() * np.sqrt(252)

    assert portfolio_volatility(returns, weights) == pytest.approx(expected)


def test_invalid_weights():
    returns = pd.DataFrame({"A": [0.01, 0.02]})

    with pytest.raises(ValueError):
        portfolio_returns(
            returns,
            pd.Series({"A": 0.5}),
        )
