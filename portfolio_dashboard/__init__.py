"""Core package for the Financial Portfolio Management Dashboard."""

from .analysis import AnalysisResult, PortfolioAnalysisService
from .data_providers import DataProvider, MockDataProvider, YahooFinanceProvider
from .metrics import MetricCalculator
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
    "PortfolioAnalysisService",
    "PortfolioOptimizer",
    "Stock",
    "YahooFinanceProvider",
]
