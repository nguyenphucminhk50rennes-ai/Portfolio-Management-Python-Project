"""Portfolio performance and risk metric calculations."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .optimizer import TRADING_DAYS


class MetricCalculator:
    """Calculate annualized and realized portfolio statistics."""

    def __init__(self, risk_free_rate: float = 0.02) -> None:
        self.risk_free_rate = float(risk_free_rate)

    @staticmethod
    def calculate_annualized_return(daily_returns: pd.Series) -> float:
        return float(daily_returns.mean() * TRADING_DAYS)

    @staticmethod
    def calculate_volatility(daily_returns: pd.Series) -> float:
        return float(daily_returns.std(ddof=1) * np.sqrt(TRADING_DAYS))

    @staticmethod
    def calculate_sharpe_ratio(
        annual_return: float, volatility: float, risk_free_rate: float
    ) -> float:
        if volatility <= 1e-12:
            return np.nan
        return float((annual_return - risk_free_rate) / volatility)

    @staticmethod
    def calculate_max_drawdown(portfolio_values: pd.Series) -> float:
        running_peak = portfolio_values.cummax()
        drawdowns = portfolio_values / running_peak - 1.0
        return float(drawdowns.min())

    @staticmethod
    def portfolio_daily_returns(
        asset_returns: pd.DataFrame, weights: pd.Series
    ) -> pd.Series:
        aligned_weights = weights.reindex(asset_returns.columns)
        return asset_returns.dot(aligned_weights).rename("Portfolio Return")

    @staticmethod
    def portfolio_value_series(
        prices: pd.DataFrame, weights: pd.Series, initial_capital: float
    ) -> tuple[pd.Series, pd.Series]:
        asset_returns = prices.pct_change().dropna(how="any")
        portfolio_returns = MetricCalculator.portfolio_daily_returns(
            asset_returns, weights
        )
        grown_values = initial_capital * (1.0 + portfolio_returns).cumprod()
        initial_value = pd.Series(
            [float(initial_capital)], index=[prices.index[0]], name="Portfolio Value"
        )
        values = pd.concat([initial_value, grown_values.rename("Portfolio Value")])
        return portfolio_returns, values

    def calculate_all(
        self,
        portfolio_returns: pd.Series,
        portfolio_values: pd.Series,
        initial_capital: float,
    ) -> dict[str, float]:
        annual_return = self.calculate_annualized_return(portfolio_returns)
        volatility = self.calculate_volatility(portfolio_returns)
        final_value = float(portfolio_values.iloc[-1])
        cumulative_return = final_value / initial_capital - 1.0
        return {
            "Annualized Return": annual_return,
            "Annualized Volatility": volatility,
            "Sharpe Ratio": self.calculate_sharpe_ratio(
                annual_return, volatility, self.risk_free_rate
            ),
            "Cumulative Return": cumulative_return,
            "Profit": final_value - initial_capital,
            "Final Portfolio Value": final_value,
            "Max Drawdown": self.calculate_max_drawdown(portfolio_values),
        }
