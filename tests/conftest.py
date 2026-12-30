import socket

import pytest

from tests.helpers import make_prices


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Fail any test that tries to open a network connection."""

    def blocked(*args, **kwargs):
        raise RuntimeError("Network access is disabled during tests")

    monkeypatch.setattr(socket.socket, "connect", blocked)


@pytest.fixture
def prices():
    return make_prices()


@pytest.fixture
def market_data():
    """Two instruments and one index, keyed by Yahoo ticker."""
    return {
        "MSFT": make_prices(drift=0.0006, amplitude=0.04, period=6.0, base=400.0),
        "^GSPC": make_prices(drift=0.0004, amplitude=0.02, period=9.0, base=5000.0),
        "BNP.PA": make_prices(drift=0.0005, amplitude=0.03, period=7.0, base=60.0),
        "GLE.PA": make_prices(drift=0.0007, amplitude=0.05, period=5.0, base=30.0),
        "^FCHI": make_prices(drift=0.0003, amplitude=0.02, period=8.0, base=7500.0),
    }
