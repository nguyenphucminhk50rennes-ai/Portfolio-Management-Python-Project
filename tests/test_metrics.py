import numpy as np
import pandas as pd

from portfolio_dashboard.metrics import MetricCalculator


def test_max_drawdown() -> None:
    values = pd.Series([100.0, 120.0, 90.0, 99.0, 130.0])
    drawdown = MetricCalculator.calculate_max_drawdown(values)
    assert np.isclose(drawdown, -0.25)


def test_portfolio_value_compounds_daily_returns() -> None:
    dates = pd.bdate_range("2024-01-01", periods=4)
    prices = pd.DataFrame(
        {
            "AAA": [100.0, 110.0, 121.0, 133.1],
            "BBB": [100.0, 100.0, 100.0, 100.0],
        },
        index=dates,
    )
    weights = pd.Series({"AAA": 0.5, "BBB": 0.5})
    returns, values = MetricCalculator.portfolio_value_series(prices, weights, 1_000)

    assert len(returns) == 3
    assert np.isclose(values.iloc[-1], 1_000 * (1.05**3))


def test_calculate_all_includes_requested_metrics() -> None:
    returns = pd.Series([0.01, -0.005, 0.012, 0.002])
    values = 10_000 * (1 + returns).cumprod()
    values = pd.concat([pd.Series([10_000.0]), values], ignore_index=True)
    metrics = MetricCalculator(0.02).calculate_all(returns, values, 10_000)

    assert set(metrics) == {
        "Annualized Return",
        "Annualized Volatility",
        "Sharpe Ratio",
        "Cumulative Return",
        "Profit",
        "Final Portfolio Value",
        "Max Drawdown",
    }
