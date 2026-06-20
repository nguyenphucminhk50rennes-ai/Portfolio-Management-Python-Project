"""Application service that coordinates data, optimization, and metrics."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Sequence

import pandas as pd

from .data_providers import DataProvider
from .exceptions import InputValidationError
from .metrics import MetricCalculator
from .models import OptimizedPortfolio
from .optimizer import EfficientFrontierOptimizer


@dataclass
class AnalysisResult:
    """All data needed to render one completed dashboard analysis."""

    prices: pd.DataFrame
    daily_returns: pd.DataFrame
    portfolio: OptimizedPortfolio
    portfolio_daily_returns: pd.Series
    portfolio_values: pd.Series
    metrics: dict[str, float]
    efficient_frontier: pd.DataFrame
    data_source: str


class PortfolioAnalysisService:
    """Orchestrate the complete portfolio analysis workflow."""

    def __init__(
        self,
        data_provider: DataProvider,
        risk_free_rate: float,
        data_source: str,
    ) -> None:
        self.data_provider = data_provider
        self.risk_free_rate = float(risk_free_rate)
        self.data_source = data_source

    def analyze(
        self,
        tickers: Sequence[str],
        start_date: date,
        end_date: date,
        initial_capital: float,
    ) -> AnalysisResult:
        normalized = list(
            dict.fromkeys(
                str(ticker).strip().upper() for ticker in tickers if str(ticker).strip()
            )
        )
        if len(normalized) < 5:
            raise InputValidationError("Please provide at least five unique stock tickers.")
        if start_date >= end_date:
            raise InputValidationError("The start date must be earlier than the end date.")

        prices = self.data_provider.get_data(normalized, start_date, end_date)
        daily_returns = prices.pct_change().dropna(how="any")

        optimizer = EfficientFrontierOptimizer(self.risk_free_rate)
        optimization = optimizer.optimize(daily_returns)
        portfolio = OptimizedPortfolio(
            tickers=normalized,
            initial_capital=initial_capital,
            weights=optimization.weights,
            expected_annual_return=optimization.expected_annual_return,
            annual_volatility=optimization.annual_volatility,
            sharpe_ratio=optimization.sharpe_ratio,
        )
        portfolio.attach_prices(prices)

        calculator = MetricCalculator(self.risk_free_rate)
        portfolio_daily_returns, portfolio_values = calculator.portfolio_value_series(
            prices, optimization.weights, initial_capital
        )
        metrics = calculator.calculate_all(
            portfolio_daily_returns, portfolio_values, initial_capital
        )
        frontier = optimizer.calculate_frontier(daily_returns)

        return AnalysisResult(
            prices=prices,
            daily_returns=daily_returns,
            portfolio=portfolio,
            portfolio_daily_returns=portfolio_daily_returns,
            portfolio_values=portfolio_values,
            metrics=metrics,
            efficient_frontier=frontier,
            data_source=self.data_source,
        )
