"""Market-data provider abstractions and implementations."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, timedelta
import hashlib
from typing import Sequence

import numpy as np
import pandas as pd

from .exceptions import DataProviderError


class DataProvider(ABC):
    """Abstract interface for adjusted stock price providers."""

    @abstractmethod
    def get_data(
        self, tickers: Sequence[str], start_date: date, end_date: date
    ) -> pd.DataFrame:
        """Return a clean price matrix indexed by trading date."""

    @staticmethod
    def clean_prices(prices: pd.DataFrame, tickers: Sequence[str]) -> pd.DataFrame:
        """Normalize columns and retain dates shared by every requested asset."""
        if prices is None or prices.empty:
            raise DataProviderError("The data provider returned no prices.")

        cleaned = prices.copy()
        cleaned.columns = [str(column).strip().upper() for column in cleaned.columns]
        cleaned = cleaned.loc[:, ~cleaned.columns.duplicated()]
        cleaned = cleaned.apply(pd.to_numeric, errors="coerce")
        cleaned = cleaned.replace([np.inf, -np.inf], np.nan).sort_index()
        cleaned = cleaned[~cleaned.index.duplicated(keep="last")]

        requested = [ticker.upper() for ticker in tickers]
        missing = [ticker for ticker in requested if ticker not in cleaned.columns]
        if missing:
            raise DataProviderError(
                "No usable price history was found for: " + ", ".join(missing)
            )

        cleaned = cleaned[requested].ffill(limit=3).dropna(how="any")
        if len(cleaned) < 30:
            raise DataProviderError(
                "At least 30 shared trading days are required for a reliable analysis."
            )
        if (cleaned <= 0).any().any():
            raise DataProviderError("Price history contains zero or negative values.")
        return cleaned.astype(float)


class YahooFinanceProvider(DataProvider):
    """Download adjusted closing prices from Yahoo Finance using yfinance."""

    def get_data(
        self, tickers: Sequence[str], start_date: date, end_date: date
    ) -> pd.DataFrame:
        try:
            import yfinance as yf
        except ImportError as exc:  # pragma: no cover - depends on installation
            raise DataProviderError(
                "yfinance is not installed. Install the project dependencies first."
            ) from exc

        try:
            # Yahoo treats the end date as exclusive, so include one extra day.
            downloaded = yf.download(
                tickers=list(tickers),
                start=start_date.isoformat(),
                end=(end_date + timedelta(days=1)).isoformat(),
                auto_adjust=True,
                progress=False,
                threads=True,
                group_by="column",
            )
        except Exception as exc:  # pragma: no cover - network-dependent
            raise DataProviderError(f"Yahoo Finance request failed: {exc}") from exc

        if downloaded.empty:
            raise DataProviderError(
                "Yahoo Finance returned no data. Check the tickers, dates, and connection."
            )

        if isinstance(downloaded.columns, pd.MultiIndex):
            first_level = downloaded.columns.get_level_values(0)
            price_field = "Close" if "Close" in first_level else "Adj Close"
            if price_field not in first_level:
                raise DataProviderError("Yahoo Finance response has no closing-price field.")
            prices = downloaded[price_field]
        else:
            price_field = "Close" if "Close" in downloaded.columns else "Adj Close"
            if price_field not in downloaded.columns:
                raise DataProviderError("Yahoo Finance response has no closing-price field.")
            prices = downloaded[[price_field]].rename(columns={price_field: tickers[0]})

        if isinstance(prices, pd.Series):
            prices = prices.to_frame(name=tickers[0])
        return self.clean_prices(prices, tickers)


class MockDataProvider(DataProvider):
    """Create deterministic, correlated sample prices for offline demonstrations."""

    def __init__(self, seed: int = 42) -> None:
        self.seed = seed

    def get_data(
        self, tickers: Sequence[str], start_date: date, end_date: date
    ) -> pd.DataFrame:
        dates = pd.bdate_range(start=start_date, end=end_date)
        if len(dates) < 30:
            raise DataProviderError(
                "The selected period must contain at least 30 business days."
            )

        tickers = [ticker.upper() for ticker in tickers]
        digest = hashlib.sha256("|".join(tickers).encode("utf-8")).digest()
        ticker_seed = int.from_bytes(digest[:4], "little")
        rng = np.random.default_rng(self.seed + ticker_seed)

        count = len(tickers)
        market_factor = rng.normal(0.00035, 0.009, size=(len(dates), 1))
        idiosyncratic = rng.normal(0.0, 0.010, size=(len(dates), count))
        betas = np.linspace(0.75, 1.25, count)
        annual_drifts = np.linspace(0.07, 0.18, count) / 252
        daily_returns = annual_drifts + market_factor * betas + idiosyncratic
        daily_returns = np.clip(daily_returns, -0.18, 0.18)

        starting_prices = 70.0 + 25.0 * np.arange(count)
        price_paths = starting_prices * np.cumprod(1.0 + daily_returns, axis=0)
        prices = pd.DataFrame(price_paths, index=dates, columns=tickers)
        prices.index.name = "Date"
        return self.clean_prices(prices, tickers)
