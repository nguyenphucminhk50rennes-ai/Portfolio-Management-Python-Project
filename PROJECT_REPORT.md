# Financial Portfolio Management Dashboard

## Project Report

**Course:** Intro to Python  
**Project:** Financial Portfolio Management Dashboard  
**Team:** Team 1  
**Team members:** *Add the names and student numbers of all team members here*  
**Academic year:** *Add the academic year here*

---

## Executive Summary

The Financial Portfolio Management Dashboard is an object-oriented Python application that helps users perform two related but fundamentally different portfolio tasks. The first task, **Portfolio Management**, reconstructs and evaluates an existing portfolio from a history of Buy and Sell transactions. The second task, **Portfolio Optimization**, uses historical price data and modern portfolio theory to propose a long-only asset allocation with the highest estimated Sharpe ratio.

The application is implemented with Streamlit and is divided into two tabs so that users can clearly distinguish portfolio tracking from portfolio planning. The Portfolio Management tab accepts manual transactions, an uploaded CSV file, or deterministic demonstration data. It validates each transaction, reconstructs daily holdings and cash movements, evaluates current and closed positions, compares the portfolio with an SPY benchmark, and calculates performance and risk indicators. The Portfolio Optimization tab accepts at least five stock tickers, a time range, initial capital, a risk-free rate, and a market-data source. It downloads or generates price histories, calculates daily returns and an annualized covariance matrix, solves a constrained maximum-Sharpe optimization problem, and displays the efficient frontier and the resulting portfolio allocation.

The project was designed around separation of concerns. Financial models, data providers, optimization logic, metric calculations, application services, and user-interface components are placed in separate modules. Abstract base classes make the market-data source and optimization strategy replaceable. Dataclasses provide clear result objects for transferring calculated data to the interface. Domain-specific exceptions separate expected user or data errors from unexpected system errors.

The current codebase contains 18 automated tests covering object models, data cleaning, deterministic offline data, transaction accounting, position status, portfolio metrics, constrained optimization, the efficient frontier, and the complete offline workflows. The dashboard also includes input validation and readable error messages for common situations such as missing columns, invalid dates, non-positive amounts, overselling, insufficient market history, unavailable tickers, and infeasible optimization data.

---

## Table of Contents

1. [Problem Statement & Project Objectives](#1-problem-statement--project-objectives)
2. [Main Application Structure](#2-main-application-structure)
3. [Portfolio Management Workflow, OOD, Input and Output](#3-portfolio-management-workflow-ood-input-and-output)
4. [Portfolio Optimization Workflow, OOD, Input and Output](#4-portfolio-optimization-workflow-ood-input-and-output)
5. [Testing and Error Handling](#5-testing-and-error-handling)

---

# 1. Problem Statement & Project Objectives

## 1.1 Background

Investment portfolios are usually discussed from two perspectives. The first perspective is **portfolio management**, which asks what the investor currently owns, how the positions were created, how much capital has been invested, how the portfolio value has changed, and how much risk has been experienced. The second perspective is **portfolio optimization**, which asks how capital could be allocated among multiple assets to achieve a more attractive relationship between expected return and risk.

These questions are often handled by separate spreadsheets, websites, or calculation scripts. A spreadsheet can record transactions but becomes difficult to maintain when the number of transactions grows. A simple return calculator may show profit but ignore volatility, drawdown, diversification, and external cash contributions. An optimizer can produce weights but may not explain the difference between an optimized backtest and the investor's real transaction-based portfolio. Consequently, users can easily confuse historical tracking with forward-looking portfolio planning.

The project addresses this problem through one dashboard with two clearly separated workflows. Portfolio Management is transaction-based and answers **“What happened to the portfolio that the user actually built?”** Portfolio Optimization is price-history-based and answers **“What long-only allocation would have maximized the estimated historical Sharpe ratio under the selected assumptions?”**

## 1.2 Problem Statement

The central problem is to design an accessible Python application that can transform raw financial inputs into understandable portfolio information while maintaining correct financial logic, reliable validation, and a modular object-oriented structure.

More specifically, the application must solve the following issues:

1. Transaction data may be incomplete or inconsistent. Dates, tickers, transaction types, prices, quantities, and amounts need to be normalized and validated before any calculation is performed.
2. A portfolio with multiple Buy and Sell transactions cannot be evaluated correctly by simply comparing the total amount bought with the latest market value. The system must reconstruct quantities, average costs, cash proceeds, external capital contributions, and position status in chronological order.
3. Performance metrics can be misleading when new money enters the portfolio. Daily portfolio returns must remove external Buy contributions so that a capital deposit is not incorrectly counted as investment performance.
4. Optimization requires aligned and sufficiently complete price data. Different stocks may have missing dates, invalid values, or insufficient history.
5. Portfolio weights must obey clear constraints. In this educational project, weights must be non-negative, must sum to 100%, and may not use short selling.
6. The efficient frontier must show the efficient upper branch rather than an incorrectly connected set of dominated portfolios.
7. Financial calculations must be translated into an interface that a non-technical user can operate without editing Python code.
8. The application should continue to be demonstrable even when internet access or Yahoo Finance is unavailable.

## 1.3 Project Objectives

### 1.3.1 Primary objective

The primary objective is to build a complete, interactive, object-oriented Financial Portfolio Management Dashboard in Python that combines transaction-based portfolio tracking with long-only maximum-Sharpe portfolio optimization.

### 1.3.2 Functional objectives

The project has the following functional objectives:

- Provide two application tabs in the correct order: **Portfolio Management** first and **Portfolio Optimization** second.
- Allow transaction entry through three modes: Manual Input, Upload CSV, and Demo Transaction Data.
- Accept transaction fields for Transaction Date, Ticker, Type, Amount, Price, and Quantity.
- Derive a missing quantity from `Amount / Price` when possible, or obtain a missing execution price from market data.
- Process Buy and Sell transactions in chronological order.
- Reject a Sell transaction when its quantity exceeds the quantity currently held.
- Automatically classify each asset as a Holding or Closed position from its net quantity.
- Calculate the daily portfolio value, invested capital, and an SPY comparison series.
- Report Total Invested, Portfolio Value, Total Return, Annualized Return, Volatility, Sharpe Ratio, and Maximum Drawdown.
- Display portfolio performance, asset contribution, current allocation, open positions, closed positions, and validated transaction history.
- Accept at least five unique stock tickers and no more than ten in the optimization workflow.
- Accept an analysis period, initial capital, annual risk-free rate, and data source.
- Retrieve live adjusted prices from Yahoo Finance or generate reproducible offline prices.
- Calculate daily asset returns, annualized expected returns, and annualized covariance.
- Maximize the estimated Sharpe ratio subject to long-only and fully invested constraints.
- Calculate a smooth, monotonic efficient-frontier upper branch.
- Display optimized metrics, portfolio performance, optimal allocation, normalized asset performance, holdings, and the efficient frontier.
- Allow the optimized portfolio history to be exported as a CSV file.

### 1.3.3 Technical objectives

The technical objectives are to:

- Apply object-oriented design rather than placing all logic in one Streamlit script.
- Use inheritance for financial domain models and abstract interfaces.
- Use encapsulation so that validation and calculation rules stay inside the relevant classes.
- Use polymorphism so that either live or offline market data can be used through the same `DataProvider` interface.
- Separate the presentation layer from financial logic.
- Use NumPy and Pandas for numerical and tabular operations.
- Use SciPy's Sequential Least Squares Programming algorithm for constrained optimization.
- Use Plotly to produce interactive financial visualizations.
- Use automated tests to verify calculations and important error cases.

### 1.3.4 User-experience objectives

The user interface should present a consistent white-background visual system based on the colors `#001949`, `#5569D2`, `#8D9AC5`, `#FFC2B8`, and `#E17A8D`. Inputs must be placed before the action button so that the user first defines the portfolio and then runs the analysis. Results should be grouped into cards and charts with readable labels. Expected errors should be displayed as human-readable messages rather than Python tracebacks.

## 1.4 Target Users

The dashboard is primarily designed for:

- students learning Python, object-oriented programming, data analysis, and finance;
- beginner investors who want to understand basic portfolio performance and diversification;
- instructors who need a reproducible demonstration of financial calculations;
- project evaluators who want to inspect both the user interface and the underlying OOP design.

The project is an educational analytics tool. It is not intended to execute trades or provide regulated investment advice.

## 1.5 Project Scope

The project includes transaction validation, historical valuation, benchmark comparison, descriptive risk and return metrics, long-only mean-variance optimization, and interactive presentation. It does not include brokerage integration, authentication, cloud databases, multi-currency accounting, tax calculations, transaction fees, dividend accounting, short selling, leverage, or automated trading.

For Portfolio Management, Buy amounts are treated as external capital contributions. Sell proceeds remain within the reconstructed portfolio as cash. For Portfolio Optimization, the historical performance series assumes daily rebalancing to the optimized constant weights. These assumptions make the calculations understandable and reproducible but must be considered when interpreting results.

## 1.6 Success Criteria

The project is considered successful when it can:

1. start as a Streamlit application and display both tabs;
2. complete the demo Portfolio Management workflow without internet access;
3. accept, normalize, validate, and analyze transaction data;
4. distinguish Holding from Closed positions automatically;
5. complete the demo Portfolio Optimization workflow for at least five stocks;
6. generate valid weights that are non-negative and sum to 100%;
7. generate an efficient frontier whose return and volatility increase monotonically along the efficient branch;
8. provide readable metrics and visual outputs;
9. reject invalid input with clear messages; and
10. provide automated tests for core models, calculations, data providers, and end-to-end services.

---

# 2. Main Application Structure

## 2.1 Overall Architecture

The application follows a layered design. The Streamlit interface collects user input and displays results, while calculation services coordinate data providers, financial models, optimizers, and metric calculators. This separation prevents user-interface code from becoming responsible for financial rules.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Presentation Layer]
    UI --> MS[Portfolio Management Service]
    UI --> OS[Portfolio Optimization Service]
    MS --> DP[DataProvider Interface]
    OS --> DP
    DP --> YF[YahooFinanceProvider]
    DP --> MD[MockDataProvider]
    MS --> MC[MetricCalculator]
    OS --> EF[EfficientFrontierOptimizer]
    OS --> DM[Portfolio Domain Models]
    EF --> MC
    MS --> MR[PortfolioManagementResult]
    OS --> AR[AnalysisResult]
    MR --> UI
    AR --> UI
```

The architecture contains six main areas:

1. **Presentation layer:** `app.py` and `management_ui.py` render controls, cards, tables, and charts.
2. **Application service layer:** `PortfolioAnalysisService` and `TransactionPortfolioManager` coordinate complete use cases.
3. **Domain model layer:** `Asset`, `Stock`, `Portfolio`, and `OptimizedPortfolio` represent financial entities and enforce model rules.
4. **Data-access layer:** `DataProvider`, `YahooFinanceProvider`, and `MockDataProvider` supply a clean price matrix.
5. **Calculation layer:** `MetricCalculator` and `EfficientFrontierOptimizer` perform financial and numerical calculations.
6. **Error layer:** custom exception classes distinguish input, data-source, and optimization errors.

## 2.2 Project File Structure

```text
Financial Portfolio Management Dashboard/
|-- app.py
|-- portfolio_dashboard/
|   |-- __init__.py
|   |-- analysis.py
|   |-- data_providers.py
|   |-- exceptions.py
|   |-- management.py
|   |-- management_ui.py
|   |-- metrics.py
|   |-- models.py
|   `-- optimizer.py
|-- sample_data/
|   `-- transactions.csv
|-- tests/
|   |-- test_analysis.py
|   |-- test_data_providers.py
|   |-- test_management.py
|   |-- test_metrics.py
|   |-- test_models.py
|   `-- test_optimizer.py
|-- README.md
|-- requirements.txt
`-- pyproject.toml
```

### `app.py`

This is the Streamlit entry point. It configures the page, applies the shared visual design, renders the course header, creates the two tabs, collects optimization inputs, runs the cached analysis, and displays all optimization results. `DashboardApp` is the main UI coordinator.

### `portfolio_dashboard/management_ui.py`

This module contains `PortfolioManagementDashboard`, which renders the transaction input modes and the complete Portfolio Management output. It deliberately contains presentation logic only; transaction accounting is delegated to `TransactionPortfolioManager`.

### `portfolio_dashboard/management.py`

This module implements transaction normalization, validation, price and quantity resolution, chronological position accounting, daily portfolio reconstruction, benchmark reconstruction, metrics, positions, allocation, and contribution data. It returns a `PortfolioManagementResult` dataclass.

### `portfolio_dashboard/analysis.py`

This module implements `PortfolioAnalysisService`. It coordinates the complete optimization use case from ticker validation to an `AnalysisResult` object.

### `portfolio_dashboard/data_providers.py`

This module defines the abstract `DataProvider` and its two concrete implementations. `YahooFinanceProvider` obtains live adjusted price data. `MockDataProvider` produces deterministic correlated prices for offline use. Both implementations return data in the same cleaned format.

### `portfolio_dashboard/models.py`

This module contains the financial domain objects. It normalizes asset symbols, stores stock price histories, validates portfolio capital, attaches prices, and validates weights.

### `portfolio_dashboard/optimizer.py`

This module defines the optimizer abstraction, the numerical result dataclass, the maximum-Sharpe algorithm, and the efficient-frontier calculation.

### `portfolio_dashboard/metrics.py`

This module centralizes annualized return, volatility, Sharpe ratio, maximum drawdown, portfolio daily return, and compounded portfolio value calculations.

### `portfolio_dashboard/exceptions.py`

This module defines a common application exception and specialized error types for invalid input, unavailable data, and optimization failure.

### `tests/`

The test package contains 18 test cases divided by responsibility. Its structure mirrors the production modules and makes failures easier to locate.

## 2.3 Technology Stack

| Technology | Role in the project |
|---|---|
| Python 3.10+ | Main programming language |
| Streamlit | Interactive web application framework |
| Pandas | Transaction tables, price matrices, time-series alignment, and data cleaning |
| NumPy | Numerical arrays, random data generation, and matrix calculations |
| SciPy | Constrained numerical optimization with SLSQP |
| Plotly | Interactive line, bar, scatter, and doughnut charts |
| yfinance | Live adjusted market-price retrieval |
| pytest | Automated unit and integration testing |

## 2.4 Main Application Navigation

The page begins with the shared identity **“Team 1 - Courses : Intro to Python”** and the label **“Transaction-Based Tracker.”** The tabs appear in the following order:

1. **Portfolio Management:** tracks an actual portfolio reconstructed from transactions.
2. **Portfolio Optimization:** proposes a historically optimized allocation.

This order is intentional. A user first sees the current portfolio and its history, then moves to an analytical planning tool. The distinction also prevents the optimized portfolio from being mistaken for the actual holdings.

## 2.5 Shared Data-Provider Strategy

Both workflows depend on market prices, but neither workflow directly calls Yahoo Finance. Instead, they depend on the abstract `DataProvider` interface:

```text
get_data(tickers, start_date, end_date) -> clean price DataFrame
```

This is an example of polymorphism. The calling service does not need to know whether the returned data came from Yahoo Finance or the offline generator. The selected provider can be substituted without changing the financial workflow.

All price data passes through `DataProvider.clean_prices()`. The method:

- converts column names to uppercase;
- removes duplicate columns and duplicate dates;
- converts values to numeric form;
- replaces infinite values with missing values;
- sorts observations by date;
- verifies that every requested ticker is present;
- forward-fills short gaps up to three rows;
- keeps only dates shared by every requested asset;
- requires at least 30 common trading days; and
- rejects zero or negative prices.

This common cleaning step ensures that downstream calculations receive a consistent matrix.

## 2.6 Session State and Caching

Streamlit reruns a script whenever the user interacts with a widget. The application therefore uses `st.session_state` to retain the latest analysis result and error message between reruns. It also stores the editable transaction table separately for each input mode.

The expensive analysis functions are decorated with `st.cache_data` using a one-hour time-to-live. A cache revision string is included in the cache key. When financial logic changes, changing the revision prevents old results from surviving and appearing as if they were produced by the new algorithm.

## 2.7 Visual and Interaction Design

The application uses a white background and five main colors:

- navy `#001949` for primary text and structure;
- blue `#5569D2` for primary actions and key data series;
- slate blue `#8D9AC5` for secondary information;
- peach `#FFC2B8` for supporting chart categories; and
- rose `#E17A8D` for negative values or emphasis.

Inputs are grouped inside bordered containers. Primary actions are placed at the end of the input sequence. Metrics are shown in consistent cards, and chart layouts share typography, grid colors, hover styles, and spacing. The efficient frontier is intentionally displayed as a single blue line so that the risk-return boundary remains visually clear.

---

# 3. Portfolio Management Workflow, OOD, Input and Output

## 3.1 Purpose of Portfolio Management

Portfolio Management is a transaction-based tracker. Its purpose is not to select ideal weights. Instead, it reconstructs what happened after the user bought and sold assets. It answers the following questions:

- How much external capital has been invested?
- What is the portfolio worth on the valuation date?
- Which assets are still held and which positions have been closed?
- What are the current quantities, average costs, market values, and weights?
- How has the portfolio changed through time?
- How did the portfolio compare with investing the same Buy contributions into SPY?
- What return, volatility, Sharpe ratio, and drawdown were produced?

## 3.2 Portfolio Management Inputs

### 3.2.1 Input modes

The user can select one of three modes:

1. **Manual Input:** transactions are entered directly into the editable table.
2. **Upload CSV:** the application reads a user-supplied comma-separated file.
3. **Demo Transaction Data:** the application loads a reproducible example and uses deterministic mock prices.

The demo mode is important for teaching and evaluation because it works without a network connection and returns the same type of output each time.

### 3.2.2 Transaction fields

| Field | Required | Meaning |
|---|---:|---|
| Transaction Date | Yes | Calendar date on which the Buy or Sell was entered |
| Ticker | Yes | Stock symbol, normalized to uppercase |
| Type | Yes | Must be either `Buy` or `Sell` |
| Amount | Yes | Total monetary value of the transaction; must be positive |
| Price | Conditional | Execution price; may be obtained from market data when omitted |
| Quantity | Conditional | Number of shares; may be calculated when omitted |

The CSV uploader requires at least Transaction Date, Ticker, Type, and Amount. Price and Quantity can be absent if the system can resolve them.

### 3.2.3 Analysis controls

- **Analysis Time Range:** determines the earliest permitted transaction date and the market-data period.
- **Valuation Date:** determines the date at which positions and portfolio value are reported.
- **Validate & Analyze Portfolio:** starts validation and calculation only after the user has reviewed the transaction table.

## 3.3 End-to-End Workflow

```mermaid
flowchart TD
    A[Select Manual, CSV, or Demo] --> B[Enter or load transactions]
    B --> C[Normalize columns and values]
    C --> D[Validate dates, tickers, type, amount, price, and quantity]
    D --> E[Request prices for assets and SPY]
    E --> F[Resolve effective trading dates]
    F --> G[Resolve missing price or quantity]
    G --> H[Process transactions chronologically]
    H --> I[Reject overselling]
    I --> J[Reconstruct daily quantities, cash, and external contributions]
    J --> K[Calculate portfolio value and SPY benchmark]
    K --> L[Calculate performance and risk metrics]
    L --> M[Build holdings, closed positions, allocation, and contribution]
    M --> N[Return PortfolioManagementResult]
    N --> O[Render cards, charts, and tables]
```

## 3.4 Step 1: Transaction Normalization and Validation

`TransactionPortfolioManager._normalize_transactions()` creates a canonical table with the six expected columns. Column matching is case-insensitive and accepts underscores as spaces, which makes uploaded data more tolerant of naming styles.

Rows that contain no values in the four core fields are removed. Dates are parsed into normalized Pandas timestamps. Tickers are stripped and converted to uppercase. Types are converted to title case. Amount, Price, and Quantity are converted to numeric values.

The validation rules are:

- at least one complete transaction must exist;
- required columns must be present;
- every date must be valid;
- every ticker must be non-empty;
- Type must be Buy or Sell;
- Amount must be greater than zero;
- supplied Price must be greater than zero;
- supplied Quantity must be greater than zero;
- no transaction may be earlier than the analysis start date; and
- no transaction may be later than the valuation date.

The method adds an internal input-order column and sorts by transaction date and input order. Therefore, two transactions entered on the same date are processed predictably.

## 3.5 Step 2: Price Retrieval and Effective Market Dates

The manager requests price data for every transaction ticker plus SPY. A transaction can occur on a weekend or holiday, while price data is indexed only by business dates. `_effective_market_date()` therefore selects the first available market date on or after the transaction date. If no later row exists, the final available market date is used.

In Demo Transaction Data mode, `_align_demo_prices()` scales each generated asset path so that it starts near the first supplied transaction price for that asset. This keeps the demonstration internally coherent while preserving the generated pattern of returns.

## 3.6 Step 3: Resolving Price and Quantity

For every transaction, the system obtains the market price on its effective date. If the user supplies a Price, that execution price is used. Otherwise, the market price is used.

If Quantity is supplied, it is used directly. Otherwise, the quantity is calculated as:

```text
Quantity = Amount / Execution Price
```

The resolved execution price and quantity must both be finite and greater than zero. The effective market date is retained internally for the daily reconstruction.

## 3.7 Step 4: Chronological Position Accounting

The manager maintains an internal state for each ticker with:

- current quantity;
- weighted-average cost per share;
- realized profit or loss; and
- total historical Buy amount.

### Buy transaction

When a Buy is processed, the new weighted-average cost is:

```text
Existing Cost = Existing Quantity x Existing Average Cost
New Quantity = Existing Quantity + Purchased Quantity
New Average Cost = (Existing Cost + Buy Amount) / New Quantity
```

The purchased quantity and total Buy amount are increased.

### Sell transaction

Before a Sell is processed, the system verifies:

```text
Sell Quantity <= Current Quantity
```

If this condition is false, the transaction is rejected as overselling. Otherwise, realized profit or loss is updated:

```text
Realized P&L = Sell Amount - Average Cost x Sell Quantity
```

The quantity is reduced. When the remaining quantity is effectively zero, the position becomes Closed and its average cost is reset.

### Position status

Position status is not manually entered. It is derived from the final quantity:

```text
Quantity > 0  -> Holding
Quantity = 0  -> Closed
Quantity < 0  -> Invalid and rejected
```

This design avoids inconsistent states such as a position labelled Closed while it still contains shares.

## 3.8 Step 5: Daily Portfolio Reconstruction

The daily reconstruction tracks:

- quantity held for each ticker;
- cash retained in the portfolio;
- cumulative invested capital;
- SPY benchmark shares; and
- external capital flows.

### Buy accounting

Every Buy is treated as an external contribution. On the effective date:

1. cash increases by the Buy amount because new capital enters the portfolio;
2. invested capital increases by the Buy amount;
3. external flow increases by the Buy amount;
4. cash decreases by the Buy amount when the asset is purchased; and
5. asset quantity increases.

The two cash movements cancel at execution, but recording both explicitly distinguishes external funding from asset purchase.

### Sell accounting

A Sell reduces asset quantity and increases cash by its proceeds. It does not reduce Total Invested because it is not an external withdrawal in the current model. The money remains inside the portfolio.

### Daily valuation

For each market date:

```text
Market Value = sum(Quantity_i x Price_i)
Portfolio Value = Cash + Market Value
```

Invested Capital is a step series that increases only when Buy contributions occur.

### SPY benchmark

For every Buy contribution, the benchmark purchases SPY shares on the same effective date:

```text
SPY Shares Purchased = Buy Amount / SPY Price
Benchmark Value = Total SPY Shares x Current SPY Price
```

This creates a more meaningful comparison than investing the final capital amount entirely at the beginning, because both the portfolio and benchmark receive capital on the same dates.

## 3.9 Step 6: Cash-Flow-Adjusted Daily Returns

A direct percentage change in Portfolio Value would count new Buy contributions as positive returns. To remove this distortion, the daily return is calculated as:

```text
Daily Return_t = (Portfolio Value_t - External Flow_t) / Portfolio Value_(t-1) - 1
```

This is a simplified time-weighted approach. It separates investment performance from deposits made by the user.

## 3.10 Portfolio Management Metrics

### Total Invested

```text
Total Invested = sum of all Buy Amounts
```

Sell proceeds are not subtracted because they remain inside the reconstructed portfolio.

### Portfolio Value

```text
Portfolio Value = final cash + final market value of all open positions
```

### Total Return

```text
Total Return = Portfolio Value / Total Invested - 1
```

### Annualized Return

With 252 assumed trading days:

```text
Annualized Return = mean(Daily Returns) x 252
```

### Annualized Volatility

```text
Volatility = standard deviation(Daily Returns) x square root(252)
```

### Sharpe Ratio

```text
Sharpe Ratio = (Annualized Return - Risk-Free Rate) / Volatility
```

The management workflow currently uses a 4% annual risk-free rate. If volatility is effectively zero, the ratio is not mathematically meaningful and the displayed result is safely converted to zero.

### Maximum Drawdown

First, the cash-flow-adjusted daily returns are compounded to form a unitized net asset value. Then:

```text
Running Peak_t = maximum Unitized NAV up to date t
Drawdown_t = Unitized NAV_t / Running Peak_t - 1
Maximum Drawdown = minimum Drawdown_t
```

Maximum Drawdown is negative or zero and represents the largest peak-to-trough loss.

## 3.11 Position, Allocation, and Contribution Outputs

For every ticker, the manager calculates:

- Quantity;
- Average Cost;
- Latest Price;
- Market Value;
- Weight;
- total position Return; and
- Holding or Closed status.

For an open asset:

```text
Market Value_i = Quantity_i x Latest Price_i
Weight_i = Market Value_i / Total Open-Position Market Value
Unrealized P&L_i = Quantity_i x (Latest Price_i - Average Cost_i)
Total P&L_i = Realized P&L_i + Unrealized P&L_i
Position Return_i = Total P&L_i / Total Buy Amount_i
```

The asset-contribution table also contains each asset's period price return and its share of total asset P&L. If total asset P&L is non-zero:

```text
Contribution_i = Asset P&L_i / Total Asset P&L
```

Contribution percentages may be negative or greater than 100% when winning and losing assets offset each other. This is a mathematically valid decomposition, not an allocation percentage.

## 3.12 Portfolio Management Object-Oriented Design

### `TransactionPortfolioManager`

This class encapsulates the transaction workflow. Its public `analyze()` method provides one clear entry point. Private helper methods divide the workflow into normalization, price resolution, demo alignment, position states, performance series, and final position tables. The class receives a `DataProvider` through its constructor, which is dependency injection.

### `PortfolioManagementResult`

This dataclass is a structured data-transfer object. It carries all outputs required by the UI:

- validated transactions;
- market prices;
- portfolio values;
- invested capital;
- benchmark values;
- daily returns;
- metrics;
- holding positions;
- closed positions;
- asset contribution;
- allocation;
- data-source label; and
- benchmark label.

Because the UI receives one result object, it does not need to repeat financial calculations.

### `PortfolioManagementDashboard`

This class controls only presentation and interaction. It renders the input modes, editable transaction table, date controls, action buttons, metric cards, charts, position views, and transaction history. It calls the cached `run_management_analysis()` function and stores the returned result in Streamlit session state.

### Relationship with shared classes

`TransactionPortfolioManager` uses the shared `DataProvider` abstraction and `MetricCalculator`. It therefore reuses the same market-data and risk-metric infrastructure as Portfolio Optimization while retaining separate accounting logic.

## 3.13 Portfolio Management Outputs

The tab produces the following user-visible output:

1. a context label showing the selected data source and number of validated transactions;
2. seven metric cards;
3. a Portfolio Performance chart containing Portfolio Value, Invested Capital, and SPY Benchmark;
4. an Asset Performance & Contribution chart and table;
5. a Current Allocation doughnut chart;
6. a switchable Positions table for Holding and Closed positions; and
7. a validated Transaction History table.

## 3.14 Example Interpretation

Suppose the user buys USD 2,000 of AAPL, buys USD 3,000 of MSFT, later sells part of AAPL, and buys USD 2,500 of NVDA. Total Invested is USD 7,500 because the three Buy amounts are external contributions. The partial AAPL sale produces cash, but the cash remains part of Portfolio Value. AAPL remains a Holding because only part of its quantity was sold. If all AAPL shares were sold, AAPL would move to Closed Positions. Portfolio performance is compared with SPY receiving USD 2,000, USD 3,000, and USD 2,500 on the same effective market dates.

## 3.15 Assumptions and Limitations

- Transaction fees, taxes, dividends, stock splits, and bid-ask spread are not explicitly modeled.
- Sell proceeds remain as cash; external withdrawals are not supported.
- The amount and quantity supplied by the user are accepted as transaction facts even if rounding makes `Amount` differ slightly from `Price x Quantity`.
- All values are treated as if they use one currency.
- Market valuation uses the cleaned closing-price series, not intraday execution prices.
- The SPY comparison is educational and does not include fees or dividends beyond what is reflected in adjusted data.

---

# 4. Portfolio Optimization Workflow, OOD, Input and Output

## 4.1 Purpose of Portfolio Optimization

Portfolio Optimization is a planning and analytical workflow. It does not use the user's transaction history. Instead, it studies the historical return and covariance of selected stocks and calculates a set of long-only portfolio weights designed to maximize the estimated Sharpe ratio.

The workflow answers:

- How did the selected assets perform during the chosen period?
- How volatile were they, and how did they move together?
- Which fully invested long-only allocation has the highest estimated risk-adjusted return?
- What historical value path would the optimized constant-weight portfolio have produced?
- Where is the optimized portfolio located relative to the efficient frontier?

## 4.2 Optimization Inputs

| Input | Rule | Purpose |
|---|---|---|
| Tickers | At least 5 unique; maximum 10 in the UI | Defines the investment universe |
| Initial Capital | Greater than zero | Scales the simulated portfolio value |
| Risk-Free Rate | 0% to 25% in the UI | Used in the Sharpe ratio objective |
| Time Range | Start date earlier than end date | Defines the historical estimation period |
| Data Source | Demo data or Yahoo Finance | Selects offline or live price data |

The user first chooses the assumptions and stock universe and then selects **Run Portfolio Analysis**. This interaction order prevents accidental analysis before the portfolio has been defined.

## 4.3 End-to-End Workflow

```mermaid
flowchart TD
    A[Enter capital, risk-free rate, dates, and tickers] --> B[Validate at least five unique tickers]
    B --> C[Select Mock or Yahoo data provider]
    C --> D[Retrieve and clean adjusted prices]
    D --> E[Calculate complete daily returns]
    E --> F[Annualize expected returns and covariance]
    F --> G[Run constrained Maximum-Sharpe optimization]
    G --> H[Create OptimizedPortfolio]
    H --> I[Simulate daily constant-weight value]
    I --> J[Calculate performance metrics]
    J --> K[Calculate efficient upper frontier]
    K --> L[Return AnalysisResult]
    L --> M[Render metrics, allocation, holdings, performance, and frontier]
```

## 4.4 Step 1: Ticker and Date Validation

`PortfolioAnalysisService.analyze()` strips spaces, converts tickers to uppercase, removes empty values, and removes duplicates while preserving order. Fewer than five unique tickers are rejected. The start date must be earlier than the end date.

The UI allows a maximum of ten selections. This keeps the chart readable and the optimization appropriate for an introductory project.

## 4.5 Step 2: Market Data

The user can choose:

- **Demo data (offline):** `MockDataProvider` generates deterministic, correlated price paths; or
- **Yahoo Finance (live):** `YahooFinanceProvider` downloads adjusted closing prices through `yfinance`.

### Deterministic offline data

The mock provider creates business-day dates and uses a reproducible random generator. A shared market factor creates correlation among assets, while asset-specific random values create diversification. Different beta values change sensitivity to the market factor, and different drift values create different expected growth rates.

The daily generated return is conceptually:

```text
Asset Return_i,t = Drift_i + Beta_i x Market Factor_t + Idiosyncratic Return_i,t
```

The return is clipped to a reasonable range, and prices are generated through cumulative compounding. The ticker list contributes to the random seed, so the same tickers, dates, and seed produce the same data.

### Live data

Yahoo Finance treats the end date as exclusive, so the provider requests one additional day. It extracts the adjusted closing-price field returned by `yfinance`, supports single-level and multi-level responses, and then applies the shared cleaning process.

## 4.6 Step 3: Daily Returns

For every asset with price `P_i,t`, the simple daily return is:

```text
r_i,t = P_i,t / P_i,t-1 - 1
```

Pandas computes this using `prices.pct_change()`. Any row that is incomplete across the selected asset universe is removed. The result is a matrix in which rows are trading days and columns are assets.

## 4.7 Step 4: Annualized Estimates

The optimizer assumes 252 trading days per year.

For each asset, expected annual return is estimated as:

```text
mu_i = mean(daily returns_i) x 252
```

The annualized covariance matrix is:

```text
Sigma = covariance matrix of daily returns x 252
```

The covariance matrix is important because portfolio risk depends not only on individual volatility but also on how assets move together.

## 4.8 Step 5: Portfolio Mathematics

Let:

- `w` be the vector of portfolio weights;
- `mu` be the vector of annualized expected asset returns;
- `Sigma` be the annualized covariance matrix; and
- `r_f` be the annual risk-free rate.

### Expected portfolio return

```text
E(R_p) = w^T mu
```

### Portfolio variance and volatility

```text
Variance_p = w^T Sigma w
Volatility_p = square root(w^T Sigma w)
```

### Sharpe ratio

```text
Sharpe_p = [E(R_p) - r_f] / Volatility_p
```

The Sharpe ratio measures estimated excess return per unit of volatility.

## 4.9 Step 6: Maximum-Sharpe Optimization

The optimizer minimizes the negative Sharpe ratio because SciPy's `minimize()` function solves minimization problems:

```text
Minimize: -Sharpe_p
```

Subject to:

```text
sum(w_i) = 1
0 <= w_i <= 1 for every asset i
```

These constraints mean the portfolio is fully invested, contains no short positions, and cannot allocate more than 100% to one asset.

The algorithm starts from equal weights and uses SLSQP, which supports both bounds and equality constraints. It is configured with up to 1,000 iterations and a strict numerical tolerance. After optimization, very small numerical weights are set to zero, weights are clipped to the permitted range, and the vector is normalized again to sum to one.

If the solver fails or returns non-finite weights, an `OptimizationError` is raised instead of presenting an invalid portfolio.

## 4.10 Step 7: Optimized Portfolio Object

After optimization, `PortfolioAnalysisService` creates an `OptimizedPortfolio`. This object contains:

- the selected Stocks;
- initial capital;
- validated weights;
- expected annual return;
- annual volatility; and
- Sharpe ratio.

The historical price matrix is attached to each Stock. The model verifies that every ticker has data and that weights are non-negative and sum to 100%.

## 4.11 Step 8: Historical Portfolio Simulation

Daily portfolio return is the weighted combination of asset returns:

```text
Portfolio Daily Return_t = sum(w_i x r_i,t)
```

Portfolio value is calculated with daily compounding:

```text
Value_t = Initial Capital x product(1 + Portfolio Daily Return_k)
```

The first value equals Initial Capital. The simulation assumes the portfolio is rebalanced daily to keep the optimized weights constant. It does not represent buy-and-hold drift.

## 4.12 Optimization Performance Metrics

The output includes:

- **Final Portfolio Value:** final simulated value;
- **Profit:** final value minus initial capital;
- **Cumulative Return:** final value divided by initial capital minus one;
- **Annualized Return:** mean daily portfolio return multiplied by 252;
- **Annualized Volatility:** daily standard deviation multiplied by the square root of 252;
- **Sharpe Ratio:** annualized excess return divided by volatility; and
- **Maximum Drawdown:** largest percentage decline from a previous portfolio peak.

The optimized expected return, volatility, and Sharpe ratio are also stored on the `OptimizedPortfolio` and displayed beside the frontier.

## 4.13 Step 9: Efficient Frontier

The efficient frontier is the set of portfolios that provides the lowest achievable volatility for each target return under the selected constraints. The complete minimum-variance opportunity set contains both an inefficient lower branch and an efficient upper branch. Connecting both branches after sorting only by volatility can create an incorrect zigzag.

The application avoids this problem through the following procedure:

1. Calculate the global minimum-variance portfolio.
2. Use its expected return as the minimum frontier return.
3. Use the highest individual asset expected return as the maximum target return.
4. Create 45 increasing target returns between these two values.
5. For each target, minimize portfolio variance subject to full investment, long-only bounds, and the target-return equality constraint.
6. Use the previous successful weight vector as the next starting point for numerical stability.
7. Sort successful points by annualized return.
8. Remove duplicates and any numerical point that would create a backward volatility step.

The target-return optimization is:

```text
Minimize: w^T Sigma w
Subject to:
    sum(w_i) = 1
    w^T mu = Target Return
    0 <= w_i <= 1
```

The final graph is therefore a smooth, monotonic blue curve representing only the efficient branch. The maximum-Sharpe portfolio is displayed separately on the same risk-return plane.

## 4.14 Portfolio Optimization Object-Oriented Design

### `Asset`

`Asset` is the base financial entity. Its constructor normalizes the ticker and rejects an empty symbol.

### `Stock`

`Stock` inherits from `Asset`. It adds an optional price history and validates that attached price data is non-empty.

### `Portfolio`

`Portfolio` owns a list of Stock objects and the initial capital. It removes duplicate tickers, validates positive capital, attaches prices, and validates portfolio weights.

### `OptimizedPortfolio`

`OptimizedPortfolio` inherits from `Portfolio` and adds optimization statistics. This is an inheritance relationship based on the principle that an optimized portfolio is a specialized portfolio.

### `DataProvider`

`DataProvider` is an abstract base class. It defines the `get_data()` contract and common price cleaning. `YahooFinanceProvider` and `MockDataProvider` implement the contract differently.

### `PortfolioOptimizer`

`PortfolioOptimizer` is an abstract optimization strategy with an `optimize()` method. `EfficientFrontierOptimizer` is the concrete long-only maximum-Sharpe implementation. A future strategy, such as minimum variance or risk parity, could implement the same interface.

### `OptimizationResult`

This immutable dataclass carries numerical optimizer output: weights, expected annual return, annual volatility, and Sharpe ratio.

### `MetricCalculator`

This class centralizes performance and risk formulas. Most methods are static because they do not need object state. The risk-free rate is stored only where the combined metric calculation needs it.

### `PortfolioAnalysisService`

This is the application-service coordinator. It validates input, obtains prices, calculates daily returns, runs the optimizer, creates the domain object, calculates metrics and the frontier, and returns one `AnalysisResult`.

### `AnalysisResult`

This dataclass carries the price matrix, daily return matrix, optimized portfolio, portfolio return series, portfolio value series, metrics, efficient frontier, and data-source label to the UI.

### `DashboardApp`

This class renders the shared page design and the Portfolio Optimization tab. It does not contain the optimizer mathematics. It converts an `AnalysisResult` into cards, charts, a holdings component, and an export file.

## 4.15 Portfolio Optimization Outputs

The tab displays:

1. four main metric cards for Final Portfolio Value, Annualized Return, Sharpe Ratio, and Maximum Drawdown;
2. a Portfolio Performance area chart;
3. an Optimal Allocation doughnut chart;
4. an Asset Performance chart in which every asset begins at 100;
5. a Holdings table showing ticker, sector label, weight, estimated value, and period return;
6. an Efficient Frontier chart with the maximum-Sharpe portfolio and individual assets; and
7. summary cards for expected return, annualized volatility, and Sharpe ratio.

The Methodology and Data Export section explains the central assumptions and allows the value and return history to be downloaded as `optimized_portfolio_history.csv`.

## 4.16 Interpretation of Results

A high optimized weight does not mean that the corresponding stock is guaranteed to perform well. It means that, within the selected historical period and constraints, its estimated return and covariance made it useful to the mathematical objective. A zero weight means the solver did not need the asset in the maximum-Sharpe combination; it does not mean that the company has no investment value.

The efficient frontier should be interpreted from left to right. Moving right usually increases both expected return and volatility. A portfolio below the frontier is inefficient because another available portfolio can offer higher estimated return for similar risk or lower risk for similar return.

## 4.17 Assumptions and Limitations

- Expected returns and covariance are estimated from historical data and may change.
- The same period is used for estimation and historical simulation, so the result is in-sample rather than an out-of-sample forecast.
- The model assumes 252 trading days per year.
- The historical series assumes daily rebalancing to fixed weights.
- Fees, taxes, slippage, spreads, market impact, and liquidity limits are excluded.
- Short selling and leverage are not allowed.
- No maximum weight per asset below 100% or sector constraint is imposed.
- The model uses a single risk-free rate over the entire period.
- Yahoo Finance availability depends on an external service.
- Optimizer output is educational analysis, not investment advice.

---

# 5. Testing and Error Handling

## 5.1 Testing Strategy

The test strategy combines unit tests and workflow tests. Unit tests verify one class or calculation in isolation. Workflow tests combine several modules and verify that a complete offline analysis produces a coherent result. The offline provider is especially useful because deterministic data prevents tests from changing when internet data changes.

The test suite is implemented with pytest and currently contains 18 test cases.

## 5.2 Test Organization

| Test module | Number of tests | Main responsibility |
|---|---:|---|
| `test_models.py` | 5 | Domain model normalization, inheritance, de-duplication, capital, and weights |
| `test_data_providers.py` | 3 | Deterministic data, cleaning, missing tickers, and short periods |
| `test_metrics.py` | 3 | Drawdown, compounding, and complete metric output |
| `test_optimizer.py` | 2 | Valid maximum-Sharpe weights and monotonic efficient frontier |
| `test_analysis.py` | 1 | Complete offline optimization workflow |
| `test_management.py` | 4 | Complete transaction workflow, status, overselling, and invalid amounts |
| **Total** | **18** | Core unit and integration coverage |

## 5.3 Domain Model Tests

### Ticker normalization

`test_asset_normalizes_ticker` verifies that a value such as `" aapl "` becomes `"AAPL"`. This prevents duplicate or missing columns caused by casing and spaces.

### Inheritance

`test_stock_inherits_from_asset` verifies the OOP relationship between Stock and Asset.

### Duplicate removal

`test_portfolio_removes_duplicate_tickers` verifies that `aapl`, `AAPL`, and `msft` become the unique ordered list AAPL and MSFT.

### Weight validation

`test_portfolio_validates_weights` verifies that a valid 60%/40% allocation is accepted and a vector totaling 120% is rejected.

### Capital validation

`test_portfolio_rejects_non_positive_capital` verifies that initial capital must be greater than zero.

## 5.4 Data-Provider Tests

### Determinism and completeness

`test_mock_provider_is_deterministic_and_complete` calls the provider twice and verifies that both frames are identical, correctly ordered, complete, and positive.

### Missing ticker rejection

`test_clean_prices_rejects_missing_ticker` provides only AAPL data while requesting AAPL and MSFT. It verifies that the data layer raises a readable `DataProviderError` mentioning MSFT.

### Insufficient period rejection

`test_mock_provider_rejects_short_period` verifies that a period with fewer than 30 business days cannot be used.

## 5.5 Metric Tests

### Maximum drawdown

`test_max_drawdown` uses the sequence 100, 120, 90, 99, and 130. The decline from 120 to 90 is 25%, so the expected maximum drawdown is -0.25.

### Daily compounding

`test_portfolio_value_compounds_daily_returns` constructs one asset growing by 10% per day and one flat asset with equal weights. The portfolio grows by 5% per day, and the test checks the final compounded value.

### Complete metric dictionary

`test_calculate_all_includes_requested_metrics` verifies that the combined calculation returns every required key and no unexpected omissions.

## 5.6 Optimizer Tests

### Valid long-only weights

`test_optimizer_produces_valid_long_only_weights` verifies:

- weights sum to one within numerical tolerance;
- every weight is at least zero;
- no weight exceeds one;
- Sharpe ratio is finite; and
- volatility is positive.

### Efficient-frontier validity

`test_efficient_frontier_contains_valid_points` verifies that the frontier contains enough points, includes the required columns, has positive volatility, and is monotonic in both annualized return and annualized volatility. The last two assertions directly protect against the earlier zigzag frontier problem.

## 5.7 Optimization Workflow Test

`test_full_offline_analysis_workflow` combines the mock provider, service, optimizer, model, metrics, and frontier. It checks that:

- the data-source label is retained;
- portfolio weights exist and total 100%;
- the value series begins at the requested USD 10,000;
- Final Portfolio Value equals the last value-series observation; and
- the efficient frontier is not empty.

This is an integration test because several production modules participate in one use case.

## 5.8 Portfolio Management Tests

### Complete transaction result

`test_transaction_manager_builds_complete_result` analyzes a four-transaction example. It verifies that Total Invested equals USD 7,500, portfolio and benchmark values exist, AAPL/MSFT/NVDA are open holdings, allocation sums to one, and all four transactions are retained.

### Automatic status

`test_status_is_derived_from_net_quantity` buys and then sells the full AAPL quantity. It verifies that the Holding table is empty and AAPL appears as Closed.

### Overselling protection

`test_manager_rejects_overselling` attempts to sell more MSFT than the portfolio owns. The expected `InputValidationError` must state that the Sell quantity exceeds the holding.

### Invalid amount

`test_manager_rejects_invalid_amount` changes a Buy amount to zero and verifies that the manager rejects it.

## 5.9 Error-Handling Design

The project defines a hierarchy of expected exceptions:

```text
PortfolioDashboardError
|-- InputValidationError
|-- DataProviderError
`-- OptimizationError
```

### `InputValidationError`

This error is used for problems that the user can correct, including:

- empty tickers;
- non-positive capital;
- invalid portfolio weights;
- fewer than five optimization tickers;
- invalid date order;
- missing transaction columns;
- invalid transaction date, type, amount, price, or quantity;
- a transaction outside the analysis period; and
- selling more shares than are held.

### `DataProviderError`

This error is used for market-data problems, including:

- no prices returned;
- missing requested tickers;
- fewer than 30 shared observations;
- zero or negative prices;
- missing `yfinance` installation;
- Yahoo Finance request failure; and
- a response without a closing-price field.

### `OptimizationError`

This error is used when:

- the risk-free rate is not finite;
- there are too few assets or observations;
- an asset has no measurable variation;
- the maximum-Sharpe solver fails;
- the global minimum-variance calculation fails; or
- too few valid frontier points can be produced.

## 5.10 Error Handling in the User Interface

Both workflows use a two-level strategy:

1. Expected `PortfolioDashboardError` exceptions are caught and their human-readable messages are displayed with `st.error()`.
2. Unexpected exceptions are caught separately and shown with a general workflow-specific message.

When an analysis fails, the previous result is removed from session state. This is important because otherwise the screen could show an old successful result directly below a new error and mislead the user.

The optimization tab also suggests checking tickers and dates or using offline demo data when the network is unavailable. Before the first successful run, each tab displays guidance rather than an empty dashboard.

## 5.11 Defensive Numerical Handling

The code includes several numerical safeguards:

- infinite price and return values are converted to missing values;
- incomplete shared price dates are removed;
- near-zero volatility prevents division by zero in the Sharpe ratio;
- optimizer weights are clipped and re-normalized after numerical solving;
- quantities use a small tolerance before being treated as zero;
- non-finite execution prices and quantities are rejected;
- frontier points with backward volatility caused by solver tolerance are removed; and
- daily returns with invalid division results are dropped.

## 5.12 How to Run the Tests

After activating the virtual environment and installing the requirements, the test suite can be executed from the project root:

```powershell
pytest
```

For a more descriptive list of tests:

```powershell
pytest -v
```

The test configuration in `pyproject.toml` automatically uses the `tests` directory and a concise default output format.

## 5.13 Recommended Future Tests

The existing tests cover the central financial logic. Future development could add:

- CSV column-name and missing-column tests;
- weekend transaction-date mapping tests;
- missing Price versus missing Quantity tests;
- multiple Buy average-cost tests;
- partial Sell realized-P&L tests;
- Sell cash retention tests;
- SPY contribution-timing tests;
- all-positions-closed allocation tests;
- mocked Yahoo Finance response tests;
- Streamlit UI interaction tests;
- property-based tests for random valid transaction sequences; and
- performance tests for larger transaction histories.

## 5.14 Evaluation of Reliability

The application is reliable for its defined educational scope because validation occurs before calculation, financial responsibilities are separated, offline data is reproducible, and essential invariants are tested. The most important invariants are that transaction quantities never become negative, optimized weights remain long-only and total 100%, price matrices contain valid shared dates, portfolio value starts from the requested capital, and the efficient frontier remains monotonic.

Reliability does not mean that financial estimates are certain. The code can correctly calculate a historical result while the result still has limited predictive value. This distinction is why the dashboard clearly states that it is an educational analytics tool and that historical performance does not guarantee future performance.

---

## Conclusion

The Financial Portfolio Management Dashboard demonstrates how Python, object-oriented design, data analysis, numerical optimization, visualization, and testing can be combined in one coherent application. The two-tab design separates real transaction tracking from historical portfolio planning. Portfolio Management reconstructs quantities, cash, capital flows, position status, performance, and risk from transaction history. Portfolio Optimization estimates returns and covariance, solves a constrained maximum-Sharpe problem, simulates the optimized portfolio, and constructs the efficient frontier.

The project also demonstrates core OOP concepts. Inheritance connects Asset, Stock, Portfolio, and OptimizedPortfolio. Abstraction defines replaceable DataProvider and PortfolioOptimizer interfaces. Polymorphism allows live and offline providers to be used through one contract. Encapsulation keeps financial rules within dedicated classes. Dataclasses provide explicit result objects, and application services coordinate use cases without mixing them with presentation code.

Within its educational scope, the dashboard achieves the project objectives: it provides a clear user interface, reproducible offline demonstrations, live-data capability, transaction accounting, portfolio metrics, constrained optimization, interactive charts, CSV input and output, readable errors, and an automated test suite. Future versions can extend the same architecture with fees, dividends, external withdrawals, databases, user accounts, additional optimization strategies, and out-of-sample evaluation.
