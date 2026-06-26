"""Transaction-based portfolio accounting and performance analysis."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Sequence

import numpy as np
import pandas as pd

from .data_providers import DataProvider
from .exceptions import InputValidationError
from .metrics import MetricCalculator
from .optimizer import TRADING_DAYS


TRANSACTION_COLUMNS = [
    "Transaction Date",
    "Ticker",
    "Type",
    "Amount",
    "Price",
    "Quantity",
]


@dataclass
class PortfolioManagementResult:
    """All transaction-based data required by the management dashboard."""

    transactions: pd.DataFrame
    prices: pd.DataFrame
    portfolio_values: pd.Series
    invested_capital: pd.Series
    benchmark_values: pd.Series
    daily_returns: pd.Series
    metrics: dict[str, float]
    holding_positions: pd.DataFrame
    closed_positions: pd.DataFrame
    asset_contribution: pd.DataFrame
    allocation: pd.Series
    data_source: str
    benchmark: str


class TransactionPortfolioManager:
    """Validate transactions and reconstruct a portfolio through time."""

    def __init__(
        self,
        data_provider: DataProvider,
        risk_free_rate: float = 0.02,
        data_source: str = "Demo Transaction Data",
        benchmark: str = "SPY",
    ) -> None:
        self.data_provider = data_provider
        self.risk_free_rate = float(risk_free_rate)
        self.data_source = data_source
        self.benchmark = benchmark.upper()

    @staticmethod
    def _normalize_transactions(
        transactions: pd.DataFrame, start_date: date, valuation_date: date
    ) -> pd.DataFrame:
        if transactions is None or transactions.empty:
            raise InputValidationError("Add at least one transaction before analysis.")

        normalized_names = {
            str(column).strip().lower().replace("_", " "): column
            for column in transactions.columns
        }
        missing = [
            column
            for column in TRANSACTION_COLUMNS[:4]
            if column.lower() not in normalized_names
        ]
        if missing:
            raise InputValidationError(
                "Transaction data is missing required columns: " + ", ".join(missing)
            )

        prepared = pd.DataFrame(index=transactions.index)
        for column in TRANSACTION_COLUMNS:
            source = normalized_names.get(column.lower())
            prepared[column] = transactions[source] if source is not None else np.nan

        prepared = prepared.dropna(
            how="all", subset=["Transaction Date", "Ticker", "Type", "Amount"]
        ).copy()
        if prepared.empty:
            raise InputValidationError("Add at least one complete transaction row.")

        prepared["Transaction Date"] = pd.to_datetime(
            prepared["Transaction Date"], errors="coerce"
        ).dt.normalize()
        prepared["Ticker"] = prepared["Ticker"].astype(str).str.strip().str.upper()
        prepared["Type"] = prepared["Type"].astype(str).str.strip().str.title()
        for column in ["Amount", "Price", "Quantity"]:
            prepared[column] = pd.to_numeric(prepared[column], errors="coerce")

        invalid_dates = prepared["Transaction Date"].isna()
        if invalid_dates.any():
            raise InputValidationError("Every transaction must have a valid date.")
        if (prepared["Ticker"] == "").any():
            raise InputValidationError("Every transaction must have a ticker.")
        if (~prepared["Type"].isin(["Buy", "Sell"])).any():
            raise InputValidationError("Transaction Type must be Buy or Sell.")
        if prepared["Amount"].isna().any() or (prepared["Amount"] <= 0).any():
            raise InputValidationError("Transaction Amount must be greater than zero.")
        if ((prepared["Price"].notna()) & (prepared["Price"] <= 0)).any():
            raise InputValidationError("Transaction Price must be greater than zero.")
        if ((prepared["Quantity"].notna()) & (prepared["Quantity"] <= 0)).any():
            raise InputValidationError("Transaction Quantity must be greater than zero.")

        start_timestamp = pd.Timestamp(start_date)
        valuation_timestamp = pd.Timestamp(valuation_date)
        if (prepared["Transaction Date"] < start_timestamp).any():
            raise InputValidationError(
                "Transaction dates cannot be earlier than the analysis start date."
            )
        if (prepared["Transaction Date"] > valuation_timestamp).any():
            raise InputValidationError(
                "Transaction dates cannot be later than the valuation date."
            )

        prepared["_Input Order"] = np.arange(len(prepared))
        return prepared.sort_values(["Transaction Date", "_Input Order"]).reset_index(
            drop=True
        )

    @staticmethod
    def _effective_market_date(index: pd.DatetimeIndex, transaction_date: pd.Timestamp) -> pd.Timestamp:
        position = int(index.searchsorted(transaction_date, side="left"))
        if position >= len(index):
            position = len(index) - 1
        return pd.Timestamp(index[position])

    def _resolve_price_and_quantity(
        self, transactions: pd.DataFrame, prices: pd.DataFrame
    ) -> pd.DataFrame:
        resolved = transactions.copy()
        effective_dates: list[pd.Timestamp] = []
        resolved_prices: list[float] = []
        resolved_quantities: list[float] = []

        for _, row in resolved.iterrows():
            transaction_date = pd.Timestamp(row["Transaction Date"])
            ticker = str(row["Ticker"])
            amount = float(row["Amount"])
            supplied_price = row["Price"]
            supplied_quantity = row["Quantity"]
            effective_date = self._effective_market_date(prices.index, transaction_date)
            market_price = float(prices.loc[effective_date, ticker])
            execution_price = (
                float(supplied_price) if pd.notna(supplied_price) else market_price
            )
            quantity = (
                float(supplied_quantity)
                if pd.notna(supplied_quantity)
                else amount / execution_price
            )
            if not np.isfinite(execution_price) or execution_price <= 0:
                raise InputValidationError(f"A valid price is required for {ticker}.")
            if not np.isfinite(quantity) or quantity <= 0:
                raise InputValidationError(f"A valid quantity is required for {ticker}.")
            effective_dates.append(effective_date)
            resolved_prices.append(execution_price)
            resolved_quantities.append(quantity)

        resolved["Price"] = resolved_prices
        resolved["Quantity"] = resolved_quantities
        resolved["_Effective Date"] = effective_dates
        return resolved

    @staticmethod
    def _align_demo_prices(
        transactions: pd.DataFrame, prices: pd.DataFrame
    ) -> pd.DataFrame:
        """Scale demo paths so each asset starts near its first supplied trade price."""
        aligned = prices.copy()
        for ticker, ticker_transactions in transactions.groupby("Ticker", sort=False):
            supplied = ticker_transactions[ticker_transactions["Price"].notna()]
            if supplied.empty:
                continue
            first = supplied.iloc[0]
            transaction_date = pd.Timestamp(first["Transaction Date"])
            effective_date = TransactionPortfolioManager._effective_market_date(
                aligned.index, transaction_date
            )
            market_price = float(aligned.loc[effective_date, ticker])
            if market_price > 0:
                aligned[ticker] *= float(first["Price"]) / market_price
        return aligned

    @staticmethod
    def _calculate_position_states(
        transactions: pd.DataFrame,
    ) -> dict[str, dict[str, float]]:
        states: dict[str, dict[str, float]] = {}
        tolerance = 1e-8

        for _, row in transactions.iterrows():
            ticker = str(row["Ticker"])
            transaction_type = str(row["Type"])
            amount = float(row["Amount"])
            quantity = float(row["Quantity"])
            state = states.setdefault(
                ticker,
                {
                    "quantity": 0.0,
                    "average_cost": 0.0,
                    "realized_pnl": 0.0,
                    "total_buy_amount": 0.0,
                },
            )

            if transaction_type == "Buy":
                existing_cost = state["quantity"] * state["average_cost"]
                new_quantity = state["quantity"] + quantity
                state["average_cost"] = (existing_cost + amount) / new_quantity
                state["quantity"] = new_quantity
                state["total_buy_amount"] += amount
            else:
                if quantity > state["quantity"] + tolerance:
                    raise InputValidationError(
                        f"Invalid {ticker} sale: sell quantity exceeds the current holding."
                    )
                state["realized_pnl"] += amount - state["average_cost"] * quantity
                state["quantity"] = max(0.0, state["quantity"] - quantity)
                if state["quantity"] <= tolerance:
                    state["quantity"] = 0.0
                    state["average_cost"] = 0.0
        return states

    def _build_performance_series(
        self, transactions: pd.DataFrame, prices: pd.DataFrame, tickers: Sequence[str]
    ) -> tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
        quantities = {ticker: 0.0 for ticker in tickers}
        cash = 0.0
        invested = 0.0
        benchmark_shares = 0.0
        grouped = {
            pd.Timestamp(group_date): group
            for group_date, group in transactions.groupby("_Effective Date", sort=True)
        }
        values: list[float] = []
        invested_values: list[float] = []
        benchmark_values: list[float] = []
        external_flows: list[float] = []

        for market_date in prices.index:
            day_flow = 0.0
            day_transactions = grouped.get(pd.Timestamp(market_date))
            if day_transactions is not None:
                for _, row in day_transactions.iterrows():
                    ticker = str(row["Ticker"])
                    transaction_type = str(row["Type"])
                    amount = float(row["Amount"])
                    quantity = float(row["Quantity"])
                    if transaction_type == "Buy":
                        cash += amount
                        invested += amount
                        day_flow += amount
                        cash -= amount
                        quantities[ticker] += quantity
                        benchmark_shares += amount / float(
                            prices.loc[market_date, self.benchmark]
                        )
                    else:
                        quantities[ticker] -= quantity
                        cash += amount

            market_value = sum(
                quantities[ticker] * float(prices.loc[market_date, ticker])
                for ticker in tickers
            )
            values.append(cash + market_value)
            invested_values.append(invested)
            benchmark_values.append(
                benchmark_shares * float(prices.loc[market_date, self.benchmark])
            )
            external_flows.append(day_flow)

        index = prices.index
        portfolio_values = pd.Series(values, index=index, name="Portfolio Value")
        invested_capital = pd.Series(
            invested_values, index=index, name="Invested Capital"
        )
        benchmark = pd.Series(
            benchmark_values, index=index, name=f"{self.benchmark} Benchmark"
        )
        flows = pd.Series(external_flows, index=index, name="External Flow")
        previous_values = portfolio_values.shift(1)
        daily_returns = ((portfolio_values - flows) / previous_values - 1.0).where(
            previous_values > 1e-12
        )
        daily_returns = daily_returns.replace([np.inf, -np.inf], np.nan).dropna()
        daily_returns.name = "Portfolio Return"
        return portfolio_values, invested_capital, benchmark, daily_returns

    def _build_positions(
        self,
        states: dict[str, dict[str, float]],
        prices: pd.DataFrame,
    ) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.DataFrame]:
        rows: list[dict[str, float | str]] = []
        contribution_rows: list[dict[str, float | str]] = []
        holding_market_value = sum(
            state["quantity"] * float(prices[ticker].iloc[-1])
            for ticker, state in states.items()
            if state["quantity"] > 1e-8
        )

        for ticker, state in states.items():
            latest_price = float(prices[ticker].iloc[-1])
            quantity = float(state["quantity"])
            market_value = quantity * latest_price
            average_cost = float(state["average_cost"])
            unrealized_pnl = quantity * (latest_price - average_cost)
            total_pnl = float(state["realized_pnl"] + unrealized_pnl)
            total_buy_amount = float(state["total_buy_amount"])
            position_return = total_pnl / total_buy_amount if total_buy_amount else 0.0
            status = "Holding" if quantity > 1e-8 else "Closed"
            weight = (
                market_value / holding_market_value if holding_market_value > 0 else 0.0
            )
            rows.append(
                {
                    "Ticker": ticker,
                    "Status": status,
                    "Quantity": quantity,
                    "Avg Cost": average_cost,
                    "Latest Price": latest_price,
                    "Market Value": market_value,
                    "Weight": weight,
                    "Return": position_return,
                }
            )

            period_return = float(prices[ticker].iloc[-1] / prices[ticker].iloc[0] - 1.0)
            contribution_rows.append(
                {
                    "Ticker": ticker,
                    "Period Return": period_return,
                    "P&L": total_pnl,
                    "Contribution": 0.0,
                }
            )

        positions = pd.DataFrame(rows)
        contributions = pd.DataFrame(contribution_rows)
        total_asset_pnl = float(contributions["P&L"].sum())
        if abs(total_asset_pnl) > 1e-12:
            contributions["Contribution"] = contributions["P&L"] / total_asset_pnl

        holdings = positions[positions["Status"] == "Holding"].reset_index(drop=True)
        closed = positions[positions["Status"] == "Closed"].reset_index(drop=True)
        allocation = (
            holdings.set_index("Ticker")["Weight"]
            if not holdings.empty
            else pd.Series(dtype=float, name="Weight")
        )
        allocation.name = "Weight"
        return holdings, closed, allocation, contributions

    def analyze(
        self,
        transactions: pd.DataFrame,
        start_date: date,
        end_date: date,
        valuation_date: date | None = None,
    ) -> PortfolioManagementResult:
        """Run validation, accounting, valuation, and risk analysis."""
        valuation_date = valuation_date or end_date
        if start_date >= end_date:
            raise InputValidationError("The analysis start date must precede the end date.")
        if valuation_date < start_date or valuation_date > end_date:
            raise InputValidationError(
                "The valuation date must fall inside the analysis time range."
            )

        prepared = self._normalize_transactions(
            transactions, start_date, valuation_date
        )
        tickers = list(dict.fromkeys(prepared["Ticker"].tolist()))
        market_tickers = list(dict.fromkeys([*tickers, self.benchmark]))
        prices = self.data_provider.get_data(
            market_tickers, start_date, valuation_date
        )
        if self.data_source == "Demo Transaction Data":
            prices = self._align_demo_prices(prepared, prices)
        resolved = self._resolve_price_and_quantity(prepared, prices)
        states = self._calculate_position_states(resolved)
        portfolio_values, invested_capital, benchmark_values, daily_returns = (
            self._build_performance_series(resolved, prices, tickers)
        )

        total_invested = float(
            resolved.loc[resolved["Type"] == "Buy", "Amount"].sum()
        )
        final_value = float(portfolio_values.iloc[-1])
        total_return = final_value / total_invested - 1.0 if total_invested else 0.0
        annualized_return = (
            float(daily_returns.mean() * TRADING_DAYS) if not daily_returns.empty else 0.0
        )
        volatility = (
            float(daily_returns.std(ddof=1) * np.sqrt(TRADING_DAYS))
            if len(daily_returns) > 1
            else 0.0
        )
        sharpe = MetricCalculator.calculate_sharpe_ratio(
            annualized_return, volatility, self.risk_free_rate
        )
        unitized_nav = (1.0 + daily_returns).cumprod()
        max_drawdown = (
            MetricCalculator.calculate_max_drawdown(unitized_nav)
            if not unitized_nav.empty
            else 0.0
        )
        metrics = {
            "Total Invested": total_invested,
            "Portfolio Value": final_value,
            "Total Return": total_return,
            "Annualized Return": annualized_return,
            "Volatility": volatility,
            "Sharpe Ratio": float(sharpe) if np.isfinite(sharpe) else 0.0,
            "Max Drawdown": max_drawdown,
        }

        holdings, closed, allocation, contributions = self._build_positions(states, prices)
        transaction_history = resolved[TRANSACTION_COLUMNS].copy()
        transaction_history["Transaction Date"] = transaction_history[
            "Transaction Date"
        ].dt.date

        return PortfolioManagementResult(
            transactions=transaction_history,
            prices=prices,
            portfolio_values=portfolio_values,
            invested_capital=invested_capital,
            benchmark_values=benchmark_values,
            daily_returns=daily_returns,
            metrics=metrics,
            holding_positions=holdings,
            closed_positions=closed,
            asset_contribution=contributions,
            allocation=allocation,
            data_source=self.data_source,
            benchmark=self.benchmark,
        )
