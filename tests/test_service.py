from datetime import date
from unittest.mock import Mock

import pandas as pd
import pytest

from src.data.cache import ParquetCache
from src.data.exceptions import SourceError
from src.data.service import MarketDataService

START = date(2025, 1, 1)
END = date(2025, 1, 10)


@pytest.fixture
def prices():
    return pd.DataFrame(
        {
            "open": [100.0],
            "high": [105.0],
            "low": [99.0],
            "close": [104.0],
            "volume": [1000],
        },
        index=pd.DatetimeIndex(["2025-01-02"], name="date"),
    )


def test_primary_provider(tmp_path, prices):
    yahoo = Mock()
    yahoo.history.return_value = prices

    service = MarketDataService(
        yahoo=yahoo,
        cache=ParquetCache(tmp_path),
    )

    result = service.history("AAPL", START, END)

    pd.testing.assert_frame_equal(result, prices)
    yahoo.history.assert_called_once_with("AAPL", START, END)


def test_fallback(tmp_path, prices):
    bloomberg = Mock()
    bloomberg.history.side_effect = SourceError("Unavailable")

    yahoo = Mock()
    yahoo.history.return_value = prices

    service = MarketDataService(
        bloomberg=bloomberg,
        yahoo=yahoo,
        cache=ParquetCache(tmp_path),
        prefer_bloomberg=True,
    )

    result = service.history("AAPL", START, END)

    pd.testing.assert_frame_equal(result, prices)
    bloomberg.history.assert_called_once()
    yahoo.history.assert_called_once()


def test_cache_prevents_duplicate_request(tmp_path, prices):
    yahoo = Mock()
    yahoo.history.return_value = prices

    service = MarketDataService(
        yahoo=yahoo,
        cache=ParquetCache(tmp_path),
    )

    service.history("AAPL", START, END)
    service.history("AAPL", START, END)

    yahoo.history.assert_called_once()


def test_all_providers_fail(tmp_path):
    bloomberg = Mock()
    yahoo = Mock()

    bloomberg.history.side_effect = SourceError("Unavailable")
    yahoo.history.side_effect = SourceError("Unavailable")

    service = MarketDataService(
        bloomberg=bloomberg,
        yahoo=yahoo,
        cache=ParquetCache(tmp_path),
    )

    with pytest.raises(SourceError):
        service.history("AAPL", START, END)
