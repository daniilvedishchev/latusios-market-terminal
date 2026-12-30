import pandas as pd


def align_closes(closes: dict[str, pd.Series]) -> pd.DataFrame:
    """Align several closing price series on their common dates."""
    if len(closes) < 2:
        raise ValueError("At least two series are required")

    aligned = pd.concat(closes, axis=1, join="inner").dropna().sort_index()

    if len(aligned) < 2:
        raise ValueError("Not enough common observations")

    return aligned


def base_100(prices: pd.DataFrame) -> pd.DataFrame:
    """Rebase each column so that the first observation equals 100."""
    if prices.empty:
        raise ValueError("Empty prices")

    if (prices.iloc[0] <= 0).any():
        raise ValueError("First prices must be positive")

    return prices / prices.iloc[0] * 100


def total_returns(prices: pd.DataFrame) -> pd.Series:
    """Return of each column between the first and the last observation."""
    if len(prices) < 2:
        raise ValueError("At least two observations are required")

    return prices.iloc[-1] / prices.iloc[0] - 1


def relative_performance(returns: pd.Series, benchmark: str) -> pd.Series:
    """Gap between each instrument return and the benchmark return."""
    if benchmark not in returns.index:
        raise ValueError(f"Unknown benchmark: {benchmark}")

    return (returns - returns[benchmark]).drop(benchmark)
