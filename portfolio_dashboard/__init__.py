"""Core package for the Financial Portfolio Management Dashboard."""

from .analysis import AnalysisResult, PortfolioAnalysisService
from .data_providers import DataProvider, MockDataProvider, YahooFinanceProvider
from .metrics import MetricCalculator
from .management import PortfolioManagementResult, TransactionPortfolioManager
from .models import Asset, OptimizedPortfolio, Portfolio, Stock
from .optimizer import EfficientFrontierOptimizer, PortfolioOptimizer

__all__ = [
    "AnalysisResult",
    "Asset",
    "DataProvider",
    "EfficientFrontierOptimizer",
    "MetricCalculator",
    "MockDataProvider",
    "OptimizedPortfolio",
    "Portfolio",
    "PortfolioManagementResult",
    "PortfolioAnalysisService",
    "PortfolioOptimizer",
    "Stock",
    "TransactionPortfolioManager",
    "YahooFinanceProvider",
]
