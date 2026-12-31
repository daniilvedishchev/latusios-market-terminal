import pandas as pd
import plotly.graph_objects as go

BACKGROUND = "#10151e"
GRID = "#222c3a"
TEXT = "#aab7ca"
ACCENT = "#69a7ff"
POSITIVE = "#2ec4a0"
NEGATIVE = "#f26d78"


def style_figure(
    fig: go.Figure,
    title: str = "",
) -> go.Figure:
    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor=BACKGROUND,
        plot_bgcolor=BACKGROUND,
        font={"family": "Arial", "color": TEXT, "size": 12},
        margin={"l": 50, "r": 25, "t": 55, "b": 40},
        hovermode="x unified",
        legend={"orientation": "h"},
    )

    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)

    return fig


def candlestick_chart(
    prices: pd.DataFrame,
    symbol: str,
) -> go.Figure:
    fig = go.Figure(
        go.Candlestick(
            x=prices.index,
            open=prices["open"],
            high=prices["high"],
            low=prices["low"],
            close=prices["close"],
            increasing_line_color=POSITIVE,
            decreasing_line_color=NEGATIVE,
            name=symbol,
        )
    )

    fig.update_layout(xaxis_rangeslider_visible=False)

    return style_figure(fig, f"{symbol} | Price history")


def line_chart(
    series: pd.Series,
    title: str,
    color: str = ACCENT,
    percentage: bool = False,
) -> go.Figure:
    fig = go.Figure(
        go.Scatter(
            x=series.index,
            y=series,
            mode="lines",
            line={"color": color, "width": 1.8},
            name=title,
        )
    )

    if percentage:
        fig.update_yaxes(tickformat=".1%")

    return style_figure(fig, title)


def volume_chart(prices: pd.DataFrame) -> go.Figure:
    colors = [
        POSITIVE if close >= opening else NEGATIVE
        for opening, close in zip(
            prices["open"],
            prices["close"],
            strict=True,
        )
    ]

    fig = go.Figure(
        go.Bar(
            x=prices.index,
            y=prices["volume"],
            marker_color=colors,
            name="Volume",
        )
    )

    return style_figure(fig, "Trading volume")


def risk_chart(metrics: dict[str, float]) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=list(metrics),
            y=list(metrics.values()),
            marker_color=[NEGATIVE if "ES" in name else ACCENT for name in metrics],
        )
    )

    fig.update_yaxes(tickformat=".1%")

    return style_figure(fig, "Risk model comparison")


def distribution_chart(
    returns: pd.Series,
    var: float,
) -> go.Figure:
    fig = go.Figure(
        go.Histogram(
            x=returns,
            nbinsx=70,
            marker_color=ACCENT,
            opacity=0.8,
            name="Daily returns",
        )
    )

    fig.add_vline(
        x=-var,
        line_color=NEGATIVE,
        line_dash="dash",
        annotation_text="Historical VaR",
    )

    fig.update_xaxes(tickformat=".1%")

    return style_figure(fig, "Return distribution")


def correlation_chart(
    correlation: pd.DataFrame,
) -> go.Figure:
    fig = go.Figure(
        go.Heatmap(
            z=correlation.to_numpy(),
            x=correlation.columns,
            y=correlation.index,
            zmin=-1,
            zmax=1,
            colorscale="RdBu",
            text=correlation.round(2).to_numpy(),
            texttemplate="%{text}",
        )
    )

    return style_figure(fig, "Correlation matrix")


def backtest_chart(result: pd.DataFrame) -> go.Figure:
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=result.index,
            y=result["loss"],
            name="Realized loss",
            line={"color": TEXT, "width": 1},
        )
    )

    fig.add_trace(
        go.Scatter(
            x=result.index,
            y=result["var"],
            name="VaR forecast",
            line={"color": ACCENT, "width": 2},
        )
    )

    breaches = result.loc[result["breach"]]

    fig.add_trace(
        go.Scatter(
            x=breaches.index,
            y=breaches["loss"],
            mode="markers",
            name="VaR breach",
            marker={"color": NEGATIVE, "size": 7},
        )
    )

    fig.update_yaxes(tickformat=".1%")

    return style_figure(fig, "Rolling VaR backtesting")


def comparison_chart(
    rebased: pd.DataFrame,
    benchmark: str,
) -> go.Figure:
    fig = go.Figure()
    colors = [POSITIVE, ACCENT, NEGATIVE]

    for i, column in enumerate(rebased.columns):
        is_benchmark = column == benchmark
        fig.add_trace(
            go.Scatter(
                x=rebased.index,
                y=rebased[column],
                mode="lines",
                name=column,
                line={
                    "color": TEXT if is_benchmark else colors[i % len(colors)],
                    "width": 2.4 if is_benchmark else 1.8,
                    "dash": "dash" if is_benchmark else "solid",
                },
            )
        )

    fig.add_hline(y=100, line_color=GRID, line_dash="dot")

    return style_figure(fig, "Instruments vs benchmark | Base 100")
