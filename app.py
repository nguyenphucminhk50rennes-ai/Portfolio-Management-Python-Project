"""Streamlit entry point for the Financial Portfolio Management Dashboard."""

from __future__ import annotations

from datetime import date, timedelta
from html import escape

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from portfolio_dashboard.analysis import AnalysisResult, PortfolioAnalysisService
from portfolio_dashboard.data_providers import MockDataProvider, YahooFinanceProvider
from portfolio_dashboard.exceptions import PortfolioDashboardError


st.set_page_config(
    page_title="Portfolio Management Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)


NAVY = "#001949"
BLUE = "#5569D2"
SLATE_BLUE = "#8D9AC5"
PEACH = "#FFC2B8"
ROSE = "#E17A8D"
PALETTE = [NAVY, BLUE, SLATE_BLUE, PEACH, ROSE]
DASHBOARD_VERSION = "2026.06.20-two-tab-v1"
POPULAR_TICKERS = [
    "AAPL",
    "MSFT",
    "NVDA",
    "GOOGL",
    "AMZN",
    "META",
    "TSLA",
    "JPM",
    "V",
    "WMT",
    "NFLX",
    "AMD",
]
SECTOR_LABELS = {
    "AAPL": "Technology",
    "MSFT": "Technology",
    "NVDA": "Semiconductors",
    "GOOGL": "Communication",
    "AMZN": "Consumer",
    "META": "Communication",
    "TSLA": "Automotive",
    "JPM": "Financials",
    "V": "Financials",
    "WMT": "Consumer Staples",
    "NFLX": "Communication",
    "AMD": "Semiconductors",
}


def apply_custom_styles() -> None:
    """Apply the light visual system used by every dashboard section."""
    st.markdown(
        f"""
        <style>
        :root {{
            --navy: {NAVY};
            --blue: {BLUE};
            --slate-blue: {SLATE_BLUE};
            --peach: {PEACH};
            --rose: {ROSE};
            --border: #dde3f0;
            --muted: #66779b;
            --soft-bg: #f7f9fd;
        }}

        .stApp {{
            background: #ffffff;
            color: var(--navy);
        }}

        [data-testid="stHeader"],
        [data-testid="stDecoration"],
        [data-testid="stToolbar"],
        #MainMenu,
        footer {{
            display: none !important;
        }}

        .block-container {{
            max-width: 1540px;
            padding-top: 2.75rem !important;
            padding-bottom: 4rem;
        }}

        h1, h2, h3, h4, p, label, [data-testid="stMarkdownContainer"] {{
            color: var(--navy);
        }}

        .portfolio-badge {{
            display: inline-flex;
            align-items: center;
            gap: .45rem;
            padding: .38rem .75rem;
            border-radius: 999px;
            background: rgba(225, 122, 141, .13);
            color: #be5068;
            font-size: .76rem;
            font-weight: 750;
            letter-spacing: .01em;
            margin-bottom: .65rem;
        }}

        .course-header {{
            color: var(--navy);
            font-size: 1.22rem;
            font-weight: 820;
            letter-spacing: -.025em;
            margin-bottom: .35rem;
        }}

        .tracker-badge {{
            display: inline-flex;
            border: 1px solid #cbd5f4;
            background: #f4f6ff;
            color: var(--blue);
            border-radius: 7px;
            padding: .27rem .58rem;
            font-size: .69rem;
            font-weight: 760;
            margin-bottom: .8rem;
        }}

        [data-baseweb="tab-list"] {{
            gap: 1.4rem;
            border-bottom: 1px solid #e2e7f1;
        }}

        [data-baseweb="tab"] {{
            color: #657595;
            font-weight: 730;
            padding-left: .35rem;
            padding-right: .35rem;
        }}

        [data-baseweb="tab"][aria-selected="true"] {{
            color: var(--blue);
        }}

        .page-title {{
            color: var(--navy);
            font-size: clamp(2.25rem, 4.2vw, 4.15rem);
            line-height: .98;
            letter-spacing: -.055em;
            font-weight: 800;
            margin: 0 0 .75rem;
        }}

        .page-subtitle {{
            color: var(--muted);
            font-size: 1rem;
            line-height: 1.65;
            max-width: 650px;
            margin-bottom: 1.2rem;
        }}

        .input-heading {{
            color: var(--navy);
            font-size: 1.12rem;
            font-weight: 780;
            letter-spacing: -.02em;
            margin-bottom: .15rem;
        }}

        .input-copy, .section-copy {{
            color: var(--muted);
            font-size: .84rem;
            line-height: 1.55;
        }}

        .section-title {{
            color: var(--navy);
            font-size: 1.08rem;
            font-weight: 780;
            letter-spacing: -.02em;
            margin-bottom: .1rem;
        }}

        .results-context {{
            display: inline-flex;
            align-items: center;
            gap: .45rem;
            border: 1px solid #dce3f3;
            background: #f8faff;
            color: var(--blue);
            border-radius: 999px;
            padding: .36rem .72rem;
            font-size: .75rem;
            font-weight: 700;
            margin: 1rem 0 .2rem;
        }}

        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-color: var(--border) !important;
            border-radius: 18px !important;
            background: #ffffff !important;
            box-shadow: 0 12px 34px rgba(0, 25, 73, .045);
        }}

        [data-testid="stForm"] {{
            border: 0;
            padding: 0;
        }}

        [data-testid="stWidgetLabel"] p {{
            color: #607299 !important;
            font-size: .69rem !important;
            font-weight: 780 !important;
            letter-spacing: .07em;
            text-transform: uppercase;
        }}

        [data-baseweb="input"] > div,
        [data-baseweb="select"] > div,
        [data-testid="stDateInput"] [data-baseweb="input"] > div {{
            background: #ffffff !important;
            border-color: var(--border) !important;
            border-radius: 10px !important;
            color: var(--navy) !important;
            min-height: 44px;
        }}

        [data-baseweb="tag"] {{
            background: #f2f5ff !important;
            border: 1px solid #d8dff5 !important;
            border-radius: 8px !important;
        }}

        [data-baseweb="tag"] span {{
            color: var(--navy) !important;
            font-weight: 700 !important;
        }}

        .stButton > button,
        .stFormSubmitButton > button {{
            border-radius: 10px;
            min-height: 46px;
            font-weight: 780;
            border: 1px solid #d8dff5;
            transition: all .16s ease;
        }}

        .stFormSubmitButton > button[kind="primary"] {{
            background: var(--blue);
            border-color: var(--blue);
            color: #ffffff;
            box-shadow: 0 8px 18px rgba(85, 105, 210, .20);
        }}

        .stFormSubmitButton > button[kind="primary"]:hover {{
            background: #465ac5;
            border-color: #465ac5;
            color: #ffffff;
            transform: translateY(-1px);
        }}

        .metric-card {{
            min-height: 150px;
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 1.35rem 1.45rem;
            background: #ffffff;
            box-shadow: 0 12px 32px rgba(0, 25, 73, .045);
        }}

        .metric-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
        }}

        .metric-label {{
            color: #607299;
            font-size: .69rem;
            font-weight: 800;
            letter-spacing: .055em;
            text-transform: uppercase;
        }}

        .metric-icon {{
            width: 30px;
            height: 30px;
            display: grid;
            place-items: center;
            border-radius: 9px;
            background: #f2f5fb;
            color: var(--slate-blue);
            font-size: .9rem;
        }}

        .metric-value {{
            color: var(--navy);
            font-size: 1.85rem;
            font-weight: 800;
            letter-spacing: -.035em;
            margin-top: 1.15rem;
            font-variant-numeric: tabular-nums;
        }}

        .metric-value.negative {{ color: var(--rose); }}
        .metric-helper {{
            color: var(--blue);
            font-size: .8rem;
            font-weight: 700;
            margin-top: .35rem;
        }}

        .metric-helper.muted {{ color: #7585a5; font-weight: 600; }}

        .holdings-table {{ margin-top: .9rem; }}
        .holding-head, .holding-row {{
            display: grid;
            grid-template-columns: 1.55fr .62fr .82fr;
            align-items: center;
            gap: .75rem;
        }}

        .holding-head {{
            color: #7181a2;
            font-size: .68rem;
            font-weight: 800;
            letter-spacing: .055em;
            padding: .55rem .2rem .7rem;
        }}

        .holding-row {{
            border-top: 1px solid #edf0f6;
            padding: .78rem .2rem;
        }}

        .asset-cell {{ display: flex; align-items: center; gap: .7rem; min-width: 0; }}
        .asset-avatar {{
            flex: 0 0 34px;
            height: 34px;
            display: grid;
            place-items: center;
            border-radius: 10px;
            color: #ffffff;
            font-size: .68rem;
            font-weight: 800;
        }}
        .asset-ticker {{ color: var(--navy); font-size: .83rem; font-weight: 800; }}
        .asset-sector {{ color: #7b89a6; font-size: .68rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
        .holding-number {{ color: var(--navy); text-align: right; font-size: .82rem; font-weight: 780; font-variant-numeric: tabular-nums; }}
        .holding-return {{ font-size: .68rem; margin-top: .12rem; }}
        .holding-return.positive {{ color: var(--blue); }}
        .holding-return.negative {{ color: var(--rose); }}

        .frontier-stat {{
            border: 1px solid #e2e7f1;
            border-radius: 14px;
            padding: 1rem;
            background: #fbfcff;
            margin-bottom: .7rem;
        }}
        .frontier-stat-label {{ color: #7181a2; font-size: .7rem; font-weight: 700; }}
        .frontier-stat-value {{ color: var(--navy); font-size: 1.35rem; font-weight: 800; margin-top: .28rem; }}

        .empty-state {{
            text-align: center;
            padding: 3rem 1.5rem 3.25rem;
        }}
        .empty-icon {{
            width: 52px;
            height: 52px;
            display: grid;
            place-items: center;
            margin: 0 auto 1rem;
            border-radius: 15px;
            background: #f0f3ff;
            color: var(--blue);
            font-size: 1.3rem;
        }}
        .empty-title {{ color: var(--navy); font-size: 1.15rem; font-weight: 800; }}
        .empty-copy {{ color: var(--muted); font-size: .86rem; max-width: 560px; margin: .45rem auto 0; line-height: 1.65; }}

        [data-testid="stAlert"] {{ border-radius: 12px; }}
        [data-testid="stDownloadButton"] button {{ color: var(--navy); }}

        @media (max-width: 900px) {{
            .block-container {{ padding-left: 1rem; padding-right: 1rem; }}
            .page-title {{ font-size: 2.4rem; }}
            .metric-card {{ min-height: 138px; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def section_heading(title: str, copy: str) -> None:
    """Render a consistent card heading."""
    st.markdown(
        f'<div class="section-title">{escape(title)}</div>'
        f'<div class="section-copy">{escape(copy)}</div>',
        unsafe_allow_html=True,
    )


def base_chart_layout(figure: go.Figure, height: int = 430) -> go.Figure:
    """Apply the shared white chart style."""
    figure.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=24, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#66779B", family="Inter, Arial, sans-serif", size=12),
        hoverlabel=dict(bgcolor="#FFFFFF", font_color=NAVY, bordercolor="#DDE3F0"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(color="#607299", size=11),
        ),
        xaxis=dict(
            gridcolor="#E9EDF5",
            linecolor="#CFD7E6",
            tickcolor="#CFD7E6",
            zeroline=False,
        ),
        yaxis=dict(
            gridcolor="#E9EDF5",
            linecolor="#CFD7E6",
            tickcolor="#CFD7E6",
            zeroline=False,
        ),
    )
    return figure


@st.cache_data(ttl=3_600, show_spinner=False)
def run_analysis(
    tickers: tuple[str, ...],
    start_date: date,
    end_date: date,
    initial_capital: float,
    risk_free_rate: float,
    source: str,
    cache_revision: str,
) -> AnalysisResult:
    """Run and cache one complete portfolio analysis."""
    # Including the revision in the cache key prevents an earlier frontier
    # result from surviving after the optimization algorithm changes.
    _ = cache_revision
    provider = MockDataProvider() if source == "Demo data (offline)" else YahooFinanceProvider()
    service = PortfolioAnalysisService(provider, risk_free_rate, source)
    return service.analyze(tickers, start_date, end_date, initial_capital)


class DashboardApp:
    """Collect user input and render the complete portfolio dashboard."""

    def __init__(self) -> None:
        apply_custom_styles()
        if st.session_state.get("dashboard_version") != DASHBOARD_VERSION:
            st.session_state.pop("analysis_result", None)
            st.session_state.pop("analysis_error", None)
            st.session_state.pop("management_result", None)
            st.session_state.pop("management_error", None)
            st.session_state["dashboard_version"] = DASHBOARD_VERSION

    @staticmethod
    def render_header_and_inputs() -> tuple[bool, dict[str, object]]:
        """Render inputs in workflow order: controls, tickers, then Run."""
        today = date.today()
        default_start = today - timedelta(days=3 * 365)

        title_col, capital_col, risk_col, range_col = st.columns(
            [4.4, 1.25, 1.05, 2.35], gap="medium", vertical_alignment="top"
        )

        with title_col:
            st.markdown(
                """
                <div class="portfolio-badge">✣ &nbsp;Optimal Risk Portfolio · Efficient Frontier</div>
                <div class="page-title">Portfolio Overview</div>
                <div class="page-subtitle">Optimized allocation across at least five stocks over the selected period.</div>
                """,
                unsafe_allow_html=True,
            )

        with capital_col:
            initial_capital = st.number_input(
                "Initial capital",
                min_value=100.0,
                value=10_000.0,
                step=500.0,
                format="%.2f",
                key="initial_capital",
            )

        with risk_col:
            risk_free_percent = st.number_input(
                "Risk-free rate",
                min_value=0.0,
                max_value=25.0,
                value=4.0,
                step=0.25,
                format="%.2f",
                key="risk_free_percent",
                help="Annual percentage rate.",
            )

        with range_col:
            selected_range = st.date_input(
                "Time range",
                value=(default_start, today),
                max_value=today,
                key="analysis_date_range",
            )

        if isinstance(selected_range, (tuple, list)) and len(selected_range) == 2:
            start_date, end_date = selected_range
        else:
            start_date, end_date = default_start, today

        with st.container(border=True):
            st.markdown(
                """
                <div class="input-heading">Portfolio Tickers</div>
                <div class="input-copy">Add at least 5 stock tickers (maximum 10). Type a symbol and press Enter to add it.</div>
                """,
                unsafe_allow_html=True,
            )

            with st.form("portfolio_inputs", border=False, clear_on_submit=False):
                selected_tickers = st.multiselect(
                    "Selected assets",
                    options=POPULAR_TICKERS,
                    default=["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN"],
                    max_selections=10,
                    accept_new_options=True,
                    placeholder="Ticker, e.g. TSLA",
                    label_visibility="collapsed",
                    help="Select an existing symbol or type a new ticker and press Enter.",
                )

                st.divider()
                source_col, spacer_col, run_col = st.columns(
                    [1.8, 3.3, 2.1], gap="medium", vertical_alignment="bottom"
                )
                with source_col:
                    source = st.selectbox(
                        "Data source",
                        ["Demo data (offline)", "Yahoo Finance (live)"],
                        help="Demo data is deterministic and works without internet access.",
                    )
                with spacer_col:
                    st.caption("Select the portfolio first, then run the analysis.")
                with run_col:
                    submitted = st.form_submit_button(
                        "▶  Run Portfolio Analysis",
                        type="primary",
                        use_container_width=True,
                    )

        normalized_tickers = tuple(
            dict.fromkeys(
                str(ticker).strip().upper()
                for ticker in selected_tickers
                if str(ticker).strip()
            )
        )
        return submitted, {
            "tickers": normalized_tickers,
            "start_date": start_date,
            "end_date": end_date,
            "initial_capital": float(initial_capital),
            "risk_free_rate": float(risk_free_percent) / 100.0,
            "source": source,
            "cache_revision": DASHBOARD_VERSION,
        }

    @staticmethod
    def render_empty_state() -> None:
        """Show guidance before the first analysis."""
        st.write("")
        with st.container(border=True):
            st.markdown(
                """
                <div class="empty-state">
                    <div class="empty-icon">↗</div>
                    <div class="empty-title">Your portfolio analysis is ready to begin</div>
                    <div class="empty-copy">Choose at least five tickers above, confirm the time range and capital assumptions, then select Run Portfolio Analysis to generate the allocation, holdings, performance, and efficient frontier.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    @staticmethod
    def render_metric_card(
        label: str,
        value: str,
        helper: str,
        icon: str,
        negative: bool = False,
        muted_helper: bool = False,
    ) -> None:
        """Render one custom KPI card."""
        value_class = "metric-value negative" if negative else "metric-value"
        helper_class = "metric-helper muted" if muted_helper else "metric-helper"
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-top">
                    <div class="metric-label">{escape(label)}</div>
                    <div class="metric-icon">{escape(icon)}</div>
                </div>
                <div class="{value_class}">{escape(value)}</div>
                <div class="{helper_class}">{escape(helper)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    @staticmethod
    def render_metrics(result: AnalysisResult) -> None:
        """Render the four headline portfolio KPIs."""
        metrics = result.metrics
        columns = st.columns(4, gap="medium")
        with columns[0]:
            DashboardApp.render_metric_card(
                "Final portfolio value",
                f"${metrics['Final Portfolio Value']:,.0f}",
                f"{metrics['Cumulative Return']:+.2%} total return",
                "▣",
            )
        with columns[1]:
            DashboardApp.render_metric_card(
                "Annualized return",
                f"{metrics['Annualized Return']:.2%}",
                f"{metrics['Profit']:+,.0f} USD profit / loss",
                "↗",
            )
        with columns[2]:
            DashboardApp.render_metric_card(
                "Sharpe ratio",
                f"{metrics['Sharpe Ratio']:.2f}",
                "Risk-adjusted return",
                "◎",
                muted_helper=True,
            )
        with columns[3]:
            DashboardApp.render_metric_card(
                "Max drawdown",
                f"{metrics['Max Drawdown']:.2%}",
                f"Volatility {metrics['Annualized Volatility']:.1%}",
                "♢",
                negative=metrics["Max Drawdown"] < 0,
                muted_helper=True,
            )

    @staticmethod
    def performance_figure(result: AnalysisResult) -> go.Figure:
        """Create the cumulative portfolio-value area chart."""
        values = result.portfolio_values
        initial_capital = result.portfolio.initial_capital
        figure = go.Figure()
        figure.add_trace(
            go.Scatter(
                x=values.index,
                y=values.values,
                mode="lines",
                name="Portfolio value",
                line=dict(color=BLUE, width=2.7),
                fill="tozeroy",
                fillcolor="rgba(85,105,210,.10)",
                hovertemplate="%{x|%d %b %Y}<br><b>$%{y:,.2f}</b><extra></extra>",
            )
        )
        figure.add_hline(
            y=initial_capital,
            line_dash="dot",
            line_color="#B6C0D5",
            annotation_text="Initial capital",
            annotation_font_color="#7585A5",
        )
        figure.update_xaxes(title=None)
        figure.update_yaxes(title=None, tickprefix="$", tickformat="~s", rangemode="tozero")
        return base_chart_layout(figure, 430)

    @staticmethod
    def allocation_figure(result: AnalysisResult) -> go.Figure:
        """Create the optimized-weight doughnut chart."""
        weights = result.portfolio.weights
        assert weights is not None
        display_weights = weights[weights > 0.0001]
        figure = go.Figure(
            go.Pie(
                labels=display_weights.index,
                values=display_weights.values,
                hole=0.66,
                marker=dict(colors=PALETTE, line=dict(color="#FFFFFF", width=3)),
                textinfo="none",
                hovertemplate="%{label}<br><b>%{value:.2%}</b><extra></extra>",
                sort=False,
            )
        )
        figure.add_annotation(
            text="MAX<br><span style='font-size:11px;color:#7B89A6'>SHARPE</span>",
            showarrow=False,
            font=dict(size=17, color=NAVY),
        )
        figure = base_chart_layout(figure, 390)
        figure.update_layout(
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="middle",
                y=.5,
                xanchor="left",
                x=1.0,
                font=dict(color=NAVY, size=11),
            ),
        )
        return figure

    @staticmethod
    def asset_performance_figure(result: AnalysisResult) -> go.Figure:
        """Create the normalized asset-performance line chart."""
        normalized = result.prices.divide(result.prices.iloc[0]).multiply(100.0)
        long_prices = normalized.rename_axis("Date").reset_index().melt(
            id_vars="Date", var_name="Ticker", value_name="Indexed Price"
        )
        figure = px.line(
            long_prices,
            x="Date",
            y="Indexed Price",
            color="Ticker",
            color_discrete_sequence=PALETTE,
        )
        figure.update_traces(
            line=dict(width=2.1),
            hovertemplate="%{x|%d %b %Y}<br>Index: %{y:,.1f}<extra></extra>",
        )
        figure.add_hline(y=100, line_dash="dot", line_color="#C8D0DF")
        figure.update_xaxes(title=None)
        figure.update_yaxes(title=None)
        return base_chart_layout(figure, 430)

    @staticmethod
    def frontier_figure(result: AnalysisResult) -> go.Figure:
        """Create a single-blue efficient frontier and highlight the optimum."""
        frontier = result.efficient_frontier.sort_values("Annualized Return")
        figure = go.Figure()
        figure.add_trace(
            go.Scatter(
                x=frontier["Annualized Volatility"],
                y=frontier["Annualized Return"],
                mode="lines+markers",
                name="Efficient Frontier",
                line=dict(color=BLUE, width=3, shape="spline", smoothing=0.65),
                marker=dict(size=7, color=BLUE, line=dict(width=1, color="#FFFFFF")),
                customdata=frontier["Sharpe Ratio"],
                hovertemplate=(
                    "Volatility: %{x:.2%}<br>Return: %{y:.2%}"
                    "<br>Sharpe: %{customdata:.2f}<extra></extra>"
                ),
            )
        )

        portfolio = result.portfolio
        figure.add_trace(
            go.Scatter(
                x=[portfolio.annual_volatility],
                y=[portfolio.expected_annual_return],
                mode="markers+text",
                name="Maximum Sharpe Portfolio",
                text=["Maximum Sharpe"],
                textposition="bottom right",
                textfont=dict(color=ROSE, size=11),
                marker=dict(
                    size=17,
                    color=ROSE,
                    symbol="star",
                    line=dict(width=1.5, color="#FFFFFF"),
                ),
                hovertemplate=(
                    "Maximum Sharpe Portfolio<br>Volatility: %{x:.2%}"
                    "<br>Return: %{y:.2%}<extra></extra>"
                ),
            )
        )

        asset_returns = result.daily_returns.mean() * 252
        asset_volatility = result.daily_returns.std() * (252**0.5)
        for index, ticker in enumerate(asset_returns.index):
            figure.add_trace(
                go.Scatter(
                    x=[asset_volatility[ticker]],
                    y=[asset_returns[ticker]],
                    mode="markers+text",
                    name=ticker,
                    text=[ticker],
                    textposition="top center",
                    textfont=dict(color=NAVY, size=10),
                    marker=dict(size=10, color=PALETTE[index % len(PALETTE)]),
                    hovertemplate=(
                        f"{ticker}<br>Volatility: %{{x:.2%}}"
                        "<br>Return: %{y:.2%}<extra></extra>"
                    ),
                    showlegend=False,
                )
            )

        figure.update_xaxes(title="Annualized Volatility", tickformat=".0%")
        figure.update_yaxes(title="Expected Annual Return", tickformat=".0%")
        return base_chart_layout(figure, 500)

    @staticmethod
    def holdings_html(result: AnalysisResult) -> str:
        """Build the holdings table shown beside asset performance."""
        weights = result.portfolio.weights
        assert weights is not None
        final_value = result.metrics["Final Portfolio Value"]
        asset_returns = result.prices.iloc[-1].divide(result.prices.iloc[0]).subtract(1.0)
        rows: list[str] = []

        for index, ticker in enumerate(weights.index):
            color = PALETTE[index % len(PALETTE)]
            sector = SECTOR_LABELS.get(ticker, "Listed Equity")
            weight = float(weights[ticker])
            value = weight * final_value
            period_return = float(asset_returns[ticker])
            return_class = "positive" if period_return >= 0 else "negative"
            initials = escape(ticker[:2])
            rows.append(
                f'<div class="holding-row">'
                f'<div class="asset-cell">'
                f'<div class="asset-avatar" style="background:{color}">{initials}</div>'
                f'<div><div class="asset-ticker">{escape(ticker)}</div>'
                f'<div class="asset-sector">{escape(sector)}</div></div></div>'
                f'<div class="holding-number">{weight:.1%}</div>'
                f'<div class="holding-number">${value:,.0f}'
                f'<div class="holding-return {return_class}">{period_return:+.1%}</div>'
                f'</div></div>'
            )

        return (
            "<div class='holdings-table'>"
            "<div class='holding-head'><div>ASSET</div><div style='text-align:right'>WEIGHT</div>"
            "<div style='text-align:right'>VALUE</div></div>"
            + "".join(rows)
            + "</div>"
        )

    @staticmethod
    def render_analysis(result: AnalysisResult) -> None:
        """Render every result section in the approved design order."""
        start = result.prices.index.min().strftime("%d %b %Y")
        end = result.prices.index.max().strftime("%d %b %Y")
        st.markdown(
            f'<div class="results-context">● {escape(result.data_source)} &nbsp;·&nbsp; '
            f'{start} — {end} &nbsp;·&nbsp; {len(result.daily_returns):,} observations</div>',
            unsafe_allow_html=True,
        )
        DashboardApp.render_metrics(result)
        st.write("")

        performance_col, allocation_col = st.columns([1.48, 1], gap="medium")
        with performance_col:
            with st.container(border=True):
                section_heading("Portfolio Performance", "Cumulative value over time")
                st.plotly_chart(
                    DashboardApp.performance_figure(result),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
        with allocation_col:
            with st.container(border=True):
                section_heading("Optimal Allocation", "Maximum-Sharpe portfolio weights")
                st.plotly_chart(
                    DashboardApp.allocation_figure(result),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )

        st.write("")
        assets_col, holdings_col = st.columns([1.48, 1], gap="medium")
        with assets_col:
            with st.container(border=True):
                section_heading("Asset Performance", "Normalized to 100 at the period start")
                st.plotly_chart(
                    DashboardApp.asset_performance_figure(result),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
        with holdings_col:
            with st.container(border=True):
                section_heading("Holdings", "Current position breakdown")
                # st.html renders the complete component directly. Markdown would
                # interpret indented HTML rows as code blocks.
                st.html(DashboardApp.holdings_html(result))

        st.write("")
        with st.container(border=True):
            section_heading("Efficient Frontier", "Risk–return opportunity set")
            chart_col, stats_col = st.columns([4.5, 1.15], gap="large")
            with chart_col:
                st.plotly_chart(
                    DashboardApp.frontier_figure(result),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
            with stats_col:
                st.write("")
                st.markdown(
                    f"""
                    <div class="frontier-stat">
                        <div class="frontier-stat-label">Expected return</div>
                        <div class="frontier-stat-value">{result.portfolio.expected_annual_return:.2%}</div>
                    </div>
                    <div class="frontier-stat">
                        <div class="frontier-stat-label">Annualized volatility</div>
                        <div class="frontier-stat-value">{result.portfolio.annual_volatility:.2%}</div>
                    </div>
                    <div class="frontier-stat">
                        <div class="frontier-stat-label">Sharpe ratio</div>
                        <div class="frontier-stat-value">{result.portfolio.sharpe_ratio:.2f}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with st.expander("Methodology and data export"):
            st.markdown(
                """
                - Daily returns are calculated from adjusted closing prices.
                - Expected returns and covariance are annualized using 252 trading days.
                - The optimizer maximizes the Sharpe ratio with non-negative weights that sum to 100%.
                - The historical portfolio series assumes daily rebalancing and excludes fees, taxes, and slippage.
                """
            )
            export = pd.DataFrame(
                {
                    "Portfolio Value": result.portfolio_values,
                    "Daily Return": result.portfolio_daily_returns.reindex(
                        result.portfolio_values.index
                    ),
                }
            )
            st.download_button(
                "Download portfolio history (CSV)",
                data=export.to_csv(index_label="Date").encode("utf-8"),
                file_name="optimized_portfolio_history.csv",
                mime="text/csv",
            )

    @staticmethod
    def render_course_header() -> None:
        """Render the shared course identity above both workflow tabs."""
        st.markdown(
            """
            <div class="course-header">Team 1 - Courses : Intro to Python</div>
            <div class="tracker-badge">Transaction-Based Tracker</div>
            """,
            unsafe_allow_html=True,
        )

    def run_optimization_tab(self) -> None:
        """Run the existing planning and optimization workflow."""
        submitted, inputs = self.render_header_and_inputs()

        if submitted:
            try:
                with st.spinner("Preparing market data and optimizing the portfolio…"):
                    st.session_state["analysis_result"] = run_analysis(**inputs)
                st.session_state.pop("analysis_error", None)
            except PortfolioDashboardError as exc:
                st.session_state.pop("analysis_result", None)
                st.session_state["analysis_error"] = str(exc)
            except Exception as exc:
                st.session_state.pop("analysis_result", None)
                st.session_state["analysis_error"] = f"The analysis could not be completed: {exc}"

        if "analysis_error" in st.session_state:
            st.error(st.session_state["analysis_error"])
            st.info(
                "Check the selected tickers and dates, or use Demo data (offline) "
                "when an internet connection is unavailable."
            )

        result = st.session_state.get("analysis_result")
        if result is None:
            self.render_empty_state()
        else:
            self.render_analysis(result)

        st.caption(
            "Educational analytics only. Historical results do not guarantee future performance."
        )

    def run(self) -> None:
        """Run Portfolio Management first and Portfolio Optimization second."""
        # Import after set_page_config so cached Streamlit functions in the
        # management module cannot run before page configuration.
        from portfolio_dashboard.management_ui import PortfolioManagementDashboard

        self.render_course_header()
        management_tab, optimization_tab = st.tabs(
            ["Portfolio Management", "Portfolio Optimization"]
        )
        with management_tab:
            PortfolioManagementDashboard().render()
        with optimization_tab:
            self.run_optimization_tab()


if __name__ == "__main__":
    DashboardApp().run()
