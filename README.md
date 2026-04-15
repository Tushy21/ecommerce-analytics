# 🛒 E-Commerce Analytics: Revenue, Retention & Delivery Insights

> **Uncovering actionable business insights from 110K+ e-commerce orders (Sep 2016 – Aug 2018) to drive category growth, improve customer retention, and optimize delivery performance.**

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-green?logo=pandas)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit)
![SQL](https://img.shields.io/badge/SQL-SQLite-orange?logo=sqlite)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## 📌 Problem Statement

E-commerce platforms generate massive volumes of transactional data — but raw data alone doesn't drive decisions. This project analyzes **110,197 real orders** from a multi-category marketplace (72 categories, 93,358 unique customers, R$15.4M total revenue) to answer the questions every category manager, pricing analyst, and growth team needs answered:

- **Which categories drive revenue?** And how concentrated is that revenue?
- **Why don't customers come back?** What does the repeat purchase funnel look like?
- **Does delivery speed actually affect satisfaction?** By how much?
- **When should we run promotions?** What price ranges convert best?

---

## 🔑 Key Business Insights

| # | Insight | Impact |
|---|---------|--------|
| 1 | **18 of 72 categories drive 80% of revenue** — classic Pareto effect | Focus promotion budgets on these 18 high-impact categories |
| 2 | **Only 3.0% repeat purchase rate** — 97% are one-time buyers | Massive opportunity for retention campaigns & loyalty programs |
| 3 | **Late deliveries drop satisfaction by 1.38 stars** (4.22★ → 2.84★) | Delivery speed is the #1 lever for NPS improvement |
| 4 | **Peak orders at 16:00** — weekday (Monday) shopping dominates | Time flash sales and push notifications to peak windows |
| 5 | **Health & Beauty is the #1 revenue category** — top 10 = 62.4% of revenue | Prioritize assortment depth in top revenue categories |
| 6 | **São Paulo (SP) accounts for 37.4% of total revenue** | Concentrate logistics and marketing in Southeast region |
| 7 | **90.6% on-time delivery rate** — avg delivery takes 12.0 days | Reduce delivery time to further boost satisfaction |

---

## 💼 Business Recommendations

1. **Launch Retention Campaigns:** With only 3.0% repeat buyers (97% one-time), implement personalized re-engagement emails, loyalty points, and category-specific recommendations — especially in Health & Beauty and top revenue categories.

2. **Optimize Delivery SLAs:** Late deliveries cause a **1.38-star satisfaction drop** (4.22★ → 2.84★). With avg delivery at 12 days and 90.6% on-time rate, even small logistics improvements will significantly boost NPS.

3. **Strategic Promotion Timing:** Schedule flash sales at **16:00, 11:00, and 14:00** (peak hours) on **Mondays** (busiest day). Focus discounts on the **R$50–100 price range** (28,703 orders — highest volume). Overall AOV is R$119.98 — use bundling to push it higher.

---

## 📊 Dashboard Preview

The interactive Streamlit dashboard provides 4 analytical views:

### 📈 Category Revenue Overview
![Category Revenue Dashboard](reports/dashboard_category_revenue.png)

### 👥 Customer Insights
![Customer Insights Dashboard](reports/dashboard_customer_insights.png)

### 💰 Pricing & Demand Analysis
![Pricing & Demand Dashboard](reports/dashboard_pricing_demand.png)

### 🚚 Delivery & Satisfaction Analysis
![Delivery & Satisfaction Dashboard](reports/dashboard_delivery_satisfaction.png)

> 🚀 Launch it yourself: `streamlit run dashboard/app.py`

---

## 🏗️ Project Structure

```yaml
ecommerce-analytics/
├── data/                          # Directory for datasets (like olist_cleaned.parquet, CSVs)
├── notebooks/
│   └── analysis.py                # Python script for full execution of 6 analytical modules
├── dashboard/
│   └── app.py                     # Streamlit application containing the 4-page BI dashboard
├── sql/
│   ├── queries.sql                # 8 business logic SQL queries
│   └── run_queries.py             # Python script that builds SQLite DB and runs the queries
├── reports/
│   ├── generate_report.py         # Python script to autogenerate the final business PDF
│   └── (17 .png files)            # Stored charts and Streamlit dashboard screenshots
├── data_cleaning.py               # Main ETL pipeline to merge, filter, and clean data
├── run_git_commits.py             # Script to automate/simulate git history
├── requirements.txt               # Dependencies required to run the project
├── README.md                      # Detailed project documentation with embedded data/images
├── insights_report.pdf            # The final generated business insights PDF
└── insights_report_preview.png    # Preview image of the generated PDF report
```

---

## 🔧 Tech Stack

| Tool | Purpose |
|------|---------|
| **Python 3.9+** | Core language |
| **Pandas / NumPy** | Data processing & analysis |
| **Matplotlib / Seaborn / Plotly** | Static & interactive visualizations |
| **Streamlit** | Interactive BI dashboard |
| **SQLite + SQL** | Business queries without external DB setup |
| **fpdf2** | Auto-generated PDF business report |
| **Parquet** | Compressed columnar storage (10x faster than CSV) |

---

## 🚀 How to Run

### 1. Clone & Setup
```bash
git clone https://github.com/Tushy21/ecommerce-analytics.git
cd ecommerce-analytics
pip install -r requirements.txt
```

### 2. Download Dataset
Download the [Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle.
Unzip and place **all CSV files** in the `data/` folder.

### 3. Run the Pipeline
```bash
# Step 1: Clean & merge data
python data_cleaning.py

# Step 2: Run analysis (generates charts in reports/)
python notebooks/analysis.py

# Step 3: Run SQL queries
python sql/run_queries.py

# Step 4: Generate PDF report
python reports/generate_report.py

# Step 5: Launch dashboard
streamlit run dashboard/app.py
```

---

## 📈 Analyses Performed

1. **Category Revenue Analysis** — Top categories, MoM trends, Pareto (80/20) concentration
2. **Customer Behavior** — AOV by category, AOV trends, repeat purchase rate, buyer segmentation
3. **Pricing Analysis** — Price bucket performance, price-satisfaction correlation
4. **Demand Patterns** — Hourly peaks, day-of-week trends, day×hour heatmap
5. **Regional Performance** — State-wise revenue, customer distribution
6. **Delivery & Satisfaction** — Delivery speed vs reviews, late delivery impact, state delivery times

---

## 📋 SQL Queries Included

8 production-style business queries covering:
- Top revenue categories with market share
- Monthly revenue trends with customer counts
- AOV by category with min/max range
- Repeat purchase rate with customer segmentation
- Hourly demand patterns
- Price bucket performance with satisfaction scores
- Regional revenue with delivery metrics
- Delivery speed vs customer satisfaction correlation

---

## 👤 Author

**Tushar** — B.Tech Computer Science (Machine Learning)

Other projects:
- [Credit Risk Prediction](https://github.com/Tushy21/credit-risk-prediction) — XGBoost, SHAP explainability, FastAPI deployment

---

## 📄 License

This project uses the [Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (CC BY-NC-SA 4.0).
