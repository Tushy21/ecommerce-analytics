"""
dashboard/app.py — Streamlit BI Dashboard
==========================================
E-commerce analytics dashboard with 4 pages:
1. Category Revenue Overview
2. Customer Insights
3. Pricing & Demand
4. Delivery & Satisfaction

Run: streamlit run dashboard/app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import warnings
warnings.filterwarnings("ignore")

# ──────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="E-Commerce Analytics Dashboard",
    page_icon="bar_chart",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Clean, minimal CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1rem;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# DATA LOADING
# ──────────────────────────────────────────────
@st.cache_data
def load_data():
    path = os.path.join(os.path.dirname(__file__), "..", "data", "olist_cleaned.parquet")
    if not os.path.exists(path):
        path = "data/olist_cleaned.parquet"
    df = pd.read_parquet(path)
    df["order_purchase_timestamp"] = pd.to_datetime(df["order_purchase_timestamp"])
    return df

df = load_data()


# ──────────────────────────────────────────────
# CHART THEME
# ──────────────────────────────────────────────
COLORS = {
    "primary": "#3366CC",
    "secondary": "#DC3912",
    "accent": "#FF9900",
    "green": "#109618",
    "purple": "#990099",
    "teal": "#0099C6",
}
PALETTE = ["#3366CC", "#DC3912", "#FF9900", "#109618", "#990099",
           "#0099C6", "#DD4477", "#66AA00", "#B82E2E", "#316395"]

def clean_layout(fig, height=420):
    """Simple white-background chart layout."""
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Inter", size=12),
        height=height,
        margin=dict(l=50, r=30, t=45, b=40),
    )
    return fig


# ──────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────
with st.sidebar:
    st.title("E-Commerce Analytics")
    st.markdown("---")

    page = st.radio(
        "Navigate to",
        ["Category Revenue", "Customer Insights", "Pricing & Demand", "Delivery & Satisfaction"],
        index=0,
    )

    st.markdown("---")
    st.subheader("Filters")

    date_range = st.date_input(
        "Date Range",
        value=(df["order_purchase_timestamp"].min().date(), df["order_purchase_timestamp"].max().date()),
        min_value=df["order_purchase_timestamp"].min().date(),
        max_value=df["order_purchase_timestamp"].max().date(),
    )

    all_categories = ["All"] + sorted(df["category"].unique().tolist())
    selected_cat = st.selectbox("Category", all_categories)

    all_states = ["All"] + sorted(df["customer_state"].unique().tolist())
    selected_state = st.selectbox("State", all_states)

# Apply filters
mask = (
    (df["order_purchase_timestamp"].dt.date >= date_range[0])
    & (df["order_purchase_timestamp"].dt.date <= date_range[1])
)
if selected_cat != "All":
    mask &= df["category"] == selected_cat
if selected_state != "All":
    mask &= df["customer_state"] == selected_state

filtered = df[mask].copy()


# ══════════════════════════════════════════════
# PAGE 1: CATEGORY REVENUE
# ══════════════════════════════════════════════
if page == "Category Revenue":
    st.header("Category Revenue Overview")

    # KPIs
    total_rev = filtered["revenue"].sum()
    total_orders = filtered["order_id"].nunique()
    total_cats = filtered["category"].nunique()
    avg_rev_per_order = total_rev / total_orders if total_orders > 0 else 0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Revenue", f"R$ {total_rev:,.0f}")
    k2.metric("Total Orders", f"{total_orders:,}")
    k3.metric("Active Categories", f"{total_cats}")
    k4.metric("Avg Revenue / Order", f"R$ {avg_rev_per_order:,.0f}")

    st.markdown("---")

    # Top categories
    col1, col2 = st.columns([3, 2])

    with col1:
        st.subheader("Top 10 Categories by Revenue")
        cat_rev = (
            filtered.groupby("category")["revenue"].sum()
            .sort_values(ascending=False).head(10).reset_index()
        )
        fig = px.bar(
            cat_rev, x="revenue", y="category", orientation="h",
            color_discrete_sequence=[COLORS["primary"]],
            labels={"revenue": "Revenue (R$)", "category": ""},
        )
        st.plotly_chart(clean_layout(fig, 400), use_container_width=True)

    with col2:
        st.subheader("Revenue Share - Top 10")
        fig = px.pie(
            cat_rev, values="revenue", names="category",
            color_discrete_sequence=PALETTE,
            hole=0.4,
        )
        fig.update_traces(textposition="inside", textinfo="percent+label", textfont_size=9)
        st.plotly_chart(clean_layout(fig, 400), use_container_width=True)

    # Monthly trend
    st.subheader("Monthly Revenue Trend")
    monthly = (
        filtered.groupby("order_month")
        .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"))
        .reset_index()
    )
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=monthly["order_month"], y=monthly["revenue"], name="Revenue",
               marker_color=COLORS["primary"], opacity=0.75),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(x=monthly["order_month"], y=monthly["orders"], name="Orders",
                   line=dict(color=COLORS["secondary"], width=2), mode="lines+markers"),
        secondary_y=True,
    )
    fig.update_yaxes(title_text="Revenue (R$)", secondary_y=False)
    fig.update_yaxes(title_text="Orders", secondary_y=True)
    st.plotly_chart(clean_layout(fig, 370), use_container_width=True)


# ══════════════════════════════════════════════
# PAGE 2: CUSTOMER INSIGHTS
# ══════════════════════════════════════════════
elif page == "Customer Insights":
    st.header("Customer Insights")

    customer_df = (
        filtered.groupby("customer_unique_id")
        .agg(
            order_count=("order_id", "nunique"),
            total_spend=("revenue", "sum"),
            avg_review=("review_score", "mean"),
        )
        .reset_index()
    )
    total_cust = len(customer_df)
    repeat_cust = (customer_df["order_count"] >= 2).sum()
    repeat_pct = repeat_cust / total_cust * 100 if total_cust > 0 else 0
    aov = filtered["price"].mean()
    avg_review = filtered["review_score"].mean()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Unique Customers", f"{total_cust:,}")
    k2.metric("Repeat Purchase Rate", f"{repeat_pct:.1f}%")
    k3.metric("Avg Order Value", f"R$ {aov:,.0f}")
    k4.metric("Avg Review Score", f"{avg_review:.2f} / 5")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Customer Segmentation")
        labels = ["One-time Buyers", "Repeat (2 orders)", "Loyal (3+ orders)"]
        values = [
            (customer_df["order_count"] == 1).sum(),
            (customer_df["order_count"] == 2).sum(),
            (customer_df["order_count"] >= 3).sum(),
        ]
        fig = px.pie(
            names=labels, values=values,
            color_discrete_sequence=[COLORS["secondary"], COLORS["accent"], COLORS["green"]],
            hole=0.45,
        )
        fig.update_traces(textinfo="percent+label", textfont_size=11)
        st.plotly_chart(clean_layout(fig, 370), use_container_width=True)

    with col2:
        st.subheader("AOV by Top Categories")
        aov_cat = (
            filtered.groupby("category")
            .agg(aov=("price", "mean"), count=("order_id", "nunique"))
            .query("count >= 30")
            .sort_values("aov", ascending=False)
            .head(10)
            .reset_index()
        )
        fig = px.bar(
            aov_cat, x="aov", y="category", orientation="h",
            color_discrete_sequence=[COLORS["teal"]],
            labels={"aov": "Avg Order Value (R$)", "category": ""},
        )
        st.plotly_chart(clean_layout(fig, 370), use_container_width=True)

    # AOV trend
    st.subheader("AOV Trend Over Time")
    aov_monthly = filtered.groupby("order_month")["price"].mean().reset_index()
    fig = px.line(
        aov_monthly, x="order_month", y="price",
        markers=True, labels={"price": "AOV (R$)", "order_month": "Month"},
    )
    fig.update_traces(line=dict(color=COLORS["primary"], width=2), marker=dict(size=6))
    st.plotly_chart(clean_layout(fig, 340), use_container_width=True)

    # Spend distribution
    st.subheader("Customer Spend Distribution")
    fig = px.histogram(
        customer_df[customer_df["total_spend"] < customer_df["total_spend"].quantile(0.95)],
        x="total_spend", nbins=50,
        labels={"total_spend": "Total Spend (R$)"},
        color_discrete_sequence=[COLORS["primary"]],
    )
    st.plotly_chart(clean_layout(fig, 310), use_container_width=True)


# ══════════════════════════════════════════════
# PAGE 3: PRICING & DEMAND
# ══════════════════════════════════════════════
elif page == "Pricing & Demand":
    st.header("Pricing & Demand Analysis")

    median_price = filtered["price"].median()
    total_rev = filtered["revenue"].sum()
    peak_hour = filtered.groupby("order_hour")["order_id"].nunique().idxmax()
    weekend_pct = filtered["is_weekend"].mean() * 100

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Median Price", f"R$ {median_price:,.0f}")
    k2.metric("Total Revenue", f"R$ {total_rev:,.0f}")
    k3.metric("Peak Hour", f"{peak_hour}:00")
    k4.metric("Weekend Orders %", f"{weekend_pct:.1f}%")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Orders by Price Range")
        bucket_data = filtered.groupby("price_bucket").agg(
            orders=("order_id", "nunique"),
            revenue=("revenue", "sum"),
        ).reset_index()
        fig = px.bar(
            bucket_data, x="price_bucket", y="orders",
            color_discrete_sequence=[COLORS["primary"]],
            labels={"price_bucket": "Price Range", "orders": "Orders"},
        )
        st.plotly_chart(clean_layout(fig, 370), use_container_width=True)

    with col2:
        st.subheader("Revenue by Price Range")
        fig = px.bar(
            bucket_data, x="price_bucket", y="revenue",
            color_discrete_sequence=[COLORS["accent"]],
            labels={"price_bucket": "Price Range", "revenue": "Revenue (R$)"},
        )
        st.plotly_chart(clean_layout(fig, 370), use_container_width=True)

    # Hourly pattern
    st.subheader("Hourly Purchase Pattern")
    hourly = filtered.groupby("order_hour")["order_id"].nunique().reset_index()
    hourly.columns = ["Hour", "Orders"]
    fig = px.bar(
        hourly, x="Hour", y="Orders",
        color_discrete_sequence=[COLORS["primary"]],
        labels={"Hour": "Hour of Day", "Orders": "Number of Orders"},
    )
    fig.update_layout(xaxis=dict(dtick=1))
    st.plotly_chart(clean_layout(fig, 340), use_container_width=True)

    # Day x Hour heatmap
    st.subheader("Orders Heatmap - Day x Hour")
    pivot = filtered.pivot_table(
        values="order_id", index="order_day_name", columns="order_hour",
        aggfunc="nunique", fill_value=0,
    )
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = pivot.reindex([d for d in day_order if d in pivot.index])
    fig = px.imshow(
        pivot, aspect="auto", color_continuous_scale="Blues",
        labels=dict(x="Hour of Day", y="Day", color="Orders"),
    )
    st.plotly_chart(clean_layout(fig, 370), use_container_width=True)

    # Day-of-week
    st.subheader("Day-of-Week Pattern")
    daily = filtered.groupby("order_day_name")["order_id"].nunique().reset_index()
    daily.columns = ["Day", "Orders"]
    daily["Day"] = pd.Categorical(daily["Day"], categories=day_order, ordered=True)
    daily = daily.sort_values("Day")
    fig = px.bar(
        daily, x="Day", y="Orders",
        color_discrete_sequence=[COLORS["primary"]],
    )
    st.plotly_chart(clean_layout(fig, 310), use_container_width=True)


# ══════════════════════════════════════════════
# PAGE 4: DELIVERY & SATISFACTION
# ══════════════════════════════════════════════
elif page == "Delivery & Satisfaction":
    st.header("Delivery & Satisfaction Analysis")

    valid_delivery = filtered[filtered["delivery_days"].notna()]
    avg_delivery = valid_delivery["delivery_days"].mean()
    median_delivery = valid_delivery["delivery_days"].median()
    on_time = (valid_delivery["delivery_vs_estimate"] >= 0).mean() * 100
    avg_review = filtered["review_score"].mean()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Avg Delivery Time", f"{avg_delivery:.0f} days")
    k2.metric("Median Delivery", f"{median_delivery:.0f} days")
    k3.metric("On-Time Rate", f"{on_time:.1f}%")
    k4.metric("Avg Review Score", f"{avg_review:.2f} / 5")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Delivery Speed vs Satisfaction")
        del_data = valid_delivery.copy()
        del_data["delivery_bucket"] = pd.cut(
            del_data["delivery_days"],
            bins=[0, 7, 14, 21, 30, 200],
            labels=["1-7 days", "8-14 days", "15-21 days", "22-30 days", "30+ days"],
        )
        del_stats = del_data.groupby("delivery_bucket").agg(
            avg_review=("review_score", "mean"),
            orders=("order_id", "nunique"),
        ).reset_index()

        colors_del = ["#109618", "#66AA00", "#FF9900", "#DC3912", "#990099"]
        fig = px.bar(
            del_stats, x="delivery_bucket", y="avg_review",
            color="delivery_bucket", color_discrete_sequence=colors_del,
            text="avg_review",
            labels={"delivery_bucket": "", "avg_review": "Avg Review Score"},
        )
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_layout(showlegend=False, yaxis_range=[1, 5.2])
        st.plotly_chart(clean_layout(fig, 370), use_container_width=True)

    with col2:
        st.subheader("Review Score Distribution")
        review_dist = filtered["review_score"].value_counts().sort_index().reset_index()
        review_dist.columns = ["Score", "Count"]
        fig = px.bar(
            review_dist, x="Score", y="Count",
            color_discrete_sequence=[COLORS["primary"]],
            labels={"Score": "Review Score", "Count": "Number of Reviews"},
        )
        st.plotly_chart(clean_layout(fig, 370), use_container_width=True)

    # Delivery by state
    st.subheader("Avg Delivery Time by State (Top 10)")
    state_delivery = (
        valid_delivery.groupby("customer_state")
        .agg(avg_delivery=("delivery_days", "mean"), orders=("order_id", "nunique"))
        .query("orders >= 50")
        .sort_values("avg_delivery", ascending=False)
        .head(10)
        .reset_index()
    )
    fig = px.bar(
        state_delivery, x="customer_state", y="avg_delivery",
        color_discrete_sequence=[COLORS["secondary"]],
        text="avg_delivery",
        labels={"customer_state": "State", "avg_delivery": "Avg Days"},
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    st.plotly_chart(clean_layout(fig, 370), use_container_width=True)

    # Early vs Late
    st.subheader("Impact of Delivery Timing on Reviews")
    early_late = pd.DataFrame({
        "Delivery": ["On-Time / Early", "Late"],
        "Avg Review": [
            valid_delivery[valid_delivery["delivery_vs_estimate"] >= 0]["review_score"].mean(),
            valid_delivery[valid_delivery["delivery_vs_estimate"] < 0]["review_score"].mean(),
        ],
        "Count": [
            (valid_delivery["delivery_vs_estimate"] >= 0).sum(),
            (valid_delivery["delivery_vs_estimate"] < 0).sum(),
        ],
    })
    fig = px.bar(
        early_late, x="Delivery", y="Avg Review",
        color="Delivery", color_discrete_sequence=[COLORS["green"], COLORS["secondary"]],
        text="Avg Review",
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig.update_layout(showlegend=False, yaxis_range=[1, 5.2])
    st.plotly_chart(clean_layout(fig, 340), use_container_width=True)
