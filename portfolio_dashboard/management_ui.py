"""Streamlit presentation layer for transaction-based portfolio management."""

from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .data_providers import MockDataProvider, YahooFinanceProvider
from .exceptions import PortfolioDashboardError
from .management import (
    TRANSACTION_COLUMNS,
    PortfolioManagementResult,
    TransactionPortfolioManager,
)


NAVY = "#001949"
BLUE = "#5569D2"
SLATE_BLUE = "#8D9AC5"
PEACH = "#FFC2B8"
ROSE = "#E17A8D"
PALETTE = [NAVY, BLUE, SLATE_BLUE, PEACH, ROSE]
MANAGEMENT_CACHE_REVISION = "2026.06.20-management-v1"


DEMO_TRANSACTIONS = pd.DataFrame(
    [
        {
            "Transaction Date": date(2023, 7, 1),
            "Ticker": "AAPL",
            "Type": "Buy",
            "Amount": 2_000.0,
            "Price": 190.0,
            "Quantity": 10.52,
        },
        {
            "Transaction Date": date(2023, 9, 15),
            "Ticker": "MSFT",
            "Type": "Buy",
            "Amount": 3_000.0,
            "Price": 330.0,
            "Quantity": 9.09,
        },
        {
            "Transaction Date": date(2024, 3, 10),
            "Ticker": "AAPL",
            "Type": "Sell",
            "Amount": 1_000.0,
            "Price": 220.0,
            "Quantity": 4.54,
        },
        {
            "Transaction Date": date(2024, 6, 1),
            "Ticker": "NVDA",
            "Type": "Buy",
            "Amount": 2_500.0,
            "Price": 120.0,
            "Quantity": 20.83,
        },
    ],
    columns=TRANSACTION_COLUMNS,
)


def blank_transaction_row() -> pd.DataFrame:
    """Return one editable blank transaction row."""
    return pd.DataFrame(
        [
            {
                "Transaction Date": pd.NaT,
                "Ticker": "",
                "Type": "Buy",
                "Amount": np.nan,
                "Price": np.nan,
                "Quantity": np.nan,
            }
        ],
        columns=TRANSACTION_COLUMNS,
    )


@st.cache_data(ttl=3_600, show_spinner=False)
def run_management_analysis(
    transactions: pd.DataFrame,
    start_date: date,
    end_date: date,
    valuation_date: date,
    source_mode: str,
    cache_revision: str,
) -> PortfolioManagementResult:
    """Run and cache a complete transaction-based analysis."""
    _ = cache_revision
    provider = (
        MockDataProvider(seed=84)
        if source_mode == "Demo Transaction Data"
        else YahooFinanceProvider()
    )
    manager = TransactionPortfolioManager(
        data_provider=provider,
        risk_free_rate=0.04,
        data_source=source_mode,
        benchmark="SPY",
    )
    return manager.analyze(
        transactions=transactions,
        start_date=start_date,
        end_date=end_date,
        valuation_date=valuation_date,
    )


class PortfolioManagementDashboard:
    """Render and coordinate the Portfolio Management tab."""

    def __init__(self) -> None:
        self._apply_styles()

    @staticmethod
    def _apply_styles() -> None:
        st.markdown(
            f"""
            <style>
            .management-title {{
                color: {NAVY};
                font-size: clamp(2rem, 3.2vw, 3.35rem);
                font-weight: 820;
                letter-spacing: -.045em;
                margin: .8rem 0 .35rem;
            }}
            .management-subtitle {{
                color: #66779b;
                font-size: .95rem;
                margin-bottom: 1.25rem;
            }}
            .management-section-title {{
                color: {NAVY};
                font-size: 1.08rem;
                font-weight: 800;
                letter-spacing: -.02em;
                margin-bottom: .15rem;
            }}
            .management-section-copy {{
                color: #7382a0;
                font-size: .8rem;
                margin-bottom: .75rem;
            }}
            .management-kpi {{
                min-height: 122px;
                border: 1px solid #dde3f0;
                border-radius: 16px;
                padding: 1rem 1.05rem;
                background: #fff;
                box-shadow: 0 9px 24px rgba(0,25,73,.04);
            }}
            .management-kpi-label {{
                color: #69799a;
                font-size: .64rem;
                font-weight: 800;
                letter-spacing: .045em;
                text-transform: uppercase;
                min-height: 2rem;
            }}
            .management-kpi-value {{
                color: {NAVY};
                font-size: 1.55rem;
                font-weight: 820;
                letter-spacing: -.035em;
                margin-top: .65rem;
                font-variant-numeric: tabular-nums;
            }}
            .management-kpi-value.primary {{ color: {BLUE}; }}
            .management-kpi-value.negative {{ color: {ROSE}; }}
            .management-context {{
                display: inline-flex;
                border: 1px solid #dce3f3;
                border-radius: 999px;
                padding: .32rem .68rem;
                background: #f7f9ff;
                color: {BLUE};
                font-size: .72rem;
                font-weight: 700;
                margin: .85rem 0 .2rem;
            }}
            .management-note {{
                text-align: center;
                border-top: 1px solid #e6eaf2;
                color: #66779b;
                font-size: .78rem;
                margin-top: 1rem;
                padding: 1.1rem 0 .2rem;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )

    @staticmethod
    def _section_heading(title: str, copy: str) -> None:
        st.markdown(
            f'<div class="management-section-title">{title}</div>'
            f'<div class="management-section-copy">{copy}</div>',
            unsafe_allow_html=True,
        )

    @staticmethod
    def _chart_layout(figure: go.Figure, height: int) -> go.Figure:
        figure.update_layout(
            height=height,
            margin=dict(l=10, r=10, t=26, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#66779B", family="Inter, Arial, sans-serif", size=11),
            hoverlabel=dict(bgcolor="#FFFFFF", font_color=NAVY, bordercolor="#DDE3F0"),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
            ),
            xaxis=dict(gridcolor="#E9EDF5", zeroline=False, linecolor="#CFD7E6"),
            yaxis=dict(gridcolor="#E9EDF5", zeroline=False, linecolor="#CFD7E6"),
        )
        return figure

    @staticmethod
    def _initial_rows(source_mode: str) -> pd.DataFrame:
        if source_mode == "Demo Transaction Data":
            return DEMO_TRANSACTIONS.copy()
        return blank_transaction_row()

    @staticmethod
    def _read_uploaded_csv(uploaded_file: object) -> pd.DataFrame:
        try:
            uploaded = pd.read_csv(uploaded_file)
        except Exception as exc:
            raise ValueError(f"The uploaded CSV could not be read: {exc}") from exc
        normalized_names = {
            str(column).strip().lower().replace("_", " "): column
            for column in uploaded.columns
        }
        rename_map = {
            source: canonical
            for canonical in TRANSACTION_COLUMNS
            if (source := normalized_names.get(canonical.lower())) is not None
        }
        uploaded = uploaded.rename(columns=rename_map)
        for optional_column in ["Price", "Quantity"]:
            if optional_column not in uploaded.columns:
                uploaded[optional_column] = np.nan
        return uploaded.reindex(columns=TRANSACTION_COLUMNS)

    def _render_inputs(self) -> tuple[bool, pd.DataFrame, date, date, date, str]:
        default_start = date(2023, 6, 20)
        default_end = date.today()

        with st.container(border=True):
            self._section_heading(
                "Portfolio Transactions",
                "Enter transactions manually, upload a CSV file, or use reproducible demo data.",
            )
            source_col, range_col, valuation_col = st.columns(
                [2.6, 1.45, 1.05], gap="medium", vertical_alignment="bottom"
            )
            with source_col:
                source_mode = st.segmented_control(
                    "Data Source",
                    ["Manual Input", "Upload CSV", "Demo Transaction Data"],
                    default="Demo Transaction Data",
                    selection_mode="single",
                    key="management_source_mode",
                )
            with range_col:
                selected_range = st.date_input(
                    "Analysis Time Range",
                    value=(default_start, default_end),
                    max_value=default_end,
                    key="management_date_range",
                )
            with valuation_col:
                valuation_date = st.date_input(
                    "Valuation Date",
                    value=default_end,
                    max_value=default_end,
                    key="management_valuation_date",
                )

            if not source_mode:
                source_mode = "Demo Transaction Data"
            if isinstance(selected_range, (tuple, list)) and len(selected_range) == 2:
                start_date, end_date = selected_range
            else:
                start_date, end_date = default_start, default_end

            state_key = "management_rows_" + source_mode.lower().replace(" ", "_")
            version_key = state_key + "_version"
            if state_key not in st.session_state:
                st.session_state[state_key] = self._initial_rows(source_mode)
                st.session_state[version_key] = 0

            if source_mode == "Upload CSV":
                uploaded_file = st.file_uploader(
                    "Upload transaction CSV",
                    type=["csv"],
                    help="Required columns: Transaction Date, Ticker, Type, and Amount.",
                )
                if uploaded_file is not None:
                    signature = f"{uploaded_file.name}:{uploaded_file.size}"
                    if st.session_state.get("management_upload_signature") != signature:
                        try:
                            st.session_state[state_key] = self._read_uploaded_csv(uploaded_file)
                            st.session_state["management_upload_signature"] = signature
                            st.session_state[version_key] += 1
                        except ValueError as exc:
                            st.error(str(exc))

            editor_key = f"management_editor_{source_mode}_{st.session_state[version_key]}"
            with st.form("management_transaction_form", border=False):
                edited_rows = st.data_editor(
                    st.session_state[state_key],
                    key=editor_key,
                    hide_index=True,
                    num_rows="dynamic",
                    use_container_width=True,
                    column_config={
                        "Transaction Date": st.column_config.DateColumn(
                            "Transaction Date", format="YYYY-MM-DD", required=True
                        ),
                        "Ticker": st.column_config.TextColumn(
                            "Ticker", required=True, max_chars=12
                        ),
                        "Type": st.column_config.SelectboxColumn(
                            "Type", options=["Buy", "Sell"], required=True
                        ),
                        "Amount": st.column_config.NumberColumn(
                            "Amount", min_value=0.01, format="$%.2f", required=True
                        ),
                        "Price": st.column_config.NumberColumn(
                            "Price", min_value=0.01, format="$%.2f"
                        ),
                        "Quantity": st.column_config.NumberColumn(
                            "Quantity", min_value=0.000001, format="%.4f"
                        ),
                    },
                )
                add_col, spacer_col, analyze_col = st.columns(
                    [1.25, 2.8, 2.1], gap="medium", vertical_alignment="bottom"
                )
                with add_col:
                    add_row = st.form_submit_button(
                        "+  Add Transaction", use_container_width=True
                    )
                with spacer_col:
                    st.caption(
                        "Price or quantity may be left blank when it can be derived."
                    )
                with analyze_col:
                    analyze = st.form_submit_button(
                        "Validate & Analyze Portfolio",
                        type="primary",
                        use_container_width=True,
                    )

            if add_row:
                st.session_state[state_key] = pd.concat(
                    [edited_rows, blank_transaction_row()], ignore_index=True
                )
                st.session_state[version_key] += 1
                st.rerun()
            st.session_state[state_key] = edited_rows
            return (
                analyze,
                edited_rows,
                start_date,
                end_date,
                valuation_date,
                source_mode,
            )

    @staticmethod
    def _metric_card(label: str, value: str, tone: str = "") -> None:
        value_class = f"management-kpi-value {tone}".strip()
        st.markdown(
            f"""
            <div class="management-kpi">
                <div class="management-kpi-label">{label}</div>
                <div class="{value_class}">{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    def _render_metrics(self, result: PortfolioManagementResult) -> None:
        metrics = result.metrics
        columns = st.columns([1.25, 1.25, 1, 1, 1, .9, 1], gap="small")
        values = [
            ("Total Invested", f"${metrics['Total Invested']:,.0f}", ""),
            ("Portfolio Value", f"${metrics['Portfolio Value']:,.0f}", ""),
            ("Total Return", f"{metrics['Total Return']:+.2%}", "primary"),
            ("Annualized Return", f"{metrics['Annualized Return']:.2%}", "primary"),
            ("Volatility", f"{metrics['Volatility']:.2%}", "primary"),
            ("Sharpe Ratio", f"{metrics['Sharpe Ratio']:.2f}", "primary"),
            ("Max Drawdown", f"{metrics['Max Drawdown']:.2%}", "negative"),
        ]
        for column, (label, value, tone) in zip(columns, values):
            with column:
                self._metric_card(label, value, tone)

    def _performance_figure(self, result: PortfolioManagementResult) -> go.Figure:
        figure = go.Figure()
        figure.add_trace(
            go.Scatter(
                x=result.portfolio_values.index,
                y=result.portfolio_values,
                name="Portfolio Value",
                mode="lines",
                line=dict(color=BLUE, width=2.7),
                fill="tozeroy",
                fillcolor="rgba(85,105,210,.07)",
                hovertemplate="%{x|%d %b %Y}<br>$%{y:,.2f}<extra></extra>",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=result.invested_capital.index,
                y=result.invested_capital,
                name="Invested Capital",
                mode="lines",
                line=dict(color=SLATE_BLUE, width=2, dash="dash", shape="hv"),
                hovertemplate="%{x|%d %b %Y}<br>$%{y:,.2f}<extra></extra>",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=result.benchmark_values.index,
                y=result.benchmark_values,
                name=f"{result.benchmark} Benchmark",
                mode="lines",
                line=dict(color=ROSE, width=2),
                hovertemplate="%{x|%d %b %Y}<br>$%{y:,.2f}<extra></extra>",
            )
        )
        figure.update_xaxes(title=None)
        figure.update_yaxes(title=None, tickprefix="$", tickformat="~s", rangemode="tozero")
        return self._chart_layout(figure, 440)

    def _contribution_figure(self, result: PortfolioManagementResult) -> go.Figure:
        table = result.asset_contribution.sort_values("Contribution")
        figure = go.Figure(
            go.Bar(
                x=table["Contribution"],
                y=table["Ticker"],
                orientation="h",
                marker_color=BLUE,
                text=table["Contribution"].map(lambda value: f"{value:.1%}"),
                textposition="outside",
                hovertemplate="%{y}<br>Contribution: %{x:.2%}<extra></extra>",
            )
        )
        figure.update_xaxes(title="Contribution to Total Return", tickformat=".0%")
        figure.update_yaxes(title=None)
        return self._chart_layout(figure, 270)

    def _allocation_figure(self, result: PortfolioManagementResult) -> go.Figure:
        allocation = result.allocation[result.allocation > 0.0001]
        figure = go.Figure(
            go.Pie(
                labels=allocation.index,
                values=allocation.values,
                hole=.64,
                sort=False,
                textinfo="none",
                marker=dict(colors=PALETTE, line=dict(color="#FFFFFF", width=3)),
                hovertemplate="%{label}<br>%{value:.2%}<extra></extra>",
            )
        )
        figure.add_annotation(
            text=(
                "Portfolio Value<br>"
                f"<b>${result.metrics['Portfolio Value']:,.0f}</b>"
            ),
            showarrow=False,
            font=dict(color=NAVY, size=13),
        )
        figure.update_layout(
            showlegend=True,
            legend=dict(orientation="v", y=.5, x=1.0, yanchor="middle"),
        )
        figure = self._chart_layout(figure, 370)
        figure.update_layout(
            legend=dict(orientation="v", y=.5, x=1.0, yanchor="middle")
        )
        return figure

    @staticmethod
    def _formatted_positions(positions: pd.DataFrame) -> pd.DataFrame:
        if positions.empty:
            return positions
        formatted = positions.copy()
        formatted["Quantity"] = formatted["Quantity"].map(lambda value: f"{value:,.4f}")
        for column in ["Avg Cost", "Latest Price", "Market Value"]:
            formatted[column] = formatted[column].map(lambda value: f"${value:,.2f}")
        formatted["Weight"] = formatted["Weight"].map(lambda value: f"{value:.1%}")
        formatted["Return"] = formatted["Return"].map(lambda value: f"{value:+.1%}")
        return formatted

    @staticmethod
    def _formatted_contribution(contribution: pd.DataFrame) -> pd.DataFrame:
        formatted = contribution.copy()
        formatted["Period Return"] = formatted["Period Return"].map(
            lambda value: f"{value:+.1%}"
        )
        formatted["P&L"] = formatted["P&L"].map(lambda value: f"${value:+,.2f}")
        formatted["Contribution"] = formatted["Contribution"].map(
            lambda value: f"{value:.1%}"
        )
        return formatted

    @staticmethod
    def _formatted_transactions(transactions: pd.DataFrame) -> pd.DataFrame:
        formatted = transactions.copy()
        formatted["Amount"] = formatted["Amount"].map(lambda value: f"${value:,.2f}")
        formatted["Price"] = formatted["Price"].map(lambda value: f"${value:,.2f}")
        formatted["Quantity"] = formatted["Quantity"].map(lambda value: f"{value:,.4f}")
        return formatted

    def _render_results(self, result: PortfolioManagementResult) -> None:
        st.markdown(
            f'<div class="management-context">● {result.data_source} &nbsp;·&nbsp; '
            f'{len(result.transactions)} validated transactions</div>',
            unsafe_allow_html=True,
        )
        self._render_metrics(result)
        st.write("")

        with st.container(border=True):
            self._section_heading(
                "Portfolio Performance",
                "Portfolio value compared with invested capital and the SPY benchmark.",
            )
            st.plotly_chart(
                self._performance_figure(result),
                use_container_width=True,
                config={"displayModeBar": False},
            )

        st.write("")
        contribution_col, allocation_col = st.columns([1.05, 1], gap="medium")
        with contribution_col:
            with st.container(border=True):
                self._section_heading(
                    "Asset Performance & Contribution",
                    "Individual asset return and contribution to portfolio results.",
                )
                st.plotly_chart(
                    self._contribution_figure(result),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
                st.dataframe(
                    self._formatted_contribution(result.asset_contribution),
                    hide_index=True,
                    use_container_width=True,
                )
        with allocation_col:
            with st.container(border=True):
                self._section_heading(
                    "Current Allocation", "Equity weights at the valuation date."
                )
                st.plotly_chart(
                    self._allocation_figure(result),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )

        st.write("")
        with st.container(border=True):
            self._section_heading(
                "Positions", "Open holdings and positions closed by transaction history."
            )
            position_view = st.segmented_control(
                "Position View",
                ["Holding Positions", "Closed Positions"],
                default="Holding Positions",
                selection_mode="single",
                label_visibility="collapsed",
            )
            positions = (
                result.closed_positions
                if position_view == "Closed Positions"
                else result.holding_positions
            )
            if positions.empty:
                st.info(f"No {position_view.lower()} are available for this analysis.")
            else:
                st.dataframe(
                    self._formatted_positions(positions),
                    hide_index=True,
                    use_container_width=True,
                )

        st.write("")
        with st.container(border=True):
            self._section_heading(
                "Transaction History", "Validated transaction data used in the analysis."
            )
            st.dataframe(
                self._formatted_transactions(result.transactions),
                hide_index=True,
                use_container_width=True,
            )

        st.markdown(
            """
            <div class="management-note">
                Portfolio Optimization is a planning tool. Portfolio Management is a transaction-based tracking tool.
            </div>
            """,
            unsafe_allow_html=True,
        )

    def render(self) -> None:
        """Render the input and result lifecycle for the management tab."""
        st.markdown('<div class="management-title">Portfolio Management</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="management-subtitle">Track real positions, cash flows, performance, and risk from transaction history.</div>',
            unsafe_allow_html=True,
        )

        analyze, rows, start_date, end_date, valuation_date, source_mode = (
            self._render_inputs()
        )
        if analyze:
            try:
                with st.spinner("Validating transactions and rebuilding the portfolio…"):
                    st.session_state["management_result"] = run_management_analysis(
                        transactions=rows,
                        start_date=start_date,
                        end_date=end_date,
                        valuation_date=valuation_date,
                        source_mode=source_mode,
                        cache_revision=MANAGEMENT_CACHE_REVISION,
                    )
                st.session_state.pop("management_error", None)
            except PortfolioDashboardError as exc:
                st.session_state.pop("management_result", None)
                st.session_state["management_error"] = str(exc)
            except Exception as exc:
                st.session_state.pop("management_result", None)
                st.session_state["management_error"] = (
                    f"Portfolio management analysis failed: {exc}"
                )

        if "management_error" in st.session_state:
            st.error(st.session_state["management_error"])
        result = st.session_state.get("management_result")
        if result is None:
            st.info(
                "Review the transaction table, then select Validate & Analyze Portfolio."
            )
        else:
            self._render_results(result)
