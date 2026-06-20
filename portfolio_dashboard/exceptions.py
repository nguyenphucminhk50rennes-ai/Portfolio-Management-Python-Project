"""Domain-specific exceptions with messages suitable for the dashboard UI."""


class PortfolioDashboardError(Exception):
    """Base exception for expected application errors."""


class DataProviderError(PortfolioDashboardError):
    """Raised when market data cannot be retrieved or validated."""


class OptimizationError(PortfolioDashboardError):
    """Raised when a valid optimized portfolio cannot be produced."""


class InputValidationError(PortfolioDashboardError):
    """Raised when the requested analysis parameters are invalid."""
