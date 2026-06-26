# Financial Portfolio Management Dashboard

An interactive, object-oriented Python application with two complementary workflows: transaction-based portfolio tracking and long-only maximum-Sharpe portfolio optimization.

The interface and codebase are written entirely in English. A deterministic offline data source is included, so the complete dashboard can be demonstrated without internet access.

## Features

- Opens with **Portfolio Management**, where users can enter transactions manually, upload CSV data, or run a deterministic offline demonstration.
- Derives Holding and Closed status automatically from validated Buy and Sell quantities.
- Reconstructs portfolio value, invested capital, and an SPY benchmark through time.
- Reports total invested, portfolio value, total return, annualized return, volatility, Sharpe ratio, and maximum drawdown.
- Shows asset contribution, current allocation, open/closed positions, and validated transaction history.
- Provides **Portfolio Optimization** as the second tab for planning a long-only maximum-Sharpe allocation.
- Accepts five or more stock tickers, a date range, initial capital, and an annual risk-free rate in the optimization workflow.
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
flowchart TD
    A[Portfolio Management] --> B[Manual, CSV, or demo transactions]
    B --> C[Validate and resolve price or quantity]
    C --> D[Reconstruct holdings and portfolio value]
    D --> E[Performance, benchmark, positions, and history]
    F[Portfolio Optimization] --> G[Tickers and assumptions]
    G --> H[Expected return and covariance]
    H --> I[Maximum-Sharpe allocation and efficient frontier]
```

Tab 1, **Portfolio Management**, is a tracking tool based on transactions. Tab 2, **Portfolio Optimization**, is a planning tool based on historical return and covariance estimates.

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
| `TransactionPortfolioManager` | Validates transactions, reconstructs daily holdings, and calculates management metrics. |
| `PortfolioManagementResult` | Carries portfolio values, benchmark data, positions, allocation, and transaction history to the UI. |
| `PortfolioManagementDashboard` | Renders manual, CSV, and demo transaction workflows in the first tab. |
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
│   ├── management.py
│   ├── management_ui.py
│   ├── metrics.py
│   ├── models.py
│   └── optimizer.py
├── sample_data/
│   └── transactions.csv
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

Streamlit will normally open `http://localhost:8501` in a browser. Start with **Demo Transaction Data** in Portfolio Management or **Demo data (offline)** in Portfolio Optimization for a reproducible demonstration.

## Transaction CSV format

The CSV uploader accepts these columns. `Price` and `Quantity` are optional when the missing value can be derived or fetched.

```csv
Transaction Date,Ticker,Type,Amount,Price,Quantity
2023-07-01,AAPL,Buy,2000,190,10.52
2023-09-15,MSFT,Buy,3000,330,9.09
2024-03-10,AAPL,Sell,1000,220,4.54
2024-06-01,NVDA,Buy,2500,120,20.83
```

A ready-to-upload example is included at `sample_data/transactions.csv`.

## Run the tests

```bash
pytest
```

The test suite covers model validation, deterministic sample data, transaction accounting, automatic position status, overselling protection, portfolio optimization, metrics, and both offline analysis workflows.

## Transaction accounting rules

- Every Buy is treated as an external capital contribution and increases invested capital.
- A Sell does not change invested capital; its proceeds remain inside the reconstructed portfolio.
- Net quantity equals total bought quantity minus total sold quantity.
- A positive net quantity is a Holding; a zero net quantity is a Closed position; a negative result is rejected.
- Portfolio value equals remaining cash plus the market value of all open quantities.
- The SPY benchmark receives the same external Buy contributions on the same effective market dates.
- Daily portfolio returns remove external contributions before calculating annualized return, volatility, Sharpe ratio, and maximum drawdown.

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
