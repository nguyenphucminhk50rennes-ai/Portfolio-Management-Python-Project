# Financial Portfolio Management Dashboard

An interactive, object-oriented Python application that downloads stock prices, optimizes a long-only portfolio for the maximum Sharpe ratio, and simulates its historical performance.

The interface and codebase are written entirely in English. A deterministic offline data source is included, so the complete dashboard can be demonstrated without internet access.

## Features

- Accepts five or more stock tickers, a date range, initial capital, and an annual risk-free rate.
- Uses an accessible light interface built around the `#001949`, `#5569D2`, `#8D9AC5`, `#FFC2B8`, and `#E17A8D` design palette.
- Keeps the analysis workflow explicit: configure assumptions, select tickers, and then run the portfolio analysis.
- Retrieves adjusted closing prices from Yahoo Finance or generates reproducible demo prices.
- Cleans missing data and aligns all stocks to shared trading dates.
- Calculates daily returns, annualized expected returns, and the annualized covariance matrix.
- Maximizes the Sharpe ratio with these constraints:
  - every weight is greater than or equal to zero;
  - all weights add up to 100%;
  - short selling is not permitted.
- Displays optimized weights as a table and doughnut chart.
- Reports annualized return, annualized volatility, Sharpe ratio, cumulative return, profit, final value, and maximum drawdown.
- Charts stock prices, simulated portfolio value, and the efficient frontier.
- Shows normalized asset performance and a detailed holdings table alongside the optimized allocation.
- Exports the portfolio history as CSV.
- Includes automated unit and integration tests.

## Screens and workflow

```mermaid
flowchart LR
    A[User inputs] --> B[Data provider]
    B --> C[Clean price matrix]
    C --> D[Calculate daily returns]
    D --> E[Estimate return and covariance]
    E --> F[Maximum-Sharpe optimization]
    F --> G[Portfolio simulation]
    G --> H[Metrics, charts, and export]
```

The dashboard is organized into five visual areas:

1. Portfolio assumptions and ticker selection.
2. Final value, annualized return, Sharpe ratio, and maximum drawdown.
3. Portfolio performance and optimal allocation.
4. Normalized asset performance and holdings.
5. A single-blue efficient frontier with the maximum-Sharpe portfolio highlighted.

## Object-oriented design

| Class | Responsibility |
|---|---|
| `Asset` | Base model for a financial asset and normalized ticker. |
| `Stock` | Inherits from `Asset` and stores price history. |
| `DataProvider` | Abstract interface for market-data sources. |
| `YahooFinanceProvider` | Retrieves live adjusted prices through `yfinance`. |
| `MockDataProvider` | Generates correlated, deterministic prices for offline use. |
| `Portfolio` | Owns stocks, initial capital, and validated weights. |
| `OptimizedPortfolio` | Inherits from `Portfolio` and stores optimization statistics. |
| `PortfolioOptimizer` | Abstract interface for optimization strategies. |
| `EfficientFrontierOptimizer` | Finds maximum-Sharpe weights and frontier points with SciPy. |
| `MetricCalculator` | Calculates performance, risk, and value-series metrics. |
| `PortfolioAnalysisService` | Coordinates the complete analysis workflow. |
| `DashboardApp` | Collects input and renders the Streamlit user interface. |

This separation makes the data source and optimization strategy replaceable without changing the dashboard.

## Project structure

```text
.
├── app.py
├── portfolio_dashboard/
│   ├── __init__.py
│   ├── analysis.py
│   ├── data_providers.py
│   ├── exceptions.py
│   ├── metrics.py
│   ├── models.py
│   └── optimizer.py
├── tests/
├── .streamlit/config.toml
├── pyproject.toml
└── requirements.txt
```

## Installation

Python 3.10 or newer is required.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the dashboard

```bash
streamlit run app.py
```

Streamlit will normally open `http://localhost:8501` in a browser. Keep **Demo data (offline)** selected for a reproducible demonstration, or choose **Yahoo Finance (live)** for market data.

## Run the tests

```bash
pytest
```

The test suite covers model validation, deterministic sample data, portfolio optimization, metrics, and the full offline analysis workflow.

## Financial formulas

For price \(P_t\), the daily return is:

```text
r_t = P_t / P_(t-1) - 1
```

Expected annual return and annualized covariance use 252 trading days:

```text
annual return = mean(daily returns) × 252
annual covariance = covariance(daily returns) × 252
```

For weight vector \(w\), annual return, volatility, and Sharpe ratio are:

```text
portfolio return = wᵀ μ
portfolio volatility = sqrt(wᵀ Σ w)
Sharpe ratio = (portfolio return - risk-free rate) / portfolio volatility
```

Historical portfolio value is simulated with daily compounding:

```text
portfolio daily return = asset daily returns · weights
value_t = initial capital × cumulative product(1 + portfolio daily return)
```

Maximum drawdown is the largest percentage decline from a prior running peak.

## Important assumptions

- The optimized weights are estimated from the same historical period used for the simulation. The result is an explanatory backtest, not an out-of-sample forecast.
- The performance series assumes daily rebalancing to constant weights.
- Fees, taxes, bid/ask spread, market impact, and slippage are excluded.
- Yahoo Finance availability and ticker coverage depend on its upstream service.
- This project is for education and analysis, not investment advice.
