import logging
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd
from dash import Input, Output, dcc, html

from src.analytics.comparison import (
    align_closes,
    base_100,
    relative_performance,
    total_returns,
)
from src.analytics.performance import (
    drawdown,
    max_drawdown,
    sharpe_ratio,
    sortino_ratio,
)
from src.analytics.portfolio import (
    correlation_matrix,
    portfolio_returns,
    portfolio_volatility,
)
from src.analytics.returns import (
    annualized_return,
    cumulative_returns,
    simple_returns,
)
from src.analytics.volatility import (
    annualized_volatility,
    rolling_volatility,
)
from src.app.charts import (
    backtest_chart,
    candlestick_chart,
    comparison_chart,
    correlation_chart,
    distribution_chart,
    line_chart,
    risk_chart,
    volume_chart,
)
from src.app.layout import metric_card
from src.data.instruments import BENCHMARK, COMPARISON_INSTRUMENTS, get_instrument
from src.data.service import MarketDataService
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

logger = logging.getLogger(__name__)


def graph(figure):
    return dcc.Graph(
        figure=figure,
        config={"displaylogo": False},
        className="chart",
    )


def cards(*items):
    return html.Div(list(items), className="metrics-grid")


def percentage(value):
    return f"{value:.2%}" if np.isfinite(value) else "N/A"


def number(value):
    return f"{value:.3f}" if np.isfinite(value) else "N/A"


def notice(message):
    return html.Div(message, className="notice")


def market_page(prices, returns, symbol, periods):
    latest = prices["close"].iloc[-1]

    return html.Div(
        [
            cards(
                metric_card("LAST CLOSE", f"{latest:,.2f}"),
                metric_card("LAST RETURN", percentage(returns.iloc[-1])),
                metric_card(
                    "ANNUAL VOL",
                    percentage(annualized_volatility(returns, periods)),
                ),
                metric_card("OBSERVATIONS", str(len(prices))),
            ),
            graph(candlestick_chart(prices, symbol)),
            graph(volume_chart(prices)),
        ]
    )


def performance_page(prices, returns, periods):
    return html.Div(
        [
            cards(
                metric_card(
                    "ANNUAL RETURN",
                    percentage(annualized_return(returns, periods)),
                ),
                metric_card(
                    "SHARPE",
                    number(sharpe_ratio(returns, periods=periods)),
                ),
                metric_card(
                    "SORTINO",
                    number(sortino_ratio(returns, periods=periods)),
                ),
                metric_card(
                    "MAX DRAWDOWN",
                    percentage(max_drawdown(prices["close"])),
                ),
            ),
            graph(
                line_chart(
                    cumulative_returns(returns),
                    "Cumulative returns",
                    percentage=True,
                )
            ),
            graph(
                line_chart(
                    rolling_volatility(returns, periods=periods),
                    "21-period rolling volatility",
                    percentage=True,
                )
            ),
            graph(
                line_chart(
                    drawdown(prices["close"]),
                    "Drawdown",
                    color="#f26d78",
                    percentage=True,
                )
            ),
        ]
    )


def risk_page(returns, confidence):
    metrics = {
        "Historical VaR": historical_var(returns, confidence),
        "Gaussian VaR": parametric_var(returns, confidence),
        "KDE VaR": kde_var(returns, confidence),
        "Monte Carlo VaR": monte_carlo_var(returns, confidence),
        "Historical ES": historical_es(returns, confidence),
        "Gaussian ES": parametric_es(returns, confidence),
    }

    return html.Div(
        [
            cards(
                *[
                    metric_card(name, percentage(value))
                    for name, value in metrics.items()
                ]
            ),
            notice(
                f"One-period relative loss estimates | Confidence: {confidence:.1%}"
            ),
            graph(risk_chart(metrics)),
            graph(
                distribution_chart(
                    returns,
                    metrics["Historical VaR"],
                )
            ),
        ]
    )


def backtesting_page(returns, confidence):
    window = 250

    if len(returns) <= window:
        return notice("Select a longer period. At least 251 returns are required.")

    result = rolling_backtest(
        returns,
        window=window,
        confidence=confidence,
    )

    coverage = kupiec_test(result["breach"], confidence)

    independence = (
        christoffersen_test(result["breach"])
        if len(result) >= 2
        else {"p_value": float("nan")}
    )

    return html.Div(
        [
            cards(
                metric_card(
                    "BREACHES",
                    str(int(result["breach"].sum())),
                ),
                metric_card(
                    "OBSERVED RATE",
                    percentage(coverage["observed_rate"]),
                ),
                metric_card(
                    "KUPIEC P-VALUE",
                    number(coverage["p_value"]),
                ),
                metric_card(
                    "INDEPENDENCE P-VALUE",
                    number(independence["p_value"]),
                ),
            ),
            notice(
                "Historical VaR | 250-observation rolling window. "
                "Asymptotic tests may have low power for small samples."
            ),
            graph(backtest_chart(result)),
        ]
    )


def portfolio_page(service, symbols, start, end):
    if not symbols or len(symbols) < 2:
        return notice("Select at least two instruments.")

    instruments = [get_instrument(symbol) for symbol in symbols]

    if len({item.currency for item in instruments}) != 1:
        return notice(
            "Select instruments in the same currency. "
            "FX conversion is not yet supported."
        )

    calendars = {365 if item.asset_class == "Crypto" else 252 for item in instruments}

    if len(calendars) != 1:
        return notice("Select assets with compatible trading calendars.")

    periods = calendars.pop()

    prices = (
        pd.concat(
            {
                symbol: service.history(symbol, start, end)["close"]
                for symbol in symbols
            },
            axis=1,
            join="inner",
        )
        .dropna()
        .sort_index()
    )

    if len(prices) < 3:
        return notice("Insufficient common price observations.")

    returns = prices.pct_change(fill_method=None).dropna()

    weights = pd.Series(
        1 / len(symbols),
        index=symbols,
    )

    portfolio = portfolio_returns(returns, weights)

    return html.Div(
        [
            cards(
                metric_card("ASSETS", str(len(symbols))),
                metric_card(
                    "ANNUAL RETURN",
                    percentage(annualized_return(portfolio, periods)),
                ),
                metric_card(
                    "PORTFOLIO VOL",
                    percentage(portfolio_volatility(returns, weights, periods)),
                ),
                metric_card(
                    "SHARPE",
                    number(sharpe_ratio(portfolio, periods=periods)),
                ),
            ),
            notice("Equal-weight portfolio | Constant weights | Common trading dates"),
            graph(
                line_chart(
                    cumulative_returns(portfolio),
                    "Portfolio cumulative returns",
                    percentage=True,
                )
            ),
            graph(correlation_chart(correlation_matrix(returns))),
        ]
    )


def comparison_page(service, start, end):
    symbols = [*COMPARISON_INSTRUMENTS, BENCHMARK]

    closes = align_closes(
        {symbol: service.history(symbol, start, end)["close"] for symbol in symbols}
    )

    rebased = base_100(closes)
    returns = total_returns(closes)
    gaps = relative_performance(returns, BENCHMARK)

    first = closes.index[0]
    last = closes.index[-1]

    return html.Div(
        [
            cards(
                *[
                    metric_card(f"{symbol} RETURN", percentage(returns[symbol]))
                    for symbol in symbols
                ],
                *[
                    metric_card(
                        f"{symbol} VS {BENCHMARK}",
                        f"{gaps[symbol] * 100:+.2f} pts",
                    )
                    for symbol in COMPARISON_INSTRUMENTS
                ],
            ),
            notice(
                f"Period: {first:%Y-%m-%d} to {last:%Y-%m-%d} | Daily closes | "
                f"{len(closes)} common trading dates | Base 100 on the first common date"
            ),
            graph(comparison_chart(rebased, BENCHMARK)),
        ]
    )


def register_callbacks(app):
    service = MarketDataService()

    @app.callback(
        Output("portfolio-controls", "style"),
        Input("active-tab", "value"),
    )
    def toggle_portfolio(tab):
        return {"display": "block" if tab == "portfolio" else "none"}

    @app.callback(
        Output("page-content", "children"),
        Output("market-status", "children"),
        Input("active-tab", "value"),
        Input("instrument", "value"),
        Input("date-range", "start_date"),
        Input("date-range", "end_date"),
        Input("confidence", "value"),
        Input("portfolio-assets", "value"),
        Input("refresh", "n_intervals"),
    )
    def update_page(
        tab,
        symbol,
        start_date,
        end_date,
        confidence,
        portfolio_assets,
        _refresh,
    ):
        try:
            if not start_date or not end_date:
                return notice("Select a date range."), "Waiting for input"

            start = date.fromisoformat(start_date[:10])
            end = date.fromisoformat(end_date[:10]) + timedelta(days=1)

            if tab == "portfolio":
                content = portfolio_page(service, portfolio_assets, start, end)
                return content, "Portfolio analytics"

            if tab == "comparison":
                content = comparison_page(service, start, end)
                return (
                    content,
                    f"Comparison | {' / '.join(COMPARISON_INSTRUMENTS)} vs {BENCHMARK}",
                )

            instrument = get_instrument(symbol)
            periods = 365 if instrument.asset_class == "Crypto" else 252

            prices = service.history(symbol, start, end)
            returns = simple_returns(prices["close"])

            if len(returns) < 2:
                return notice("Insufficient return observations."), "No data"

            if tab == "market":
                content = market_page(prices, returns, symbol, periods)
            elif tab == "performance":
                content = performance_page(prices, returns, periods)
            elif tab == "risk":
                content = risk_page(returns, confidence)
            elif tab == "backtesting":
                content = backtesting_page(returns, confidence)
            else:
                content = notice("Unknown dashboard section.")

            status = (
                f"{symbol} | Latest observation: "
                f"{prices.index[-1]:%Y-%m-%d} | "
                f"Rendered: {datetime.now():%H:%M:%S}"
            )

            return content, status

        except Exception:
            logger.exception("Dashboard update failed")
            return (
                notice(
                    "Unable to load analytics. "
                    "Check the selected instruments or date range."
                ),
                "Data unavailable",
            )
