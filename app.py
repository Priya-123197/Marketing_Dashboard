
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Marketing Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Marketing Performance Dashboard")
st.caption("Analyze campaign results, customer engagement, and return on investment.")

# Load dataset
df = pd.read_csv("data/marketing_campaign_data.csv")
df["date"] = pd.to_datetime(df["date"])

# Calculate marketing metrics
df["CTR (%)"] = (
    df["clicks"] / df["impressions"].replace(0, pd.NA) * 100
).fillna(0)

df["Conversion Rate (%)"] = (
    df["conversions"] / df["clicks"].replace(0, pd.NA) * 100
).fillna(0)

df["ROI (%)"] = (
    (df["revenue"] - df["spend"])
    / df["spend"].replace(0, pd.NA) * 100
).fillna(0)

# Sidebar filters
st.sidebar.header("Dashboard Filters")

campaigns = st.sidebar.multiselect(
    "Select campaigns",
    sorted(df["campaign"].unique()),
    default=sorted(df["campaign"].unique())
)

channels = st.sidebar.multiselect(
    "Select channels",
    sorted(df["channel"].unique()),
    default=sorted(df["channel"].unique())
)

filtered = df[
    df["campaign"].isin(campaigns)
    & df["channel"].isin(channels)
].copy()

if filtered.empty:
    st.warning("Select at least one campaign and one channel.")
    st.stop()

# KPI calculations
total_spend = filtered["spend"].sum()
total_revenue = filtered["revenue"].sum()
total_clicks = filtered["clicks"].sum()
total_conversions = filtered["conversions"].sum()

ctr = (
    total_clicks / filtered["impressions"].sum() * 100
    if filtered["impressions"].sum() else 0
)

conversion_rate = (
    total_conversions / total_clicks * 100
    if total_clicks else 0
)

roi = (
    (total_revenue - total_spend) / total_spend * 100
    if total_spend else 0
)

# KPI cards
a, b, c, d = st.columns(4)
a.metric("Total Revenue", f"₹{total_revenue:,.0f}")
b.metric("Total Spend", f"₹{total_spend:,.0f}")
c.metric("Click-through Rate", f"{ctr:.2f}%")
d.metric("ROI", f"{roi:.2f}%")

e, f = st.columns(2)
e.metric("Total Clicks", f"{total_clicks:,.0f}")
f.metric("Total Conversions", f"{total_conversions:,.0f}")

st.divider()

# Revenue by campaign
st.subheader("Revenue by Campaign")
campaign_data = (
    filtered.groupby("campaign", as_index=False)["revenue"]
    .sum()
    .sort_values("revenue", ascending=False)
)

fig1 = px.bar(
    campaign_data,
    x="campaign",
    y="revenue",
    color="campaign",
    title="Total Revenue by Campaign"
)
st.plotly_chart(fig1, use_container_width=True)

# Spend versus revenue by channel
st.subheader("Channel Performance")
channel_data = (
    filtered.groupby("channel", as_index=False)[["spend", "revenue"]]
    .sum()
    .melt(
        id_vars="channel",
        var_name="Metric",
        value_name="Amount"
    )
)

fig2 = px.bar(
    channel_data,
    x="channel",
    y="Amount",
    color="Metric",
    barmode="group",
    title="Marketing Spend vs Revenue by Channel"
)
st.plotly_chart(fig2, use_container_width=True)

# Performance over time
st.subheader("Revenue Trend Over Time")
daily_data = (
    filtered.groupby("date", as_index=False)["revenue"].sum()
)

fig3 = px.line(
    daily_data,
    x="date",
    y="revenue",
    title="Daily Revenue Trend",
    markers=True
)
st.plotly_chart(fig3, use_container_width=True)

# Data table
with st.expander("View filtered campaign data"):
    st.dataframe(filtered, use_container_width=True)

st.success("Dashboard loaded successfully!")
