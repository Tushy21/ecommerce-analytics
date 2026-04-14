# %% [markdown]
# # 🛒 E-Commerce Sales & Customer Behavior Analysis
# ### Dataset: Brazilian E-Commerce Public Dataset by Olist
# ### Targeting: Myntra Data Analytics Intern Role
# ---
# **Author:** Tushar Chauhan
# **Date:** April 2026
# **Dataset:** 100K+ orders | Sep 2016 – Oct 2018
#
# ## Analyses Covered
# 1. Category Revenue Analysis — which categories drive growth
# 2. Customer Behavior — AOV, repeat rate, segmentation
# 3. Pricing Analysis — price buckets, satisfaction correlation
# 4. Demand & Time Patterns — peak hours, best days for promotions
# 5. Regional Performance — state-level revenue and logistics
# 6. Delivery & Satisfaction — how speed impacts customer experience
# ---

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid", palette="viridis")
plt.rcParams.update({
    "figure.figsize": (12, 6),
    "font.size": 12,
    "axes.titlesize": 14,
    "axes.labelsize": 12,
})

df = pd.read_parquet("data/olist_cleaned.parquet")
print(f"Dataset: {len(df):,} rows × {df.shape[1]} columns")
print(f"Date range: {df['order_purchase_timestamp'].min().date()} to {df['order_purchase_timestamp'].max().date()}")
print(f"Total revenue: R${df['revenue'].sum():,.2f}")
print(f"Unique customers: {df['customer_unique_id'].nunique():,}")
print(f"Unique categories: {df['category'].nunique()}")

# %% [markdown]
# ---
# ## 1️⃣ Category Revenue Analysis
# **Business Question:** Which product categories drive the most revenue,
# and how concentrated is revenue across categories?
#
# **Why it matters:** Category managers at Myntra use exactly this analysis
# to decide where to invest promotional spend and which brands to prioritise.

# %%
cat_revenue = (
    df.groupby("category")
    .agg(
        total_revenue=("revenue", "sum"),
        total_orders=("order_id", "nunique"),
        avg_price=("price", "mean"),
        avg_review=("review_score", "mean"),
    )
    .sort_values("total_revenue", ascending=False)
    .reset_index()
)

top10 = cat_revenue.head(10)

fig, ax = plt.subplots(figsize=(14, 7))
bars = ax.barh(
    top10["category"][::-1],
    top10["total_revenue"][::-1],
    color=sns.color_palette("viridis", 10),
    edgecolor="white",
    linewidth=0.5,
)
ax.set_xlabel("Total Revenue (R$)")
ax.set_title("Top 10 Categories by Revenue", fontweight="bold", fontsize=16)
for i, (rev, orders) in enumerate(zip(top10["total_revenue"][::-1], top10["total_orders"][::-1])):
    ax.text(rev + 1000, i, f"R${rev:,.0f} ({orders:,} orders)", va="center", fontsize=10)
plt.tight_layout()
plt.savefig("reports/01_top_categories_revenue.png", dpi=150, bbox_inches="tight")
plt.show()

print(f"\n📊 BUSINESS INSIGHT:")
print(f"   Top category '{top10.iloc[0]['category']}' generated R${top10.iloc[0]['total_revenue']:,.0f}")
print(f"   Top 10 categories account for {top10['total_revenue'].sum() / cat_revenue['total_revenue'].sum() * 100:.1f}% of total revenue")

# %%
cat_revenue_sorted = cat_revenue.sort_values("total_revenue", ascending=False)
cat_revenue_sorted["cumulative_pct"] = (
    cat_revenue_sorted["total_revenue"].cumsum() / cat_revenue_sorted["total_revenue"].sum() * 100
)
cats_for_80 = (cat_revenue_sorted["cumulative_pct"] <= 80).sum() + 1
total_cats = len(cat_revenue_sorted)

fig, ax1 = plt.subplots(figsize=(14, 6))
ax1.bar(range(len(cat_revenue_sorted)), cat_revenue_sorted["total_revenue"], color="#2196F3", alpha=0.7)
ax2 = ax1.twinx()
ax2.plot(range(len(cat_revenue_sorted)), cat_revenue_sorted["cumulative_pct"], color="#FF5722", linewidth=2, marker="o", markersize=3)
ax2.axhline(y=80, color="red", linestyle="--", alpha=0.5, label="80% threshold")
ax2.set_ylabel("Cumulative Revenue %")
ax1.set_xlabel("Categories (ranked by revenue)")
ax1.set_ylabel("Revenue (R$)")
ax1.set_title("Revenue Concentration — Pareto Analysis", fontweight="bold", fontsize=16)
ax2.legend()
plt.tight_layout()
plt.savefig("reports/02_revenue_concentration.png", dpi=150, bbox_inches="tight")
plt.show()

print(f"\n📊 BUSINESS INSIGHT:")
print(f"   {cats_for_80} out of {total_cats} categories ({cats_for_80/total_cats*100:.0f}%) drive 80% of revenue")
print(f"   → Focus promotions on these {cats_for_80} categories for maximum ROI.")

# %%
monthly = (
    df.groupby("order_month")
    .agg(
        revenue=("revenue", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_unique_id", "nunique"),
        avg_price=("price", "mean"),
    )
    .reset_index()
)

fig, ax1 = plt.subplots(figsize=(14, 6))
ax1.fill_between(range(len(monthly)), monthly["revenue"], alpha=0.3, color="#2196F3")
ax1.plot(range(len(monthly)), monthly["revenue"], color="#2196F3", linewidth=2, marker="o", label="Revenue")
ax1.set_xticks(range(len(monthly)))
ax1.set_xticklabels(monthly["order_month"], rotation=45, ha="right")
ax1.set_ylabel("Revenue (R$)")
ax1.set_title("Monthly Revenue Trend", fontweight="bold", fontsize=16)

ax2 = ax1.twinx()
ax2.plot(range(len(monthly)), monthly["orders"], color="#FF9800", linewidth=2, marker="s", label="Orders")
ax2.set_ylabel("Number of Orders")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
plt.tight_layout()
plt.savefig("reports/03_monthly_revenue_trend.png", dpi=150, bbox_inches="tight")
plt.show()

monthly["mom_growth"] = monthly["revenue"].pct_change() * 100
peak_month = monthly.loc[monthly["revenue"].idxmax()]
print(f"\n📊 BUSINESS INSIGHT:")
print(f"   Peak month: {peak_month['order_month']} with R${peak_month['revenue']:,.0f} revenue")
print(f"   Average MoM growth: {monthly['mom_growth'].mean():.1f}%")

# %% [markdown]
# ---
# ## 2️⃣ Customer Behavior Analysis
# **Business Question:** What is the AOV trend, and what percentage
# of customers are repeat buyers?
#
# **Why it matters:** Myntra's Demand Management team tracks AOV and repeat
# rate as core KPIs for measuring platform health and retention effectiveness.

# %%
aov_cat = (
    df.groupby("category")
    .agg(
        aov=("price", "mean"),
        total_orders=("order_id", "nunique"),
    )
    .query("total_orders >= 50")
    .sort_values("aov", ascending=False)
    .head(15)
    .reset_index()
)

fig, ax = plt.subplots(figsize=(14, 7))
colors = sns.color_palette("magma", 15)
ax.barh(aov_cat["category"][::-1], aov_cat["aov"][::-1], color=colors, edgecolor="white")
ax.set_xlabel("Average Order Value (R$)")
ax.set_title("AOV by Top Categories (min 50 orders)", fontweight="bold", fontsize=16)
for i, (aov, orders) in enumerate(zip(aov_cat["aov"][::-1], aov_cat["total_orders"][::-1])):
    ax.text(aov + 2, i, f"R${aov:.0f} ({orders:,} orders)", va="center", fontsize=10)
plt.tight_layout()
plt.savefig("reports/04_aov_by_category.png", dpi=150, bbox_inches="tight")
plt.show()

overall_aov = df["price"].mean()
print(f"\n📊 BUSINESS INSIGHT:")
print(f"   Overall AOV: R${overall_aov:.2f}")
print(f"   Highest AOV: {aov_cat.iloc[0]['category']} at R${aov_cat.iloc[0]['aov']:.0f}")
print(f"   Lowest AOV (top 15): {aov_cat.iloc[-1]['category']} at R${aov_cat.iloc[-1]['aov']:.0f}")

# %%
aov_monthly = (
    df.groupby("order_month")
    .agg(aov=("price", "mean"), median_price=("price", "median"))
    .reset_index()
)

fig, ax = plt.subplots(figsize=(14, 5))
ax.plot(range(len(aov_monthly)), aov_monthly["aov"], marker="o", linewidth=2, color="#E91E63", label="Mean AOV")
ax.plot(range(len(aov_monthly)), aov_monthly["median_price"], marker="s", linewidth=2, color="#9C27B0", label="Median Price")
ax.set_xticks(range(len(aov_monthly)))
ax.set_xticklabels(aov_monthly["order_month"], rotation=45, ha="right")
ax.set_ylabel("Price (R$)")
ax.set_title("AOV Trend Over Time", fontweight="bold", fontsize=16)
ax.legend()
plt.tight_layout()
plt.savefig("reports/05_aov_trend.png", dpi=150, bbox_inches="tight")
plt.show()

# %%
customer_orders = (
    df.groupby("customer_unique_id")
    .agg(
        order_count=("order_id", "nunique"),
        total_spend=("revenue", "sum"),
        avg_review=("review_score", "mean"),
    )
    .reset_index()
)

total_customers = len(customer_orders)
one_time = (customer_orders["order_count"] == 1).sum()
repeat = (customer_orders["order_count"] >= 2).sum()
loyal = (customer_orders["order_count"] >= 3).sum()
repeat_rate = repeat / total_customers * 100

segments = pd.DataFrame({
    "Segment": ["One-time Buyers", "Repeat Buyers (2x)", "Loyal Buyers (3x+)"],
    "Count": [
        one_time,
        (customer_orders["order_count"] == 2).sum(),
        loyal,
    ],
})
segments["Percentage"] = segments["Count"] / total_customers * 100

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
colors_pie = ["#FF6B6B", "#4ECDC4", "#45B7D1"]
axes[0].pie(
    segments["Count"], labels=segments["Segment"],
    autopct="%1.1f%%", colors=colors_pie,
    startangle=90, textprops={"fontsize": 11},
)
axes[0].set_title("Customer Segmentation", fontweight="bold", fontsize=14)

seg_spend = customer_orders.copy()
seg_spend["segment"] = pd.cut(
    seg_spend["order_count"],
    bins=[0, 1, 2, 100],
    labels=["One-time", "Repeat (2x)", "Loyal (3x+)"],
)
spend_by_seg = seg_spend.groupby("segment")["total_spend"].mean()
axes[1].bar(spend_by_seg.index, spend_by_seg.values, color=colors_pie, edgecolor="white")
axes[1].set_ylabel("Avg Total Spend (R$)")
axes[1].set_title("Avg Spend by Customer Segment", fontweight="bold", fontsize=14)
for i, v in enumerate(spend_by_seg.values):
    axes[1].text(i, v + 5, f"R${v:.0f}", ha="center", fontweight="bold")

plt.tight_layout()
plt.savefig("reports/06_customer_segmentation.png", dpi=150, bbox_inches="tight")
plt.show()

print(f"\n📊 BUSINESS INSIGHT:")
print(f"   Total unique customers: {total_customers:,}")
print(f"   Repeat purchase rate: {repeat_rate:.1f}%")
print(f"   One-time buyers: {one_time:,} ({one_time/total_customers*100:.1f}%)")
print(f"   → Low repeat rate suggests opportunity for retention campaigns and loyalty programs.")

# %% [markdown]
# ---
# ## 3️⃣ Pricing & Price Bucket Analysis
# **Business Question:** Which price ranges perform best?
# What is the relationship between price and customer satisfaction?
#
# **Why it matters:** Pricing strategy is a core lever for Myntra's Demand
# Management team — knowing which price buckets convert best directly
# informs promotional and markdown decisions.

# %%
bucket_perf = (
    df.groupby("price_bucket")
    .agg(
        order_count=("order_id", "nunique"),
        total_revenue=("revenue", "sum"),
        avg_review=("review_score", "mean"),
        avg_delivery=("delivery_days", "mean"),
    )
    .reset_index()
)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
colors_bucket = ["#26C6DA", "#42A5F5", "#7E57C2", "#EC407A", "#FF7043", "#8D6E63"]

axes[0].bar(
    bucket_perf["price_bucket"].astype(str),
    bucket_perf["order_count"],
    color=colors_bucket, edgecolor="white",
)
axes[0].set_title("Orders by Price Bucket", fontweight="bold", fontsize=14)
axes[0].set_ylabel("Number of Orders")
axes[0].set_xlabel("Price Range (R$)")
axes[0].tick_params(axis="x", rotation=30)

axes[1].bar(
    bucket_perf["price_bucket"].astype(str),
    bucket_perf["total_revenue"],
    color=colors_bucket, edgecolor="white",
)
axes[1].set_title("Revenue by Price Bucket", fontweight="bold", fontsize=14)
axes[1].set_ylabel("Revenue (R$)")
axes[1].set_xlabel("Price Range (R$)")
axes[1].tick_params(axis="x", rotation=30)

plt.tight_layout()
plt.savefig("reports/07_price_bucket_performance.png", dpi=150, bbox_inches="tight")
plt.show()

# %%
fig, ax = plt.subplots(figsize=(12, 6))
price_review = df.groupby("price_bucket").agg(
    avg_price=("price", "mean"),
    avg_review=("review_score", "mean"),
    count=("order_id", "count"),
).reset_index()

ax.bar(
    price_review["price_bucket"].astype(str),
    price_review["avg_review"],
    color=colors_bucket, edgecolor="white", linewidth=0.5,
)
ax.set_ylim(3, 5)
ax.set_ylabel("Avg Review Score (1-5)")
ax.set_xlabel("Price Range (R$)")
ax.set_title("Customer Satisfaction by Price Range", fontweight="bold", fontsize=16)
ax.tick_params(axis="x", rotation=30)
for i, (score, count) in enumerate(zip(price_review["avg_review"], price_review["count"])):
    ax.text(i, score + 0.03, f"{score:.2f}\n({count:,})", ha="center", fontsize=10)
plt.tight_layout()
plt.savefig("reports/08_price_vs_satisfaction.png", dpi=150, bbox_inches="tight")
plt.show()

print(f"\n📊 BUSINESS INSIGHT:")
best_bucket = bucket_perf.loc[bucket_perf["order_count"].idxmax()]
print(f"   Most popular price range: {best_bucket['price_bucket']} ({best_bucket['order_count']:,} orders)")
print(f"   Higher-priced items do not necessarily receive better reviews")

# %% [markdown]
# ---
# ## 4️⃣ Demand & Time Patterns
# **Business Question:** When do customers shop the most?
# What are peak hours and best days for promotions?
#
# **Why it matters:** Myntra's campaign and promotions teams schedule
# flash sales, push notifications, and banner placements based on
# exactly this kind of demand timing data.

# %%
hourly = (
    df.groupby("order_hour")
    .agg(orders=("order_id", "nunique"), revenue=("revenue", "sum"))
    .reset_index()
)

fig, ax = plt.subplots(figsize=(14, 6))
colors_hour = ["#FF5722" if h in hourly.nlargest(3, "orders")["order_hour"].values else "#42A5F5"
               for h in hourly["order_hour"]]
ax.bar(hourly["order_hour"], hourly["orders"], color=colors_hour, edgecolor="white")
ax.set_xlabel("Hour of Day")
ax.set_ylabel("Number of Orders")
ax.set_title("Hourly Purchase Pattern — Peak Shopping Hours (Orange = Top 3)", fontweight="bold", fontsize=16)
ax.set_xticks(range(24))
ax.set_xticklabels([f"{h:02d}:00" for h in range(24)], rotation=45, ha="right")
plt.tight_layout()
plt.savefig("reports/09_hourly_demand.png", dpi=150, bbox_inches="tight")
plt.show()

peak_hours = hourly.nlargest(3, "orders")
print(f"\n📊 BUSINESS INSIGHT:")
print(f"   Peak shopping hours: {', '.join([f'{h}:00' for h in peak_hours['order_hour']])}")
print(f"   → Schedule flash sales and push notifications during these windows.")

# %%
daily = (
    df.groupby(["order_day_of_week", "order_day_name"])
    .agg(orders=("order_id", "nunique"), revenue=("revenue", "sum"))
    .reset_index()
    .sort_values("order_day_of_week")
)

fig, ax = plt.subplots(figsize=(12, 6))
colors_day = ["#FF9800" if d in [5, 6] else "#2196F3" for d in daily["order_day_of_week"]]
ax.bar(daily["order_day_name"], daily["orders"], color=colors_day, edgecolor="white")
ax.set_xlabel("Day of Week")
ax.set_ylabel("Number of Orders")
ax.set_title("Day-of-Week Purchase Pattern (Orange = Weekend)", fontweight="bold", fontsize=16)
plt.tight_layout()
plt.savefig("reports/10_day_of_week_demand.png", dpi=150, bbox_inches="tight")
plt.show()

# %%
pivot = df.pivot_table(
    values="order_id", index="order_day_name", columns="order_hour",
    aggfunc="nunique",
)
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
pivot = pivot.reindex(day_order)

fig, ax = plt.subplots(figsize=(16, 6))
sns.heatmap(pivot, cmap="YlOrRd", annot=False, fmt=".0f", linewidths=0.5, ax=ax)
ax.set_title("Orders Heatmap — Day × Hour", fontweight="bold", fontsize=16)
ax.set_xlabel("Hour of Day")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig("reports/11_demand_heatmap.png", dpi=150, bbox_inches="tight")
plt.show()

busiest_day = daily.loc[daily["orders"].idxmax()]
print(f"\n📊 BUSINESS INSIGHT:")
print(f"   Busiest day: {busiest_day['order_day_name']} ({busiest_day['orders']:,} orders)")
print(f"   → Weekday shopping dominates — optimize logistics for weekday dispatch.")

# %% [markdown]
# ---
# ## 5️⃣ Regional Performance Analysis
# **Business Question:** Which states and regions have the highest demand?
# Where should logistics be optimised?
#
# **Why it matters:** Understanding geographic concentration helps
# prioritise warehouse positioning, delivery SLAs, and regional
# marketing campaigns.

# %%
state_perf = (
    df.groupby(["customer_state", "customer_region"])
    .agg(
        revenue=("revenue", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_unique_id", "nunique"),
        avg_review=("review_score", "mean"),
        avg_delivery=("delivery_days", "mean"),
    )
    .sort_values("revenue", ascending=False)
    .reset_index()
)

fig, ax = plt.subplots(figsize=(14, 7))
top_states = state_perf.head(10)
region_colors = {
    "Southeast": "#2196F3", "South": "#4CAF50", "Northeast": "#FF9800",
    "Central-West": "#9C27B0", "North": "#F44336",
}
bar_colors = [region_colors.get(r, "#999") for r in top_states["customer_region"]]
ax.barh(top_states["customer_state"][::-1], top_states["revenue"][::-1], color=bar_colors[::-1], edgecolor="white")
ax.set_xlabel("Total Revenue (R$)")
ax.set_title("Top 10 States by Revenue (coloured by region)", fontweight="bold", fontsize=16)
for i, (rev, cust) in enumerate(zip(top_states["revenue"][::-1], top_states["customers"][::-1])):
    ax.text(rev + 5000, i, f"R${rev:,.0f} ({cust:,} customers)", va="center", fontsize=10)
plt.tight_layout()
plt.savefig("reports/12_regional_performance.png", dpi=150, bbox_inches="tight")
plt.show()

sp_share = state_perf[state_perf["customer_state"] == "SP"]["revenue"].sum() / state_perf["revenue"].sum() * 100
print(f"\n📊 BUSINESS INSIGHT:")
print(f"   São Paulo (SP) accounts for {sp_share:.1f}% of total revenue")
print(f"   Southeast region dominates — major market concentration")

# %% [markdown]
# ---
# ## 6️⃣ Delivery & Satisfaction Analysis
# **Business Question:** How does delivery speed impact review scores?
# Where are the biggest logistics bottlenecks?
#
# **Why it matters:** Customer satisfaction directly impacts repeat purchase
# rate. Identifying delivery bottlenecks is a key input for supply chain
# and category teams at any e-commerce platform.

# %%
delivery_review = df.dropna(subset=["delivery_days"]).copy()
delivery_review["delivery_bucket"] = pd.cut(
    delivery_review["delivery_days"],
    bins=[0, 7, 14, 21, 30, 100],
    labels=["1-7 days", "8-14 days", "15-21 days", "22-30 days", "30+ days"],
)

bucket_stats = (
    delivery_review.groupby("delivery_bucket")
    .agg(
        avg_review=("review_score", "mean"),
        order_count=("order_id", "nunique"),
    )
    .reset_index()
)

fig, ax1 = plt.subplots(figsize=(12, 6))
colors_delivery = ["#4CAF50", "#8BC34A", "#FFC107", "#FF9800", "#F44336"]
bars = ax1.bar(
    bucket_stats["delivery_bucket"].astype(str),
    bucket_stats["avg_review"],
    color=colors_delivery, edgecolor="white",
)
ax1.set_ylim(1, 5)
ax1.set_ylabel("Avg Review Score")
ax1.set_xlabel("Delivery Time Window")
ax1.set_title("Delivery Speed vs Customer Satisfaction", fontweight="bold", fontsize=16)

ax2 = ax1.twinx()
ax2.plot(
    bucket_stats["delivery_bucket"].astype(str),
    bucket_stats["order_count"],
    color="#333", linewidth=2, marker="o", label="Order Count",
)
ax2.set_ylabel("Number of Orders")
ax2.legend(loc="upper right")

for i, (score, count) in enumerate(zip(bucket_stats["avg_review"], bucket_stats["order_count"])):
    ax1.text(i, score + 0.05, f"⭐ {score:.2f}", ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig("reports/13_delivery_vs_satisfaction.png", dpi=150, bbox_inches="tight")
plt.show()

# %%
delivery_review["delivered_early"] = delivery_review["delivery_vs_estimate"] > 0
early_review = delivery_review[delivery_review["delivered_early"]]["review_score"].mean()
late_review = delivery_review[~delivery_review["delivered_early"]]["review_score"].mean()
on_time_pct = delivery_review["delivered_early"].mean() * 100
avg_delivery = df["delivery_days"].mean()
median_delivery = df["delivery_days"].median()

print(f"\n📊 BUSINESS INSIGHT:")
print(f"   On-time/early delivery rate: {on_time_pct:.1f}%")
print(f"   Avg review (delivered early): ⭐ {early_review:.2f}")
print(f"   Avg review (delivered late):  ⭐ {late_review:.2f}")
print(f"   → Delivery delay drops satisfaction by {early_review - late_review:.2f} stars on average")
print(f"   → This is the single biggest lever for improving customer experience")
print(f"\n   Average delivery time: {avg_delivery:.1f} days")
print(f"   Median delivery time:  {median_delivery:.1f} days")

# %% [markdown]
# ---
# ## 📋 Summary of Key Findings
#
# | Metric | Value |
# |--------|-------|
# | Total Revenue | R$ 15,419,773.75 |
# | Unique Customers | 93,358 |
# | Overall AOV | R$ 119.98 |
# | Repeat Purchase Rate | 3.0% |
# | Peak Shopping Hour | 16:00 |
# | Top Revenue Category | Health & Beauty |
# | Categories driving 80% revenue | 18 / 72 |
# | On-time Delivery Rate | 90.6% |
# | Satisfaction drop from late delivery | 1.38 stars |

# %%
summary = {
    "total_revenue": df["revenue"].sum(),
    "total_orders": df["order_id"].nunique(),
    "unique_customers": df["customer_unique_id"].nunique(),
    "overall_aov": df["price"].mean(),
    "repeat_rate": repeat_rate,
    "avg_delivery_days": avg_delivery,
    "on_time_pct": on_time_pct,
    "top_category": cat_revenue.iloc[0]["category"],
    "categories_for_80pct": cats_for_80,
    "total_categories": total_cats,
}

print("\n" + "="*50)
print("✅ ANALYSIS COMPLETE — KEY METRICS SUMMARY")
print("="*50)
print(f"  Total Revenue:         R${summary['total_revenue']:>12,.2f}")
print(f"  Total Orders:          {summary['total_orders']:>12,}")
print(f"  Unique Customers:      {summary['unique_customers']:>12,}")
print(f"  Overall AOV:           R${summary['overall_aov']:>12,.2f}")
print(f"  Repeat Purchase Rate:  {summary['repeat_rate']:>11.1f}%")
print(f"  Avg Delivery Days:     {summary['avg_delivery_days']:>12.1f}")
print(f"  On-time Delivery:      {summary['on_time_pct']:>11.1f}%")
print(f"  Top Category:          {summary['top_category']}")
print(f"  Categories → 80% Rev:  {summary['categories_for_80pct']:>5} of {summary['total_categories']}")
print("="*50)
print("\n→ Run dashboard: streamlit run dashboard/app.py")

