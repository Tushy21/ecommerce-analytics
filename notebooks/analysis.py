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