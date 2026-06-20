"""Long-only portfolio optimization using mean-variance theory."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from .exceptions import OptimizationError


TRADING_DAYS = 252


@dataclass(frozen=True)
class OptimizationResult:
    """Numerical output of a portfolio optimization."""

    weights: pd.Series
    expected_annual_return: float
    annual_volatility: float
    sharpe_ratio: float


class PortfolioOptimizer(ABC):
    """Abstract strategy for calculating portfolio weights."""

    @abstractmethod
    def optimize(self, returns: pd.DataFrame) -> OptimizationResult:
        """Calculate optimal weights for the supplied daily returns."""


class EfficientFrontierOptimizer(PortfolioOptimizer):
    """Maximize the Sharpe ratio under long-only, fully-invested constraints."""

    def __init__(self, risk_free_rate: float = 0.02) -> None:
        if not np.isfinite(risk_free_rate):
            raise OptimizationError("Risk-free rate must be a finite number.")
        self.risk_free_rate = float(risk_free_rate)

    @staticmethod
    def _validate_returns(returns: pd.DataFrame) -> pd.DataFrame:
        if returns is None or returns.empty or returns.shape[1] < 2:
            raise OptimizationError("Optimization requires returns for at least two assets.")
        clean = returns.replace([np.inf, -np.inf], np.nan).dropna(how="any")
        if len(clean) < 20:
            raise OptimizationError("Optimization requires at least 20 complete observations.")
        if (clean.std() <= 1e-12).any():
            raise OptimizationError("One or more assets have no measurable price variation.")
        return clean

    @staticmethod
    def portfolio_statistics(
        weights: np.ndarray,
        annual_returns: np.ndarray,
        annual_covariance: np.ndarray,
        risk_free_rate: float,
    ) -> tuple[float, float, float]:
        expected_return = float(weights @ annual_returns)
        variance = float(weights.T @ annual_covariance @ weights)
        volatility = float(np.sqrt(max(variance, 0.0)))
        sharpe = (
            (expected_return - risk_free_rate) / volatility
            if volatility > 1e-12
            else np.nan
        )
        return expected_return, volatility, float(sharpe)

    def optimize(self, returns: pd.DataFrame) -> OptimizationResult:
        returns = self._validate_returns(returns)
        annual_returns = (returns.mean() * TRADING_DAYS).to_numpy()
        annual_covariance = (returns.cov() * TRADING_DAYS).to_numpy()
        asset_count = returns.shape[1]
        initial_weights = np.full(asset_count, 1.0 / asset_count)

        def negative_sharpe(weights: np.ndarray) -> float:
            _, volatility, sharpe = self.portfolio_statistics(
                weights, annual_returns, annual_covariance, self.risk_free_rate
            )
            return 1e6 if volatility <= 1e-12 or not np.isfinite(sharpe) else -sharpe

        result = minimize(
            negative_sharpe,
            initial_weights,
            method="SLSQP",
            bounds=[(0.0, 1.0)] * asset_count,
            constraints={"type": "eq", "fun": lambda weights: weights.sum() - 1.0},
            options={"maxiter": 1_000, "ftol": 1e-12},
        )
        if not result.success or not np.all(np.isfinite(result.x)):
            raise OptimizationError(f"Portfolio optimization failed: {result.message}")

        weights = np.clip(result.x, 0.0, 1.0)
        weights[weights < 1e-7] = 0.0
        weights /= weights.sum()
        expected_return, volatility, sharpe = self.portfolio_statistics(
            weights, annual_returns, annual_covariance, self.risk_free_rate
        )
        return OptimizationResult(
            weights=pd.Series(weights, index=returns.columns, name="Weight"),
            expected_annual_return=expected_return,
            annual_volatility=volatility,
            sharpe_ratio=sharpe,
        )

    def calculate_frontier(
        self, returns: pd.DataFrame, number_of_points: int = 45
    ) -> pd.DataFrame:
        """Calculate the long-only efficient upper branch.

        The full minimum-variance opportunity set contains an inefficient lower
        branch below the global minimum-variance portfolio. Connecting both
        branches after sorting by volatility creates a zigzag. The efficient
        frontier therefore starts at the global minimum-variance portfolio and
        increases target return monotonically toward the highest-return asset.
        """
        returns = self._validate_returns(returns)
        annual_returns = (returns.mean() * TRADING_DAYS).to_numpy()
        annual_covariance = (returns.cov() * TRADING_DAYS).to_numpy()
        asset_count = returns.shape[1]
        initial_weights = np.full(asset_count, 1.0 / asset_count)

        variance = lambda weights: float(weights.T @ annual_covariance @ weights)
        fully_invested = {"type": "eq", "fun": lambda weights: weights.sum() - 1.0}

        minimum_variance = minimize(
            variance,
            initial_weights,
            method="SLSQP",
            bounds=[(0.0, 1.0)] * asset_count,
            constraints=fully_invested,
            options={"maxiter": 1_000, "ftol": 1e-12},
        )
        if not minimum_variance.success:
            raise OptimizationError(
                "The global minimum-variance portfolio could not be calculated."
            )

        minimum_variance_weights = np.clip(minimum_variance.x, 0.0, 1.0)
        minimum_variance_weights /= minimum_variance_weights.sum()
        minimum_frontier_return = float(minimum_variance_weights @ annual_returns)
        maximum_frontier_return = float(annual_returns.max())
        targets = np.linspace(
            minimum_frontier_return, maximum_frontier_return, number_of_points
        )
        points: list[dict[str, float]] = []
        next_initial_weights = minimum_variance_weights

        for target in targets:
            result = minimize(
                variance,
                next_initial_weights,
                method="SLSQP",
                bounds=[(0.0, 1.0)] * asset_count,
                constraints=[
                    fully_invested,
                    {
                        "type": "eq",
                        "fun": lambda weights, target=target: weights @ annual_returns
                        - target,
                    },
                ],
                options={"maxiter": 1_000, "ftol": 1e-12},
            )
            if result.success:
                next_initial_weights = result.x
                expected_return, volatility, sharpe = self.portfolio_statistics(
                    result.x, annual_returns, annual_covariance, self.risk_free_rate
                )
                points.append(
                    {
                        "Annualized Return": expected_return,
                        "Annualized Volatility": volatility,
                        "Sharpe Ratio": sharpe,
                    }
                )

        if not points:
            raise OptimizationError("The efficient frontier could not be calculated.")

        frontier = (
            pd.DataFrame(points)
            .sort_values("Annualized Return")
            .drop_duplicates(subset="Annualized Return")
            .reset_index(drop=True)
        )

        # Numerical tolerance in SLSQP can occasionally create a backwards
        # volatility step. Keep only the monotonic, non-dominated sequence.
        monotonic_rows: list[int] = []
        highest_volatility = -np.inf
        for row_index, volatility in frontier["Annualized Volatility"].items():
            if volatility >= highest_volatility:
                monotonic_rows.append(row_index)
                highest_volatility = max(highest_volatility, float(volatility))

        efficient_frontier = frontier.loc[monotonic_rows].reset_index(drop=True)
        if len(efficient_frontier) < 2:
            raise OptimizationError("The efficient frontier has too few valid points.")
        return efficient_frontier
