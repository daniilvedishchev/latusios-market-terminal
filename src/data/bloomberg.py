from datetime import date
from typing import ClassVar

import pandas as pd

from src.data.exceptions import SourceError, ValidationError
from src.data.schema import REQUIRED_COLUMNS


class BloombergSource:
    """Historical market data provider using Bloomberg API."""

    FIELD_MAP: ClassVar[dict[str, str]] = {
        "PX_OPEN": "open",
        "PX_HIGH": "high",
        "PX_LOW": "low",
        "PX_LAST": "close",
        "PX_VOLUME": "volume",
    }

    def history(
        self,
        ticker: str,
        start: date,
        end: date,
    ) -> pd.DataFrame:
        """Fetch daily OHLCV data. End date is exclusive."""
        if start >= end:
            raise ValidationError("Start date must precede end date")

        try:
            from xbbg import blp
        except ImportError as exc:
            raise SourceError("Bloomberg SDK is unavailable") from exc

        try:
            df = blp.bdh(
                tickers=ticker,
                flds=list(self.FIELD_MAP),
                start_date=start.isoformat(),
                end_date=end.isoformat(),
            )
        except Exception as exc:
            raise SourceError(f"Bloomberg request failed for {ticker}") from exc

        if df.empty:
            raise SourceError(f"No Bloomberg data for {ticker}")

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(-1)

        df.columns = df.columns.str.upper()
        df = df.rename(columns=self.FIELD_MAP)

        missing = set(REQUIRED_COLUMNS) - set(df.columns)

        if missing:
            raise ValidationError(f"Missing columns: {missing}")

        df = df.loc[:, list(REQUIRED_COLUMNS)].copy()
        df.index = pd.DatetimeIndex(df.index).tz_localize(None)
        df.index.name = "date"

        df = df.loc[df.index < pd.Timestamp(end)].sort_index()

        if df.empty:
            raise SourceError(f"No data in requested range for {ticker}")

        if df.index.has_duplicates:
            raise ValidationError("Duplicate timestamps")

        if df.isna().any().any():
            raise ValidationError("Missing OHLCV values")

        return df
