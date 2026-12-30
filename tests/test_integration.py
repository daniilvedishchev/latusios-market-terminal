from datetime import date

import pandas as pd
import pytest

from src.analytics.returns import cumulative_returns, simple_returns
from src.analytics.volatility import annualized_volatility
from src.data.exceptions import SourceError
from src.data.service import MarketDataService
from src.risk.backtesting import kupiec_test, rolling_backtest
from src.risk.var import historical_var
from tests.helpers import FakeSource, MemoryCache

START = date(2025, 1, 1)
END = date(2026, 6, 1)


def make_service(market_data):
    return MarketDataService(
        bloomberg=FakeSource({}),
        yahoo=FakeSource(market_data),
        cache=MemoryCache(),
    )


def test_pipeline_service_to_risk(market_data):
    service = make_service(market_data)

    prices = service.history("MSFT", START, END)
    returns = simple_returns(prices["close"])

    assert annualized_volatility(returns) > 0
    assert historical_var(returns, 0.99) > 0

    result = rolling_backtest(returns, window=250, confidence=0.99)
    coverage = kupiec_test(result["breach"], 0.99)

    assert len(result) == len(returns) - 250
    assert 0 <= coverage["p_value"] <= 1


def test_three_series_aligned_on_common_dates(market_data):
    instrument_b = market_data["BNP.PA"].drop(market_data["BNP.PA"].index[[10, 20, 30]])
    data = {**market_data, "BNP.PA": instrument_b}
    service = make_service(data)

    closes = pd.concat(
        {
            symbol: service.history(symbol, START, END)["close"]
            for symbol in ["MSFT", "BNP", "SPX"]
        },
        axis=1,
        join="inner",
    )

    assert list(closes.columns) == ["MSFT", "BNP", "SPX"]
    assert len(closes) == len(market_data["MSFT"]) - 3
    assert not closes.isna().any().any()


def test_base_100_starts_at_100(market_data):
    service = make_service(market_data)
    close = service.history("SPX", START, END)["close"]

    base_100 = close / close.iloc[0] * 100

    assert base_100.iloc[0] == pytest.approx(100.0)
    assert base_100.iloc[-1] == pytest.approx(
        (1 + cumulative_returns(simple_returns(close)).iloc[-1]) * 100
    )


def test_relative_performance_vs_index(market_data):
    service = make_service(market_data)

    def total_return(symbol):
        close = service.history(symbol, START, END)["close"]
        return close.iloc[-1] / close.iloc[0] - 1

    def expected_return(ticker):
        close = market_data[ticker]["close"]
        return close.iloc[-1] / close.iloc[0] - 1

    gap = total_return("MSFT") - total_return("SPX")

    assert gap == pytest.approx(expected_return("MSFT") - expected_return("^GSPC"))


def test_second_request_uses_cache(market_data):
    yahoo = FakeSource(market_data)
    service = MarketDataService(
        bloomberg=FakeSource({}),
        yahoo=yahoo,
        cache=MemoryCache(),
    )

    service.history("MSFT", START, END)
    service.history("MSFT", START, END)

    assert yahoo.calls == ["MSFT"]


class MissingSource:
    def history(self, ticker, start, end):
        raise SourceError(f"No data returned for {ticker}")


def test_unavailable_data_raises_clear_error():
    service = MarketDataService(
        bloomberg=MissingSource(),
        yahoo=MissingSource(),
        cache=MemoryCache(),
    )

    with pytest.raises(SourceError, match="All providers failed"):
        service.history("MSFT", START, END)
