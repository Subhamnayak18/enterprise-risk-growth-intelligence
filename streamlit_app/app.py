import streamlit as st
import pandas as pd
from pathlib import Path

# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="Enterprise Risk & Growth Intelligence App",
    page_icon="📊",
    layout="wide"
)

# -----------------------------
# Styling
# -----------------------------
st.markdown(
    """
    <style>
    .stApp {
        background-color: #041C2C;
        color: #FFFFFF;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #FFFFFF;
        margin-bottom: 0px;
    }

    .subtitle {
        font-size: 15px;
        color: #B8C7D9;
        margin-bottom: 25px;
    }

    .metric-card {
        background-color: #0B3046;
        padding: 18px;
        border-radius: 16px;
        border: 1px solid #0F8D88;
        box-shadow: 0px 0px 12px rgba(0, 209, 178, 0.18);
    }

    .section-header {
        font-size: 22px;
        font-weight: 700;
        color: #00D1B2;
        margin-top: 20px;
        margin-bottom: 10px;
    }

    div[data-testid="stMetric"] {
        background-color: #0B3046;
        padding: 16px;
        border-radius: 16px;
        border: 1px solid #0F8D88;
    }

    div[data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    div[data-testid="stMetricLabel"] {
        color: #B8C7D9;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# File paths
# -----------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"

TRANSACTION_RISK_FILE = DATA_DIR / "transaction_risk_scores.csv"
PARTNER_HEALTH_FILE = DATA_DIR / "partner_health_score.csv"
DEMAND_FORECAST_FILE = DATA_DIR / "demand_forecast.csv"
RECOMMENDATIONS_FILE = DATA_DIR / "action_recommendations.csv"
ROI_FILE = DATA_DIR / "roi_simulation_table.csv"


# -----------------------------
# Data loading
# -----------------------------
@st.cache_data
def load_csv(path):
    return pd.read_csv(path)


transaction_risk = load_csv(TRANSACTION_RISK_FILE)
partner_health = load_csv(PARTNER_HEALTH_FILE)
demand_forecast = load_csv(DEMAND_FORECAST_FILE)
recommendations = load_csv(RECOMMENDATIONS_FILE)
roi_simulation = load_csv(ROI_FILE)


# -----------------------------
# Helper functions
# -----------------------------
def format_number(value):
    try:
        value = float(value)
        if abs(value) >= 1_000_000:
            return f"{value / 1_000_000:.2f}M"
        if abs(value) >= 1_000:
            return f"{value / 1_000:.2f}K"
        return f"{value:,.0f}"
    except Exception:
        return value


def format_percent(value):
    try:
        value = float(value)
        if value <= 1:
            return f"{value * 100:.2f}%"
        return f"{value:.2f}%"
    except Exception:
        return value


def safe_column(df, possible_columns):
    for col in possible_columns:
        if col in df.columns:
            return col
    return None


# -----------------------------
# Header
# -----------------------------
st.markdown(
    '<div class="main-title">Enterprise Risk & Growth Intelligence App</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Decision intelligence app for risk monitoring, partner health, demand forecasting, recommendations, and ROI simulation.</div>',
    unsafe_allow_html=True
)

# -----------------------------
# Sidebar filters
# -----------------------------
st.sidebar.title("Filters")

risk_segment_col = safe_column(transaction_risk, ["risk_segment"])
payment_col = safe_column(transaction_risk, ["payment_method"])
city_col = safe_column(transaction_risk, ["city"])
region_col = safe_column(transaction_risk, ["region"])

filtered_risk = transaction_risk.copy()

if risk_segment_col:
    risk_options = sorted(filtered_risk[risk_segment_col].dropna().unique())
    selected_risk = st.sidebar.multiselect("Risk Segment", risk_options, default=risk_options)
    filtered_risk = filtered_risk[filtered_risk[risk_segment_col].isin(selected_risk)]

if payment_col:
    payment_options = sorted(filtered_risk[payment_col].dropna().unique())
    selected_payment = st.sidebar.multiselect("Payment Method", payment_options, default=payment_options)
    filtered_risk = filtered_risk[filtered_risk[payment_col].isin(selected_payment)]

if region_col:
    region_options = sorted(filtered_risk[region_col].dropna().unique())
    selected_region = st.sidebar.multiselect("Region", region_options, default=region_options)
    filtered_risk = filtered_risk[filtered_risk[region_col].isin(selected_region)]

if city_col:
    city_options = sorted(filtered_risk[city_col].dropna().unique())
    selected_city = st.sidebar.multiselect("City", city_options, default=city_options[:10])
    if selected_city:
        filtered_risk = filtered_risk[filtered_risk[city_col].isin(selected_city)]


# -----------------------------
# Tabs
# -----------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Executive Overview",
        "Transaction Risk",
        "Partner Health",
        "Demand Forecast",
        "Recommendations & ROI"
    ]
)

# -----------------------------
# Tab 1: Executive Overview
# -----------------------------
with tab1:
    st.markdown('<div class="section-header">Executive Overview</div>', unsafe_allow_html=True)

    transaction_value_col = safe_column(filtered_risk, ["transaction_value", "order_value"])
    failed_col = safe_column(filtered_risk, ["is_failed"])
    returned_col = safe_column(filtered_risk, ["is_returned"])
    cod_col = safe_column(filtered_risk, ["is_cod"])
    revenue_at_risk_col = safe_column(filtered_risk, ["revenue_at_risk"])

    total_transactions = len(filtered_risk)
    total_value = filtered_risk[transaction_value_col].sum() if transaction_value_col else 0
    failure_rate = filtered_risk[failed_col].mean() if failed_col else 0
    return_rate = filtered_risk[returned_col].mean() if returned_col else 0
    cod_share = filtered_risk[cod_col].mean() if cod_col else 0
    revenue_at_risk = filtered_risk[revenue_at_risk_col].sum() if revenue_at_risk_col else 0

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Transactions", format_number(total_transactions))
    c2.metric("Transaction Value", format_number(total_value))
    c3.metric("Failure Rate", format_percent(failure_rate))
    c4.metric("Return Rate", format_percent(return_rate))
    c5.metric("COD Share", format_percent(cod_share))
    c6.metric("Revenue at Risk", format_number(revenue_at_risk))

    st.markdown("### Transaction Risk Snapshot")

    if risk_segment_col and transaction_value_col:
        risk_summary = (
            filtered_risk
            .groupby(risk_segment_col)[transaction_value_col]
            .sum()
            .reset_index()
            .sort_values(transaction_value_col, ascending=False)
        )
        st.bar_chart(risk_summary.set_index(risk_segment_col))

    st.dataframe(filtered_risk.head(20), use_container_width=True)


# -----------------------------
# Tab 2: Transaction Risk
# -----------------------------
with tab2:
    st.markdown('<div class="section-header">Transaction Risk Monitoring</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Filtered Transactions", format_number(len(filtered_risk)))
    c2.metric("Failure Rate", format_percent(failure_rate))
    c3.metric("Return Rate", format_percent(return_rate))
    c4.metric("Revenue at Risk", format_number(revenue_at_risk))

    if payment_col and failed_col:
        payment_risk = (
            filtered_risk
            .groupby(payment_col)[failed_col]
            .mean()
            .reset_index()
            .sort_values(failed_col, ascending=False)
        )
        payment_risk[failed_col] = payment_risk[failed_col] * 100
        st.markdown("### Failure Rate by Payment Method")
        st.bar_chart(payment_risk.set_index(payment_col))

    if city_col and failed_col:
        city_risk = (
            filtered_risk
            .groupby(city_col)[failed_col]
            .mean()
            .reset_index()
            .sort_values(failed_col, ascending=False)
            .head(10)
        )
        city_risk[failed_col] = city_risk[failed_col] * 100
        st.markdown("### Top Cities by Failure Rate")
        st.dataframe(city_risk, use_container_width=True)


# -----------------------------
# Tab 3: Partner Health
# -----------------------------
with tab3:
    st.markdown('<div class="section-header">Partner Health</div>', unsafe_allow_html=True)

    partner_score_col = safe_column(partner_health, ["partner_health_score"])
    partner_segment_col = safe_column(partner_health, ["partner_segment"])
    partner_status_col = safe_column(partner_health, ["partner_status"])

    total_partners = len(partner_health)
    avg_health = partner_health[partner_score_col].mean() if partner_score_col else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Partners", format_number(total_partners))
    c2.metric("Avg Health Score", f"{avg_health:.2f}")
    if partner_segment_col:
        at_risk_count = partner_health[partner_health[partner_segment_col].astype(str).str.contains("risk", case=False, na=False)].shape[0]
        c3.metric("At-Risk Partners", format_number(at_risk_count))

    if partner_segment_col:
        st.markdown("### Partner Segment Distribution")
        segment_summary = partner_health[partner_segment_col].value_counts().reset_index()
        segment_summary.columns = ["Segment", "Count"]
        st.bar_chart(segment_summary.set_index("Segment"))

    st.markdown("### Partner Health Table")
    st.dataframe(partner_health.head(25), use_container_width=True)


# -----------------------------
# Tab 4: Demand Forecast
# -----------------------------
with tab4:
    st.markdown('<div class="section-header">Demand Forecast</div>', unsafe_allow_html=True)

    forecast_demand_col = safe_column(demand_forecast, ["forecasted_demand"])
    forecast_month_col = safe_column(demand_forecast, ["forecast_month"])
    forecast_city_col = safe_column(demand_forecast, ["city"])
    forecast_category_col = safe_column(demand_forecast, ["category"])
    forecast_region_col = safe_column(demand_forecast, ["region"])

    total_forecast = demand_forecast[forecast_demand_col].sum() if forecast_demand_col else 0
    avg_forecast = demand_forecast[forecast_demand_col].mean() if forecast_demand_col else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Forecast Records", format_number(len(demand_forecast)))
    c2.metric("Total Forecast Demand", format_number(total_forecast))
    c3.metric("Avg Forecast Demand", format_number(avg_forecast))

    if forecast_month_col and forecast_demand_col:
        forecast_trend = (
            demand_forecast
            .groupby(forecast_month_col)[forecast_demand_col]
            .sum()
            .reset_index()
            .sort_values(forecast_month_col)
        )
        st.markdown("### Forecasted Demand Trend")
        st.line_chart(forecast_trend.set_index(forecast_month_col))

    if forecast_city_col and forecast_demand_col:
        top_cities = (
            demand_forecast
            .groupby(forecast_city_col)[forecast_demand_col]
            .sum()
            .reset_index()
            .sort_values(forecast_demand_col, ascending=False)
            .head(10)
        )
        st.markdown("### Top Forecast Demand Cities")
        st.bar_chart(top_cities.set_index(forecast_city_col))

    st.markdown("### Demand Forecast Data")
    st.dataframe(demand_forecast.head(25), use_container_width=True)


# -----------------------------
# Tab 5: Recommendations & ROI
# -----------------------------
with tab5:
    st.markdown('<div class="section-header">Recommendations & ROI</div>', unsafe_allow_html=True)

    priority_col = safe_column(recommendations, ["priority_band"])
    action_type_col = safe_column(recommendations, ["action_type"])
    owner_col = safe_column(recommendations, ["business_owner"])
    score_col = safe_column(recommendations, ["priority_score"])

    total_recommendations = len(recommendations)
    critical_actions = recommendations[recommendations[priority_col].astype(str).str.lower() == "critical"].shape[0] if priority_col else 0
    avg_priority_score = recommendations[score_col].mean() if score_col else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Recommendations", format_number(total_recommendations))
    c2.metric("Critical Actions", format_number(critical_actions))
    c3.metric("Avg Priority Score", f"{avg_priority_score:.2f}")

    if priority_col:
        st.markdown("### Recommendations by Priority")
        priority_summary = recommendations[priority_col].value_counts().reset_index()
        priority_summary.columns = ["Priority", "Count"]
        st.bar_chart(priority_summary.set_index("Priority"))

    if action_type_col:
        st.markdown("### Recommendations by Action Type")
        action_summary = recommendations[action_type_col].value_counts().reset_index()
        action_summary.columns = ["Action Type", "Count"]
        st.bar_chart(action_summary.set_index("Action Type"))

    st.markdown("### Top Recommended Actions")
    top_recommendations = recommendations.copy()
    if score_col:
        top_recommendations = top_recommendations.sort_values(score_col, ascending=False)
    st.dataframe(top_recommendations.head(25), use_container_width=True)

    st.markdown("### ROI Simulation")
    st.dataframe(roi_simulation, use_container_width=True)