from datetime import date
from typing import Protocol

import pandas as pd


class PriceSource(Protocol):
    """Common interface for financial data providers."""

    def history(
        self,
        ticker: str,
        start: date,
        end: date,
    ) -> pd.DataFrame:
        """Return historical market data."""
        ...
