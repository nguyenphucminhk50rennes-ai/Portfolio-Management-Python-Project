from datetime import date

import numpy as np

from portfolio_dashboard.data_providers import MockDataProvider
from portfolio_dashboard.optimizer import EfficientFrontierOptimizer


TICKERS = ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN"]


def sample_returns():
    prices = MockDataProvider().get_data(
        TICKERS, date(2021, 1, 1), date(2024, 1, 1)
    )
    return prices.pct_change().dropna()


def test_optimizer_produces_valid_long_only_weights() -> None:
    result = EfficientFrontierOptimizer(risk_free_rate=0.04).optimize(sample_returns())

    assert np.isclose(result.weights.sum(), 1.0, atol=1e-6)
    assert (result.weights >= 0).all()
    assert (result.weights <= 1).all()
    assert np.isfinite(result.sharpe_ratio)
    assert result.annual_volatility > 0


def test_efficient_frontier_contains_valid_points() -> None:
    frontier = EfficientFrontierOptimizer().calculate_frontier(
        sample_returns(), number_of_points=12
    )

    assert len(frontier) >= 5
    assert {
        "Annualized Return",
        "Annualized Volatility",
        "Sharpe Ratio",
    }.issubset(frontier.columns)
    assert (frontier["Annualized Volatility"] > 0).all()
    assert frontier["Annualized Return"].is_monotonic_increasing
    assert frontier["Annualized Volatility"].is_monotonic_increasing
