from datetime import date

import numpy as np
import pandas as pd
import pytest

from portfolio_dashboard.data_providers import MockDataProvider
from portfolio_dashboard.exceptions import InputValidationError
from portfolio_dashboard.management import TransactionPortfolioManager


def demo_transactions() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Transaction Date": date(2023, 7, 3),
                "Ticker": "AAPL",
                "Type": "Buy",
                "Amount": 2_000.0,
                "Price": np.nan,
                "Quantity": np.nan,
            },
            {
                "Transaction Date": date(2023, 9, 15),
                "Ticker": "MSFT",
                "Type": "Buy",
                "Amount": 3_000.0,
                "Price": np.nan,
                "Quantity": np.nan,
            },
            {
                "Transaction Date": date(2024, 3, 11),
                "Ticker": "AAPL",
                "Type": "Sell",
                "Amount": 900.0,
                "Price": np.nan,
                "Quantity": 4.0,
            },
            {
                "Transaction Date": date(2024, 6, 3),
                "Ticker": "NVDA",
                "Type": "Buy",
                "Amount": 2_500.0,
                "Price": np.nan,
                "Quantity": np.nan,
            },
        ]
    )


def test_transaction_manager_builds_complete_result() -> None:
    manager = TransactionPortfolioManager(
        MockDataProvider(seed=84), data_source="Demo Transaction Data"
    )
    result = manager.analyze(
        demo_transactions(),
        start_date=date(2023, 6, 20),
        end_date=date(2025, 6, 19),
        valuation_date=date(2025, 6, 19),
    )

    assert result.metrics["Total Invested"] == 7_500.0
    assert result.metrics["Portfolio Value"] > 0
    assert not result.portfolio_values.empty
    assert not result.benchmark_values.empty
    assert set(result.holding_positions["Ticker"]) == {"AAPL", "MSFT", "NVDA"}
    assert np.isclose(result.allocation.sum(), 1.0)
    assert len(result.transactions) == 4


def test_status_is_derived_from_net_quantity() -> None:
    transactions = pd.DataFrame(
        [
            {
                "Transaction Date": date(2023, 7, 3),
                "Ticker": "AAPL",
                "Type": "Buy",
                "Amount": 1_000.0,
                "Price": 100.0,
                "Quantity": 10.0,
            },
            {
                "Transaction Date": date(2024, 9, 2),
                "Ticker": "AAPL",
                "Type": "Sell",
                "Amount": 1_200.0,
                "Price": 120.0,
                "Quantity": 10.0,
            },
        ]
    )
    result = TransactionPortfolioManager(
        MockDataProvider(), data_source="Demo Transaction Data"
    ).analyze(
        transactions,
        date(2023, 6, 20),
        date(2025, 6, 19),
        date(2025, 6, 19),
    )

    assert result.holding_positions.empty
    assert list(result.closed_positions["Ticker"]) == ["AAPL"]
    assert result.closed_positions.iloc[0]["Status"] == "Closed"


def test_manager_rejects_overselling() -> None:
    transactions = demo_transactions()
    transactions.loc[len(transactions)] = {
        "Transaction Date": date(2024, 9, 2),
        "Ticker": "MSFT",
        "Type": "Sell",
        "Amount": 3_200.0,
        "Price": np.nan,
        "Quantity": 300.0,
    }
    with pytest.raises(InputValidationError, match="exceeds the current holding"):
        TransactionPortfolioManager(
            MockDataProvider(), data_source="Demo Transaction Data"
        ).analyze(
            transactions,
            date(2023, 6, 20),
            date(2025, 6, 19),
            date(2025, 6, 19),
        )


def test_manager_rejects_invalid_amount() -> None:
    transactions = demo_transactions()
    transactions.loc[0, "Amount"] = 0
    with pytest.raises(InputValidationError, match="greater than zero"):
        TransactionPortfolioManager(MockDataProvider()).analyze(
            transactions,
            date(2023, 6, 20),
            date(2025, 6, 19),
            date(2025, 6, 19),
        )
