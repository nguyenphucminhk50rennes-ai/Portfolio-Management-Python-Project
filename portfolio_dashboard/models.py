"""Financial domain models used by the application."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

import numpy as np
import pandas as pd

from .exceptions import InputValidationError


@dataclass
class Asset:
    """A generic tradeable financial asset."""

    ticker: str

    def __post_init__(self) -> None:
        self.ticker = self.ticker.strip().upper()
        if not self.ticker:
            raise InputValidationError("An asset ticker cannot be empty.")


@dataclass
class Stock(Asset):
    """A listed equity with an optional adjusted closing-price history."""

    price_data: pd.Series | None = None

    def set_price_data(self, prices: pd.Series) -> None:
        if prices.empty:
            raise InputValidationError(f"No price history was supplied for {self.ticker}.")
        self.price_data = prices.astype(float).rename(self.ticker)


@dataclass(init=False)
class Portfolio:
    """A collection of stocks and the capital assigned to them."""

    stocks: list[Stock]
    initial_capital: float
    weights: pd.Series | None

    def __init__(self, tickers: Iterable[str], initial_capital: float) -> None:
        normalized = [str(ticker).strip().upper() for ticker in tickers]
        normalized = list(dict.fromkeys(ticker for ticker in normalized if ticker))
        if not normalized:
            raise InputValidationError("The portfolio must contain at least one ticker.")
        if not np.isfinite(initial_capital) or initial_capital <= 0:
            raise InputValidationError("Initial capital must be greater than zero.")

        self.stocks = [Stock(ticker) for ticker in normalized]
        self.initial_capital = float(initial_capital)
        self.weights = None

    @property
    def tickers(self) -> list[str]:
        return [stock.ticker for stock in self.stocks]

    def attach_prices(self, prices: pd.DataFrame) -> None:
        missing = [ticker for ticker in self.tickers if ticker not in prices.columns]
        if missing:
            raise InputValidationError(
                "Price data is missing for: " + ", ".join(missing)
            )
        for stock in self.stocks:
            stock.set_price_data(prices[stock.ticker])

    def set_weights(self, weights: pd.Series | np.ndarray) -> None:
        series = (
            weights.reindex(self.tickers).astype(float)
            if isinstance(weights, pd.Series)
            else pd.Series(weights, index=self.tickers, dtype=float)
        )
        if len(series) != len(self.tickers) or series.isna().any():
            raise InputValidationError("Every portfolio asset must have a valid weight.")
        if (series < -1e-8).any() or not np.isclose(series.sum(), 1.0, atol=1e-6):
            raise InputValidationError(
                "Portfolio weights must be non-negative and add up to 100%."
            )
        self.weights = series.clip(lower=0.0)


@dataclass(init=False)
class OptimizedPortfolio(Portfolio):
    """A portfolio enriched with statistics from an optimization run."""

    expected_annual_return: float = field(default=0.0)
    annual_volatility: float = field(default=0.0)
    sharpe_ratio: float = field(default=0.0)

    def __init__(
        self,
        tickers: Iterable[str],
        initial_capital: float,
        weights: pd.Series | np.ndarray,
        expected_annual_return: float,
        annual_volatility: float,
        sharpe_ratio: float,
    ) -> None:
        super().__init__(tickers, initial_capital)
        self.set_weights(weights)
        self.expected_annual_return = float(expected_annual_return)
        self.annual_volatility = float(annual_volatility)
        self.sharpe_ratio = float(sharpe_ratio)
