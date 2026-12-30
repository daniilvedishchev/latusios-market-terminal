from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Instrument:
    symbol: str
    name: str
    asset_class: str
    currency: str
    yahoo_ticker: str
    bloomberg_ticker: str


INSTRUMENTS: dict[str, Instrument] = {
    "AAPL": Instrument(
        "AAPL",
        "Apple",
        "Equity",
        "USD",
        "AAPL",
        "AAPL US Equity",
    ),
    "MSFT": Instrument(
        "MSFT",
        "Microsoft",
        "Equity",
        "USD",
        "MSFT",
        "MSFT US Equity",
    ),
    "BNP": Instrument(
        "BNP",
        "BNP Paribas",
        "Equity",
        "EUR",
        "BNP.PA",
        "BNP FP Equity",
    ),
    "SG": Instrument(
        "SG",
        "Societe Generale",
        "Equity",
        "EUR",
        "GLE.PA",
        "GLE FP Equity",
    ),
    "SPX": Instrument(
        "SPX",
        "S&P 500",
        "Index",
        "USD",
        "^GSPC",
        "SPX Index",
    ),
    "CAC40": Instrument(
        "CAC40",
        "CAC 40",
        "Index",
        "EUR",
        "^FCHI",
        "CAC Index",
    ),
    "EURUSD": Instrument(
        "EURUSD",
        "EUR/USD",
        "FX",
        "USD",
        "EURUSD=X",
        "EURUSD Curncy",
    ),
    "BTC": Instrument(
        "BTC",
        "Bitcoin",
        "Crypto",
        "USD",
        "BTC-USD",
        "XBTUSD Curncy",
    ),
}


BENCHMARK = "CAC40"
COMPARISON_INSTRUMENTS = ("BNP", "SG")


def get_instrument(symbol: str) -> Instrument:
    return INSTRUMENTS[symbol.upper()]
