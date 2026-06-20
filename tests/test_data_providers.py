from datetime import date

import pandas as pd
import pytest

from portfolio_dashboard.data_providers import DataProvider, MockDataProvider
from portfolio_dashboard.exceptions import DataProviderError


TICKERS = ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN"]


def test_mock_provider_is_deterministic_and_complete() -> None:
    provider = MockDataProvider(seed=7)
    first = provider.get_data(TICKERS, date(2023, 1, 1), date(2024, 1, 1))
    second = provider.get_data(TICKERS, date(2023, 1, 1), date(2024, 1, 1))

    pd.testing.assert_frame_equal(first, second)
    assert list(first.columns) == TICKERS
    assert not first.isna().any().any()
    assert (first > 0).all().all()


def test_clean_prices_rejects_missing_ticker() -> None:
    prices = pd.DataFrame(
        {"AAPL": range(1, 41)}, index=pd.bdate_range("2024-01-01", periods=40)
    )
    with pytest.raises(DataProviderError, match="MSFT"):
        DataProvider.clean_prices(prices, ["AAPL", "MSFT"])


def test_mock_provider_rejects_short_period() -> None:
    with pytest.raises(DataProviderError, match="30 business days"):
        MockDataProvider().get_data(TICKERS, date(2024, 1, 1), date(2024, 1, 10))
