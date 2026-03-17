"""
Streamlit dashboard — Watchlist sentiment, news feed, alerts, and cost tracking.

Run with: streamlit run poc/dashboard.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import datetime

from config import WATCHLIST, SENTIMENT_ALERT_THRESHOLD, SENTIMENT_POSITIVE_THRESHOLD
from signals import get_ticker_sentiment_summary, generate_alerts
from fetcher import fetch_all, get_all_news_from_cache
from cost_tracker import get_spend_summary

st.set_page_config(
    page_title="NLP Signal Dashboard",
    page_icon="📊",
    layout="wide",
)

st.title("📊 NLP Sentiment Dashboard")
st.caption("Powered by BigData.com (RavenPack) — POC Demo")

# Sidebar — Controls & Cost Tracker
with st.sidebar:
    st.header("Controls")

    if st.button("🔄 Refresh Data (Mock)", type="primary"):
        with st.spinner("Fetching mock data..."):
            fetch_all(use_mock=True)
        st.success("Data refreshed!")
        st.rerun()

    if st.button("🌐 Refresh Data (Live API)"):
        with st.spinner("Fetching from BigData API..."):
            fetch_all(use_mock=False)
        st.success("Data refreshed!")
        st.rerun()

    st.divider()
    st.header("💰 Cost Tracker")
    spend = get_spend_summary()
    col1, col2 = st.columns(2)
    col1.metric("Today", f"${spend['today_usd']:.2f}")
    col2.metric("All Time", f"${spend['all_time_usd']:.2f}")
    st.progress(
        min(spend["today_usd"] / spend["daily_budget_usd"], 1.0),
        text=f"${spend['remaining_usd']:.2f} remaining of ${spend['daily_budget_usd']:.2f} daily budget",
    )
    st.caption(f"{spend['today_calls']} API calls today")

# Get data
summaries = get_ticker_sentiment_summary()
alerts = generate_alerts(summaries)

# Alert Banner
if alerts:
    negative_alerts = [a for a in alerts if a["type"] == "negative"]
    positive_alerts = [a for a in alerts if a["type"] == "positive"]

    if negative_alerts:
        for a in negative_alerts:
            st.error(f"⚠️ **{a['ticker']}** — {a['message']}")
    if positive_alerts:
        for a in positive_alerts:
            st.success(f"📈 **{a['ticker']}** — {a['message']}")
    st.divider()

if not summaries:
    st.info("No data yet. Click **Refresh Data (Mock)** in the sidebar to generate sample data.")
    st.stop()

# Sentiment Overview — Bar Chart
st.header("Watchlist Sentiment Overview")

tickers = [s["ticker"] for s in summaries]
sentiments = [s["avg_sentiment"] for s in summaries]
colors = [
    "#ef4444" if s < SENTIMENT_ALERT_THRESHOLD
    else "#22c55e" if s > SENTIMENT_POSITIVE_THRESHOLD
    else "#94a3b8"
    for s in sentiments
]

fig = go.Figure(
    data=[
        go.Bar(
            x=tickers,
            y=sentiments,
            marker_color=colors,
            text=[f"{s:+.2f}" for s in sentiments],
            textposition="outside",
        )
    ]
)
fig.update_layout(
    yaxis_title="Avg Sentiment",
    xaxis_title="Ticker",
    height=400,
    margin=dict(t=20),
    yaxis_range=[-1, 1],
)
fig.add_hline(y=SENTIMENT_ALERT_THRESHOLD, line_dash="dash", line_color="red", annotation_text="Alert threshold")
fig.add_hline(y=SENTIMENT_POSITIVE_THRESHOLD, line_dash="dash", line_color="green", annotation_text="Positive threshold")
st.plotly_chart(fig, use_container_width=True)

# Detailed Table
st.header("Ticker Details")

table_data = []
for s in summaries:
    sentiment_val = s["avg_sentiment"]
    if sentiment_val < SENTIMENT_ALERT_THRESHOLD:
        status = "🔴 Alert"
    elif sentiment_val > SENTIMENT_POSITIVE_THRESHOLD:
        status = "🟢 Positive"
    else:
        status = "⚪ Neutral"

    table_data.append({
        "Status": status,
        "Ticker": s["ticker"],
        "Name": s["name"],
        "Avg Sentiment": f"{sentiment_val:+.3f}",
        "Articles": s["article_count"],
        "Latest Headline": s["latest_title"][:60],
        "Source": s["latest_source"],
    })

st.dataframe(table_data, use_container_width=True, hide_index=True)

# News Feed
st.header("📰 Latest News")

all_news = get_all_news_from_cache()

ticker_filter = st.selectbox(
    "Filter by ticker",
    ["All"] + [s["ticker"] for s in WATCHLIST],
)

if ticker_filter != "All":
    all_news = [n for n in all_news if n["ticker"] == ticker_filter]

for item in all_news[:30]:
    sentiment = item.get("sentiment_score", 0)
    if sentiment and sentiment < SENTIMENT_ALERT_THRESHOLD:
        icon = "🔴"
    elif sentiment and sentiment > SENTIMENT_POSITIVE_THRESHOLD:
        icon = "🟢"
    else:
        icon = "⚪"

    with st.container():
        cols = st.columns([1, 8, 2])
        cols[0].write(icon)
        cols[1].markdown(
            f"**{item.get('title', 'Untitled')}**  \n"
            f"_{item.get('source', '')}_ — {item.get('ticker', '')} — "
            f"Sentiment: {sentiment:+.2f}"
        )
        published = item.get("published_at", "")
        if published:
            try:
                dt = datetime.datetime.fromisoformat(published.replace("Z", "+00:00"))
                cols[2].caption(dt.strftime("%b %d, %H:%M"))
            except (ValueError, TypeError):
                cols[2].caption(published[:16])
