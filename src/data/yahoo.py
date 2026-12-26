from datetime import date

import pandas as pd
import yfinance as yf

from src.data.exceptions import SourceError, ValidationError
from src.data.schema import REQUIRED_COLUMNS


class YahooFinanceSource:
    """Historical market data provider using Yahoo Finance."""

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
            df = yf.Ticker(ticker).history(
                start=start.isoformat(),
                end=end.isoformat(),
                interval="1d",
                auto_adjust=False,
                timeout=10,
                raise_errors=True,
            )
        except Exception as exc:
            raise SourceError(f"Yahoo Finance request failed for {ticker}") from exc

        if df.empty:
            raise SourceError(f"No data returned for {ticker}")

        df.columns = df.columns.str.lower()

        missing = set(REQUIRED_COLUMNS) - set(df.columns)

        if missing:
            raise ValidationError(f"Missing required columns: {missing}")

        df = df.loc[:, list(REQUIRED_COLUMNS)].copy()
        df.index = pd.DatetimeIndex(df.index).tz_localize(None)
        df.index.name = "date"

        df = df.sort_index()

        if df.index.has_duplicates:
            raise ValidationError("Duplicate timestamps")

        price_columns = ["open", "high", "low", "close"]
        df = df.dropna(subset=price_columns)

        if df.empty:
            raise ValidationError("No valid price observations")

        if (df[price_columns] <= 0).any().any():
            raise ValidationError("Non-positive prices")

        return df
