class DataError(Exception):
    """Base exception for the data layer."""


class SourceError(DataError):
    """Market data provider failure."""


class ValidationError(DataError):
    """Invalid market data."""


class CacheError(DataError):
    """Cache operation failure."""
