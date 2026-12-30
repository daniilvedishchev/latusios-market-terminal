import pytest

from src.analytics.performance import max_drawdown, sharpe_ratio
from src.analytics.returns import annualized_return, cumulative_returns, simple_returns
from src.analytics.volatility import annualized_volatility
from src.risk.expected_shortfall import historical_es
from src.risk.var import historical_var, parametric_var

# Reference values computed once on the deterministic series of conftest.make_prices().
# If a calculation changes by mistake, these tests fail.
REFERENCE = {
    "annualized_return": 0.10684499494680307,
    "annualized_volatility": 0.04797784961598622,
    "sharpe_ratio": 2.140166246977111,
    "max_drawdown": -0.04821126449580038,
    "historical_var_99": 0.003771434139331411,
    "parametric_var_99": 0.006623506136047001,
    "historical_es_99": 0.0037724511227061035,
    "cumulative_return": 0.12800063647342297,
}


@pytest.fixture
def returns(prices):
    return simple_returns(prices["close"])


def test_reference_series_is_stable(prices):
    assert len(prices) == 300
    assert prices["close"].iloc[0] == pytest.approx(100.0)
    assert prices["close"].iloc[-1] == pytest.approx(112.80006364734253)


def test_annualized_return(returns):
    assert annualized_return(returns) == pytest.approx(REFERENCE["annualized_return"])


def test_annualized_volatility(returns):
    assert annualized_volatility(returns) == pytest.approx(
        REFERENCE["annualized_volatility"]
    )


def test_sharpe_ratio(returns):
    assert sharpe_ratio(returns) == pytest.approx(REFERENCE["sharpe_ratio"])


def test_max_drawdown(prices):
    assert max_drawdown(prices["close"]) == pytest.approx(REFERENCE["max_drawdown"])


def test_historical_var(returns):
    assert historical_var(returns, 0.99) == pytest.approx(
        REFERENCE["historical_var_99"]
    )


def test_parametric_var(returns):
    assert parametric_var(returns, 0.99) == pytest.approx(
        REFERENCE["parametric_var_99"]
    )


def test_historical_es(returns):
    assert historical_es(returns, 0.99) == pytest.approx(REFERENCE["historical_es_99"])


def test_cumulative_return(returns):
    assert cumulative_returns(returns).iloc[-1] == pytest.approx(
        REFERENCE["cumulative_return"]
    )
