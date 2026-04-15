"""
reports/generate_report.py — Auto-generate Business Insights PDF
================================================================
Reads cleaned data, computes all key metrics, and produces a
clean 1-page PDF insights report. No design tools needed.

Run: python reports/generate_report.py
Output: reports/business_insights_report.pdf
"""

import os
import sys
import pandas as pd
import numpy as np
from fpdf import FPDF

# ──────────────────────────────────────────────
# Data Loading
# ──────────────────────────────────────────────
DATA_PATH = os.path.join("data", "olist_cleaned.parquet")
OUTPUT_PATH = os.path.join("reports", "business_insights_report.pdf")


def load_and_compute_metrics():
    """Load data and compute all business metrics."""
    if not os.path.exists(DATA_PATH):
        print(f"❌ File not found: {DATA_PATH}")
        print("Run 'python data_cleaning.py' first.")
        sys.exit(1)

    df = pd.read_parquet(DATA_PATH)

    # Core metrics
    total_revenue = df["revenue"].sum()
    total_orders = df["order_id"].nunique()
    unique_customers = df["customer_unique_id"].nunique()
    overall_aov = df["price"].mean()
    avg_review = df["review_score"].mean()

    # Category analysis
    cat_rev = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    top_category = cat_rev.index[0]
    top_cat_revenue = cat_rev.iloc[0]
    top_cat_share = top_cat_revenue / total_revenue * 100

    # Revenue concentration
    cat_cumsum = cat_rev.cumsum() / cat_rev.sum() * 100
    cats_for_80 = (cat_cumsum <= 80).sum() + 1
    total_cats = len(cat_rev)

    # Customer retention
    cust_orders = df.groupby("customer_unique_id")["order_id"].nunique()
    repeat_rate = (cust_orders >= 2).mean() * 100
    one_time_pct = (cust_orders == 1).mean() * 100

    # Delivery
    valid_del = df[df["delivery_days"].notna()]
    avg_delivery = valid_del["delivery_days"].mean()
    on_time_rate = (valid_del["delivery_vs_estimate"] >= 0).mean() * 100
    early_review = valid_del[valid_del["delivery_vs_estimate"] >= 0]["review_score"].mean()
    late_review = valid_del[valid_del["delivery_vs_estimate"] < 0]["review_score"].mean()

    # Peak hours
    peak_hour = df.groupby("order_hour")["order_id"].nunique().idxmax()

    # Best bucket
    best_bucket = df.groupby("price_bucket")["order_id"].nunique().idxmax()

    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "unique_customers": unique_customers,
        "overall_aov": overall_aov,
        "avg_review": avg_review,
        "top_category": top_category,
        "top_cat_revenue": top_cat_revenue,
        "top_cat_share": top_cat_share,
        "cats_for_80": cats_for_80,
        "total_cats": total_cats,
        "repeat_rate": repeat_rate,
        "one_time_pct": one_time_pct,
        "avg_delivery": avg_delivery,
        "on_time_rate": on_time_rate,
        "early_review": early_review,
        "late_review": late_review,
        "review_delta": early_review - late_review,
        "peak_hour": peak_hour,
        "best_bucket": str(best_bucket),
    }


# ──────────────────────────────────────────────
# PDF Generation
# ──────────────────────────────────────────────
class InsightsReport(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 22)
        self.set_text_color(44, 62, 80)
        self.cell(0, 15, "E-Commerce Business Insights Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(127, 140, 141)
        self.cell(0, 6, "Brazilian E-Commerce (Olist) | Data Analytics Portfolio Project", align="C", new_x="LMARGIN", new_y="NEXT")
        self.line(15, 32, 195, 32)
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(180, 180, 180)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def section_title(self, title):
        self.ln(3)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(52, 73, 94)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(108, 99, 255)
        self.set_line_width(0.5)
        self.line(self.get_x(), self.get_y(), self.get_x() + 50, self.get_y())
        self.ln(3)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(44, 62, 80)
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(44, 62, 80)
        x = self.get_x()
        self.cell(6, 5.5, "-")
        self.multi_cell(0, 5.5, text)
        self.ln(0.5)

    def kpi_row(self, items):
        """Render a row of KPI boxes."""
        box_w = (190 - 10 * (len(items) - 1)) / len(items)
        y_start = self.get_y()
        for i, (label, value) in enumerate(items):
            x = 10 + i * (box_w + 10)
            self.set_fill_color(240, 243, 247)
            self.rect(x, y_start, box_w, 18, "F")
            self.set_xy(x, y_start + 2)
            self.set_font("Helvetica", "", 7)
            self.set_text_color(127, 140, 141)
            self.cell(box_w, 4, label, align="C")
            self.set_xy(x, y_start + 7)
            self.set_font("Helvetica", "B", 12)
            self.set_text_color(108, 99, 255)
            self.cell(box_w, 8, value, align="C")
        self.set_y(y_start + 22)


def generate_pdf(metrics):
    """Generate the insights PDF."""
    pdf = InsightsReport()
    pdf.add_page()

    # ── Executive Summary ──
    pdf.section_title("Executive Summary")
    pdf.body_text(
        f"Analysis of {metrics['total_orders']:,} delivered orders from {metrics['unique_customers']:,} "
        f"unique customers across the Olist Brazilian e-commerce platform reveals R$ {metrics['total_revenue']:,.0f} "
        f"in total revenue. Key findings indicate high revenue concentration "
        f"({metrics['cats_for_80']} of {metrics['total_cats']} categories drive 80% of revenue), "
        f"a low repeat purchase rate of {metrics['repeat_rate']:.1f}%, and a strong correlation "
        f"between delivery speed and customer satisfaction."
    )

    # ── KPI Dashboard ──
    pdf.kpi_row([
        ("TOTAL REVENUE", f"R$ {metrics['total_revenue']:,.0f}"),
        ("TOTAL ORDERS", f"{metrics['total_orders']:,}"),
        ("UNIQUE CUSTOMERS", f"{metrics['unique_customers']:,}"),
        ("AVG ORDER VALUE", f"R$ {metrics['overall_aov']:,.0f}"),
    ])

    # ── Key Findings ──
    pdf.section_title("Key Findings")

    pdf.bullet(
        f"Revenue Concentration: {metrics['cats_for_80']} out of {metrics['total_cats']} categories "
        f"({metrics['cats_for_80']/metrics['total_cats']*100:.0f}%) drive 80% of total revenue. "
        f"'{metrics['top_category']}' alone contributes {metrics['top_cat_share']:.1f}% "
        f"(R$ {metrics['top_cat_revenue']:,.0f})."
    )
    pdf.bullet(
        f"Customer Retention Gap: Only {metrics['repeat_rate']:.1f}% of customers made a repeat "
        f"purchase. {metrics['one_time_pct']:.1f}% are one-time buyers — a massive opportunity "
        f"for retention programs and loyalty incentives."
    )
    pdf.bullet(
        f"Delivery Impact on Satisfaction: On-time deliveries score an average of "
        f"{metrics['early_review']:.2f} stars vs {metrics['late_review']:.2f} for late deliveries "
        f"(a {metrics['review_delta']:.2f}-star gap). On-time rate is {metrics['on_time_rate']:.1f}%."
    )
    pdf.bullet(
        f"Demand Timing: Peak orders occur at {metrics['peak_hour']}:00 hour. "
        f"The most popular price range is {metrics['best_bucket']}. "
        f"Average delivery time is {metrics['avg_delivery']:.0f} days."
    )

    # ── Business Recommendations ──
    pdf.section_title("Business Recommendations")
    pdf.bullet(
        "Launch targeted retention campaigns: With <4% repeat buyers, implement email "
        "re-engagement, loyalty points, and personalized recommendations for the top "
        f"{metrics['cats_for_80']} revenue-driving categories."
    )
    pdf.bullet(
        "Optimize delivery SLAs: The 0.8+ star gap between on-time and late deliveries "
        "makes logistics the single biggest lever for NPS improvement. Prioritize reducing "
        "delivery times in underperforming states."
    )
    pdf.bullet(
        f"Focus promotions on peak hours ({metrics['peak_hour']-1}:00-{metrics['peak_hour']+2}:00) "
        f"and the {metrics['best_bucket']} price range where conversion is highest. "
        f"Use price bundling to increase AOV from the current R$ {metrics['overall_aov']:.0f}."
    )

    # ── Next Steps ──
    pdf.section_title("What I Would Do With More Data / Time")
    pdf.bullet(
        "Build a customer segmentation model (RFM analysis + K-Means clustering) to create "
        "actionable buyer personas for targeted marketing."
    )
    pdf.bullet(
        "Develop a sales forecasting model using time-series analysis (ARIMA/Prophet) to "
        "predict demand by category and optimize inventory planning."
    )
    pdf.bullet(
        "Implement NLP on customer reviews to identify specific product quality issues "
        "and correlate with return/refund rates."
    )
    pdf.bullet(
        "A/B test different pricing strategies within the top-performing price buckets "
        "to optimize margin without hurting conversion."
    )

    # Save
    pdf.output(OUTPUT_PATH)
    print(f"\n✅ Report saved: {OUTPUT_PATH}")
    print(f"   File size: {os.path.getsize(OUTPUT_PATH) / 1024:.1f} KB")


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating Business Insights Report...")
    metrics = load_and_compute_metrics()
    generate_pdf(metrics)
    print("   Open with: open reports/business_insights_report.pdf")
