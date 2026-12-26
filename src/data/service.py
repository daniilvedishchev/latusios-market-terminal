import logging
from datetime import date

import pandas as pd

from src.data.bloomberg import BloombergSource
from src.data.cache import ParquetCache
from src.data.exceptions import CacheError, SourceError, ValidationError
from src.data.instruments import get_instrument
from src.data.source import PriceSource
from src.data.yahoo import YahooFinanceSource

logger = logging.getLogger(__name__)


class MarketDataService:
    """Unified market data access with caching and fallback."""

    def __init__(
        self,
        bloomberg: PriceSource | None = None,
        yahoo: PriceSource | None = None,
        cache: ParquetCache | None = None,
        prefer_bloomberg: bool = False,
    ) -> None:
        self.bloomberg = bloomberg if bloomberg is not None else BloombergSource()
        self.yahoo = yahoo if yahoo is not None else YahooFinanceSource()
        self.cache = cache if cache is not None else ParquetCache()
        self.prefer_bloomberg = prefer_bloomberg

    def history(
        self,
        symbol: str,
        start: date,
        end: date,
    ) -> pd.DataFrame:
        """Return historical prices for a registered instrument."""
        if start >= end:
            raise ValidationError("Start date must precede end date")

        instrument = get_instrument(symbol)

        providers = [
            ("bloomberg", self.bloomberg, instrument.bloomberg_ticker),
            ("yahoo", self.yahoo, instrument.yahoo_ticker),
        ]

        if not self.prefer_bloomberg:
            providers.reverse()

        errors = []

        for name, source, ticker in providers:
            try:
                cached = self.cache.load(name, ticker, start, end)

                if cached is not None:
                    logger.info("Cache hit: %s %s", name, ticker)
                    return cached

            except CacheError:
                logger.warning("Cache read failed: %s", ticker)

            try:
                data = source.history(ticker, start, end)

                if data.empty:
                    raise SourceError("Empty provider response")

            except (SourceError, ValidationError) as exc:
                logger.warning("Provider %s failed: %s", name, exc)
                errors.append(f"{name}: {exc}")
                continue

            try:
                self.cache.save(name, ticker, start, end, data)

            except CacheError:
                logger.warning("Cache write failed: %s", ticker)

            return data

        raise SourceError(f"All providers failed for {symbol}: " + "; ".join(errors))
