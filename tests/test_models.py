import numpy as np
import pandas as pd
import pytest

from portfolio_dashboard.exceptions import InputValidationError
from portfolio_dashboard.models import Asset, Portfolio, Stock


def test_asset_normalizes_ticker() -> None:
    asset = Asset(" aapl ")
    assert asset.ticker == "AAPL"


def test_stock_inherits_from_asset() -> None:
    assert isinstance(Stock("MSFT"), Asset)


def test_portfolio_removes_duplicate_tickers() -> None:
    portfolio = Portfolio(["aapl", "AAPL", "msft"], 10_000)
    assert portfolio.tickers == ["AAPL", "MSFT"]


def test_portfolio_validates_weights() -> None:
    portfolio = Portfolio(["AAPL", "MSFT"], 10_000)
    portfolio.set_weights(pd.Series({"AAPL": 0.6, "MSFT": 0.4}))
    assert np.isclose(portfolio.weights.sum(), 1.0)

    with pytest.raises(InputValidationError, match="add up"):
        portfolio.set_weights([0.6, 0.6])


def test_portfolio_rejects_non_positive_capital() -> None:
    with pytest.raises(InputValidationError, match="greater than zero"):
        Portfolio(["AAPL"], 0)
