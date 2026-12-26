import os
import time
from datetime import date

import pandas as pd
import pytest

from src.data.cache import ParquetCache

START = date(2025, 1, 1)
END = date(2025, 1, 10)


@pytest.fixture
def prices():
    return pd.DataFrame(
        {
            "open": [100.0, 101.0],
            "high": [105.0, 106.0],
            "low": [99.0, 100.0],
            "close": [104.0, 105.0],
            "volume": [1000, 1200],
        },
        index=pd.date_range(
            "2025-01-02",
            periods=2,
            name="date",
        ),
    )


def test_cache_miss(tmp_path):
    cache = ParquetCache(tmp_path)

    assert cache.load("yahoo", "AAPL", START, END) is None


def test_cache_roundtrip(tmp_path, prices):
    cache = ParquetCache(tmp_path)

    cache.save("yahoo", "AAPL", START, END, prices)

    result = cache.load("yahoo", "AAPL", START, END)

    pd.testing.assert_frame_equal(result, prices, check_freq=False)


def test_expired_cache(tmp_path, prices):
    cache = ParquetCache(tmp_path, ttl_seconds=60)

    cache.save("yahoo", "AAPL", START, END, prices)

    path = next(tmp_path.glob("*.parquet"))
    old_time = time.time() - 120

    os.utime(path, (old_time, old_time))

    assert cache.load("yahoo", "AAPL", START, END) is None


def test_provider_isolation(tmp_path, prices):
    cache = ParquetCache(tmp_path)

    cache.save("yahoo", "AAPL", START, END, prices)

    assert cache.load("bloomberg", "AAPL", START, END) is None


def test_date_range_isolation(tmp_path, prices):
    cache = ParquetCache(tmp_path)

    cache.save("yahoo", "AAPL", START, END, prices)

    assert (
        cache.load(
            "yahoo",
            "AAPL",
            START,
            date(2025, 2, 1),
        )
        is None
    )
