from datetime import date, timedelta

from dash import dcc, html

from src.data.instruments import INSTRUMENTS


def instrument_options():
    return [
        {
            "label": f"{item.symbol} | {item.name}",
            "value": item.symbol,
        }
        for item in INSTRUMENTS.values()
    ]


def metric_card(label: str, value: str):
    return html.Div(
        [
            html.Div(label, className="metric-label"),
            html.Div(value, className="metric-value"),
        ],
        className="metric-card",
    )


def build_layout():
    today = date.today()

    return html.Div(
        [
            html.Header(
                [
                    html.Div(
                        [
                            html.Div("LATUSIOS", className="brand"),
                            html.Div(
                                "MARKET INTELLIGENCE TERMINAL",
                                className="brand-subtitle",
                            ),
                        ]
                    ),
                    html.Div(
                        "DAILY MARKET DATA",
                        className="status-badge",
                    ),
                ],
                className="header",
            ),
            html.Div(
                [
                    html.Div(
                        [
                            html.Label("INSTRUMENT"),
                            dcc.Dropdown(
                                id="instrument",
                                options=instrument_options(),
                                value="BNP",
                                clearable=False,
                            ),
                        ],
                        className="control",
                    ),
                    html.Div(
                        [
                            html.Label("ANALYSIS PERIOD"),
                            dcc.DatePickerRange(
                                id="date-range",
                                start_date=today - timedelta(days=365),
                                end_date=today,
                                max_date_allowed=today,
                                display_format="YYYY-MM-DD",
                            ),
                        ],
                        className="control",
                    ),
                    html.Div(
                        [
                            html.Label("CONFIDENCE"),
                            dcc.Dropdown(
                                id="confidence",
                                options=[
                                    {"label": "95%", "value": 0.95},
                                    {"label": "97.5%", "value": 0.975},
                                    {"label": "99%", "value": 0.99},
                                ],
                                value=0.99,
                                clearable=False,
                            ),
                        ],
                        className="control",
                    ),
                ],
                className="toolbar",
            ),
            html.Div(id="market-status", className="market-status"),
            dcc.Tabs(
                id="active-tab",
                value="market",
                children=[
                    dcc.Tab(
                        label="Market Overview",
                        value="market",
                    ),
                    dcc.Tab(
                        label="Comparison",
                        value="comparison",
                    ),
                    dcc.Tab(
                        label="Performance",
                        value="performance",
                    ),
                    dcc.Tab(
                        label="Portfolio",
                        value="portfolio",
                    ),
                    dcc.Tab(
                        label="Risk Monitor",
                        value="risk",
                    ),
                    dcc.Tab(
                        label="Backtesting",
                        value="backtesting",
                    ),
                ],
            ),
            html.Div(
                [
                    html.Label("PORTFOLIO ASSETS"),
                    dcc.Dropdown(
                        id="portfolio-assets",
                        options=instrument_options(),
                        value=["BNP", "SG"],
                        multi=True,
                    ),
                ],
                id="portfolio-controls",
                className="portfolio-controls",
                style={"display": "none"},
            ),
            dcc.Loading(
                html.Div(id="page-content"),
                type="circle",
            ),
            dcc.Interval(
                id="refresh",
                interval=300_000,
                n_intervals=0,
            ),
            html.Footer(
                "Latusios Market Terminal | ESILV Financial Engineering",
                className="footer",
            ),
        ],
        className="application",
    )
