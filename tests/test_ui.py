from datetime import date

from dash import Dash, dcc, html

from src.analytics.returns import simple_returns
from src.app.callbacks import (
    backtesting_page,
    comparison_page,
    market_page,
    performance_page,
    portfolio_page,
    register_callbacks,
    risk_page,
)
from src.app.layout import build_layout, instrument_options, metric_card
from src.data.service import MarketDataService
from tests.helpers import FakeSource, MemoryCache, make_prices

START = date(2025, 1, 1)
END = date(2026, 6, 1)


def walk(component):
    """Yield a Dash component and all its children."""
    yield component
    children = getattr(component, "children", None)

    if children is None or isinstance(children, str | int | float):
        return

    if not isinstance(children, list | tuple):
        children = [children]

    for child in children:
        yield from walk(child)


def count(component, kind):
    return sum(isinstance(item, kind) for item in walk(component))


def ids(component):
    return {getattr(item, "id", None) for item in walk(component)} - {None}


def texts(component):
    return " ".join(
        item.children
        for item in walk(component)
        if isinstance(getattr(item, "children", None), str)
    )


def test_layout_contains_controls():
    layout = build_layout()

    expected = {
        "instrument",
        "date-range",
        "confidence",
        "active-tab",
        "page-content",
        "market-status",
        "portfolio-assets",
        "refresh",
    }

    assert expected <= ids(layout)


def test_tabs_are_complete():
    tabs = next(item for item in walk(build_layout()) if isinstance(item, dcc.Tabs))
    values = [tab.value for tab in tabs.children]

    assert values == [
        "market",
        "comparison",
        "performance",
        "portfolio",
        "risk",
        "backtesting",
    ]


def test_instrument_options_have_labels():
    options = instrument_options()

    assert options
    assert all(" | " in option["label"] for option in options)


def test_metric_card():
    card = metric_card("LAST CLOSE", "100.00")

    assert isinstance(card, html.Div)
    assert "LAST CLOSE" in texts(card)
    assert "100.00" in texts(card)


def test_market_page_renders_charts(prices):
    returns = simple_returns(prices["close"])
    page = market_page(prices, returns, "MSFT", 252)

    assert count(page, dcc.Graph) == 2
    assert "LAST CLOSE" in texts(page)


def test_performance_page_renders_charts(prices):
    returns = simple_returns(prices["close"])
    page = performance_page(prices, returns, 252)

    assert count(page, dcc.Graph) == 3
    assert "SHARPE" in texts(page)


def test_risk_page_renders_charts(prices):
    returns = simple_returns(prices["close"])
    page = risk_page(returns, 0.99)

    assert count(page, dcc.Graph) == 2
    assert "Historical VaR" in texts(page)


def test_backtesting_page_with_enough_data(prices):
    returns = simple_returns(prices["close"])
    page = backtesting_page(returns, 0.99)

    assert count(page, dcc.Graph) == 1


def test_backtesting_page_with_short_period():
    short = make_prices(n=100)
    returns = simple_returns(short["close"])
    page = backtesting_page(returns, 0.99)

    assert count(page, dcc.Graph) == 0
    assert "longer period" in texts(page)


def test_portfolio_page_needs_two_instruments(market_data):
    service = MarketDataService(yahoo=FakeSource(market_data), cache=MemoryCache())
    page = portfolio_page(service, ["MSFT"], START, END)

    assert "at least two" in texts(page)


def test_portfolio_page_renders_charts(market_data):
    service = MarketDataService(
        bloomberg=FakeSource({}),
        yahoo=FakeSource(market_data),
        cache=MemoryCache(),
    )
    page = portfolio_page(service, ["MSFT", "SPX"], START, END)

    assert count(page, dcc.Graph) == 2


def test_portfolio_page_rejects_mixed_currencies(market_data):
    service = MarketDataService(yahoo=FakeSource(market_data), cache=MemoryCache())
    page = portfolio_page(service, ["MSFT", "BNP"], START, END)

    assert "same currency" in texts(page)


def test_default_instrument_is_not_apple():
    dropdown = next(
        item
        for item in walk(build_layout())
        if getattr(item, "id", None) == "instrument"
    )

    assert dropdown.value == "BNP"


def test_comparison_page_renders_three_series(market_data):
    service = MarketDataService(
        bloomberg=FakeSource({}),
        yahoo=FakeSource(market_data),
        cache=MemoryCache(),
    )
    page = comparison_page(service, START, END)

    graphs = [item for item in walk(page) if isinstance(item, dcc.Graph)]

    assert len(graphs) == 1
    assert [trace.name for trace in graphs[0].figure.data] == ["BNP", "SG", "CAC40"]
    assert "BNP VS CAC40" in texts(page)
    assert "SG VS CAC40" in texts(page)


def test_callbacks_are_registered():
    app = Dash(__name__)
    app.layout = build_layout()

    register_callbacks(app)

    assert len(app.callback_map) == 2
