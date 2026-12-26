import hashlib
import time
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd

from src.data.exceptions import CacheError


class ParquetCache:
    """Persistent cache for historical market data."""

    def __init__(
        self,
        directory: str | Path = "data/cache",
        ttl_seconds: int = 3600,
    ) -> None:
        if ttl_seconds < 0:
            raise ValueError("TTL must be non-negative")

        self.directory = Path(directory)
        self.ttl_seconds = ttl_seconds
        self.directory.mkdir(parents=True, exist_ok=True)

    def _path(
        self,
        provider: str,
        ticker: str,
        start: date,
        end: date,
    ) -> Path:
        key = f"{provider}|{ticker}|{start}|{end}"
        digest = hashlib.sha256(key.encode()).hexdigest()

        return self.directory / f"{digest}.parquet"

    def load(
        self,
        provider: str,
        ticker: str,
        start: date,
        end: date,
    ) -> pd.DataFrame | None:
        """Return cached data if available and fresh."""
        path = self._path(provider, ticker, start, end)

        try:
            age = time.time() - path.stat().st_mtime

            if age >= self.ttl_seconds:
                return None

            return pd.read_parquet(path)

        except FileNotFoundError:
            return None

        except Exception as exc:
            raise CacheError(f"Failed to read cache for {ticker}") from exc

    def save(
        self,
        provider: str,
        ticker: str,
        start: date,
        end: date,
        data: pd.DataFrame,
    ) -> None:
        """Write data atomically to the cache."""
        path = self._path(provider, ticker, start, end)
        temporary = None

        try:
            with NamedTemporaryFile(
                dir=self.directory,
                suffix=".tmp",
                delete=False,
            ) as file:
                temporary = Path(file.name)

            data.to_parquet(temporary)
            temporary.replace(path)

        except Exception as exc:
            raise CacheError(f"Failed to save cache for {ticker}") from exc

        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
