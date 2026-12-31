import pandas as pd
import pytest

from src.analytics.comparison import (
    align_closes,
    base_100,
    relative_performance,
    total_returns,
)


@pytest.fixture
def closes():
    index = pd.bdate_range("2025-01-02", periods=4)

    return {
        "A": pd.Series([100.0, 110.0, 105.0, 120.0], index=index),
        "B": pd.Series([50.0, 49.0, 51.0, 45.0], index=index),
        "INDEX": pd.Series([1000.0, 1010.0, 1020.0, 1050.0], index=index),
    }


def test_align_keeps_common_dates_only(closes):
    closes["B"] = closes["B"].drop(closes["B"].index[1])

    aligned = align_closes(closes)

    assert len(aligned) == 3
    assert list(aligned.columns) == ["A", "B", "INDEX"]
    assert not aligned.isna().any().any()


def test_align_needs_two_series(closes):
    with pytest.raises(ValueError):
        align_closes({"A": closes["A"]})


def test_align_without_common_dates(closes):
    shifted = closes["B"].copy()
    shifted.index = shifted.index + pd.Timedelta(days=365)

    with pytest.raises(ValueError):
        align_closes({"A": closes["A"], "B": shifted})


def test_base_100_starts_at_100(closes):
    rebased = base_100(align_closes(closes))

    assert (rebased.iloc[0] == 100).all()
    assert rebased["A"].iloc[-1] == pytest.approx(120.0)
    assert rebased["B"].iloc[-1] == pytest.approx(90.0)


def test_base_100_rejects_non_positive_start():
    prices = pd.DataFrame({"A": [0.0, 1.0]})

    with pytest.raises(ValueError):
        base_100(prices)


def test_total_returns(closes):
    returns = total_returns(align_closes(closes))

    assert returns["A"] == pytest.approx(0.20)
    assert returns["B"] == pytest.approx(-0.10)
    assert returns["INDEX"] == pytest.approx(0.05)


def test_relative_performance_vs_benchmark(closes):
    returns = total_returns(align_closes(closes))
    gaps = relative_performance(returns, "INDEX")

    assert list(gaps.index) == ["A", "B"]
    assert gaps["A"] == pytest.approx(0.15)
    assert gaps["B"] == pytest.approx(-0.15)


def test_relative_performance_unknown_benchmark(closes):
    returns = total_returns(align_closes(closes))

    with pytest.raises(ValueError):
        relative_performance(returns, "SPX")
