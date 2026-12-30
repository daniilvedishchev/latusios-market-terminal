import numpy as np
import pandas as pd


def make_prices(
    n: int = 300,
    drift: float = 0.0005,
    amplitude: float = 0.03,
    period: float = 7.0,
    base: float = 100.0,
    start: str = "2025-01-02",
) -> pd.DataFrame:
    """Build a deterministic daily OHLCV series without randomness."""
    i = np.arange(n)
    index = pd.bdate_range(start, periods=n, name="date")
    close = base * np.exp(drift * i) * (1 + amplitude * np.sin(i / period))

    return pd.DataFrame(
        {
            "open": close * 0.999,
            "high": close * 1.01,
            "low": close * 0.99,
            "close": close,
            "volume": np.full(n, 1_000_000),
        },
        index=index,
    )


class FakeSource:
    """Offline price provider returning fixed data per ticker."""

    def __init__(self, data: dict[str, pd.DataFrame]) -> None:
        self.data = data
        self.calls: list[str] = []

    def history(self, ticker, start, end):
        self.calls.append(ticker)
        prices = self.data[ticker]
        mask = (prices.index >= pd.Timestamp(start)) & (
            prices.index < pd.Timestamp(end)
        )
        return prices.loc[mask].copy()


class MemoryCache:
    """In-memory replacement of ParquetCache for tests."""

    def __init__(self) -> None:
        self.store: dict[tuple, pd.DataFrame] = {}

    def load(self, provider, ticker, start, end):
        return self.store.get((provider, ticker, start, end))

    def save(self, provider, ticker, start, end, data):
        self.store[(provider, ticker, start, end)] = data
