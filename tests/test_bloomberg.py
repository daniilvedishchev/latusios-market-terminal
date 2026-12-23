import sys
from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd
import pytest

from src.data.bloomberg import BloombergSource
from src.data.exceptions import SourceError, ValidationError
from src.data.schema import REQUIRED_COLUMNS

START = date(2025, 1, 1)
END = date(2025, 1, 10)


@pytest.fixture
def mock_bloomberg(monkeypatch):
    columns = pd.MultiIndex.from_product(
        [
            ["AAPL US Equity"],
            list(BloombergSource.FIELD_MAP),
        ]
    )

    data = pd.DataFrame(
        [
            [100, 105, 99, 104, 1000],
            [104, 108, 103, 107, 1200],
        ],
        columns=columns,
        index=pd.date_range("2025-01-02", periods=2),
    )

    bdh = Mock(return_value=data)
    module = SimpleNamespace(blp=SimpleNamespace(bdh=bdh))

    monkeypatch.setitem(sys.modules, "xbbg", module)

    return bdh


def test_history(mock_bloomberg):
    result = BloombergSource().history("AAPL US Equity", START, END)

    assert tuple(result.columns) == REQUIRED_COLUMNS
    assert len(result) == 2
    assert result["close"].iloc[0] == 104
    assert result.index.name == "date"


def test_invalid_dates():
    with pytest.raises(ValidationError):
        BloombergSource().history("AAPL US Equity", END, START)


def test_empty_response(mock_bloomberg):
    mock_bloomberg.return_value = pd.DataFrame()

    with pytest.raises(SourceError):
        BloombergSource().history("AAPL US Equity", START, END)


def test_provider_failure(mock_bloomberg):
    mock_bloomberg.side_effect = TimeoutError()

    with pytest.raises(SourceError):
        BloombergSource().history("AAPL US Equity", START, END)


def test_missing_sdk(monkeypatch):
    monkeypatch.setitem(sys.modules, "xbbg", None)

    with pytest.raises(SourceError):
        BloombergSource().history("AAPL US Equity", START, END)
