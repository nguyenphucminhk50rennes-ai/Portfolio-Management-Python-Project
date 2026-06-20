from datetime import date

import numpy as np

from portfolio_dashboard.analysis import PortfolioAnalysisService
from portfolio_dashboard.data_providers import MockDataProvider


def test_full_offline_analysis_workflow() -> None:
    service = PortfolioAnalysisService(MockDataProvider(), 0.04, "test data")
    result = service.analyze(
        ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN"],
        date(2022, 1, 1),
        date(2024, 1, 1),
        10_000,
    )

    assert result.data_source == "test data"
    assert result.portfolio.weights is not None
    assert np.isclose(result.portfolio.weights.sum(), 1.0)
    assert result.portfolio_values.iloc[0] == 10_000
    assert result.metrics["Final Portfolio Value"] == result.portfolio_values.iloc[-1]
    assert len(result.efficient_frontier) > 0
