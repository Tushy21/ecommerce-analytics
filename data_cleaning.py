"""
data_cleaning.py — Olist E-Commerce Data Cleaning & Merging Pipeline
=====================================================================
Loads all Olist CSV files, merges them into a single analysis-ready
DataFrame, engineers features, and saves as Parquet.

Dataset: Brazilian E-Commerce Public Dataset by Olist (Kaggle)
Output:  data/olist_cleaned.parquet
"""

import os
import sys
import time
from typing import Optional
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings("ignore")

# ──────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────
DATA_DIR = "data"
OUTPUT_FILE = os.path.join(DATA_DIR, "olist_cleaned.parquet")

# Expected CSV files from the Olist dataset
EXPECTED_FILES = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "products": "olist_products_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}


# ──────────────────────────────────────────────
# STEP 1: Load all CSV files
# ──────────────────────────────────────────────
def load_all_datasets(data_dir: str) -> dict:
    """Load all Olist CSV files into a dictionary of DataFrames."""
    print("[1/6] Loading all CSV files...")

    datasets = {}
    missing = []

    for name, filename in EXPECTED_FILES.items():
        filepath = os.path.join(data_dir, filename)
        if not os.path.exists(filepath):
            missing.append(filename)
            continue
        df = pd.read_csv(filepath)
        datasets[name] = df
        print(f"   ✓ {filename:50s} → {len(df):>8,} rows, {df.shape[1]} cols")

    if missing:
        print(f"\n❌ Missing files in '{data_dir}/':")
        for f in missing:
            print(f"   - {f}")
        print("\nDownload from: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce")
        print("Unzip and place ALL csv files in the 'data/' folder.\n")
        sys.exit(1)

    return datasets


# ──────────────────────────────────────────────
# STEP 2: Merge into a single analysis DataFrame
# ──────────────────────────────────────────────
def merge_datasets(datasets: dict) -> pd.DataFrame:
    """
    Merge all tables into a single denormalized DataFrame.
    Join path: orders → items → products → category_translation
                     → customers
                     → payments (aggregated per order)
                     → reviews (aggregated per order)
    """
    print("\n[2/6] Merging datasets...")

    orders = datasets["orders"]
    items = datasets["items"]
    products = datasets["products"]
    customers = datasets["customers"]
    payments = datasets["payments"]
    reviews = datasets["reviews"]
    categories = datasets["category_translation"]

    # 1. Translate product categories from Portuguese to English
    products = products.merge(categories, on="product_category_name", how="left")
    print(f"   ✓ Products + category translation → {len(products):,} rows")

    # 2. Orders + Order Items (one order can have multiple items)
    df = orders.merge(items, on="order_id", how="inner")
    print(f"   ✓ Orders + Items → {len(df):,} rows")

    # 3. Add product info
    df = df.merge(
        products[["product_id", "product_category_name",
                   "product_category_name_english",
                   "product_weight_g", "product_photos_qty"]],
        on="product_id", how="left"
    )
    print(f"   ✓ + Products → {len(df):,} rows")

    # 4. Add customer info
    df = df.merge(
        customers[["customer_id", "customer_unique_id",
                    "customer_city", "customer_state"]],
        on="customer_id", how="left"
    )
    print(f"   ✓ + Customers → {len(df):,} rows")

    # 5. Aggregate payments per order (total payment, installments, method)
    payment_agg = payments.groupby("order_id").agg(
        total_payment=("payment_value", "sum"),
        payment_installments=("payment_installments", "max"),
        payment_type=("payment_type", "first"),  # primary payment method
    ).reset_index()
    df = df.merge(payment_agg, on="order_id", how="left")
    print(f"   ✓ + Payments → {len(df):,} rows")

    # 6. Add review scores
    review_agg = reviews.groupby("order_id").agg(
        review_score=("review_score", "mean"),
    ).reset_index()
    df = df.merge(review_agg, on="order_id", how="left")
    print(f"   ✓ + Reviews → {len(df):,} rows")

    print(f"\n   Final merged dataset: {len(df):,} rows × {df.shape[1]} columns")
    return df


# ──────────────────────────────────────────────
# STEP 3: Handle Missing Values
# ──────────────────────────────────────────────
def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    """
    Handle missing values with business-appropriate strategies.
    """
    print("\n[3/6] Handling missing values...")

    rows_before = len(df)

    # Report missing
    missing = df.isnull().sum()
    missing_cols = missing[missing > 0]
    if len(missing_cols) > 0:
        print("   Missing values before cleaning:")
        for col in missing_cols.index:
            pct = missing_cols[col] / len(df) * 100
            print(f"     {col:40s} → {missing_cols[col]:>6,} ({pct:.1f}%)")

    # Fill category names
    df["product_category_name_english"] = df["product_category_name_english"].fillna("unknown")
    df["product_category_name"] = df["product_category_name"].fillna("unknown")

    # Fill numeric nulls
    df["review_score"] = df["review_score"].fillna(df["review_score"].median())
    df["product_weight_g"] = df["product_weight_g"].fillna(0)
    df["product_photos_qty"] = df["product_photos_qty"].fillna(0)

    # Drop rows where price is missing or zero
    df = df[df["price"].notna() & (df["price"] > 0)].copy()

    # Only keep delivered orders for meaningful analysis
    df = df[df["order_status"] == "delivered"].copy()

    rows_after = len(df)
    print(f"\n   Removed {rows_before - rows_after:,} rows (non-delivered / invalid price)")
    print(f"   Remaining: {rows_after:,} rows")
    print(f"   Missing values after cleaning: {df.isnull().sum().sum()}")

    return df


# ──────────────────────────────────────────────
# STEP 4: Parse & Engineer DateTime Features
# ──────────────────────────────────────────────
def engineer_datetime(df: pd.DataFrame) -> pd.DataFrame:
    """
    Parse timestamps and extract time features for demand analysis.
    """
    print("\n[4/6] Engineering datetime features...")

    # Parse all timestamp columns
    time_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "shipping_limit_date",
    ]
    for col in time_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # Primary timestamp for analysis
    ts = df["order_purchase_timestamp"]
    df["order_date"] = ts.dt.date
    df["order_month"] = ts.dt.to_period("M").astype(str)
    df["order_hour"] = ts.dt.hour.astype("int8")
    df["order_day_of_week"] = ts.dt.dayofweek.astype("int8")  # 0=Mon, 6=Sun
    df["order_day_name"] = ts.dt.day_name()
    df["is_weekend"] = df["order_day_of_week"].isin([5, 6]).astype("int8")

    # Delivery performance metrics
    df["delivery_days"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.days
    df["delivery_vs_estimate"] = (
        df["order_estimated_delivery_date"] - df["order_delivered_customer_date"]
    ).dt.days  # positive = delivered early

    print(f"   Added: order_date, order_month, order_hour, order_day_of_week, "
          f"day_name, is_weekend")
    print(f"   Added: delivery_days, delivery_vs_estimate")
    print(f"   Date range: {df['order_purchase_timestamp'].min().date()} → "
          f"{df['order_purchase_timestamp'].max().date()}")

    return df


# ──────────────────────────────────────────────
# STEP 5: Engineer Business Features
# ──────────────────────────────────────────────
def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create business-relevant features for analysis.
    """
    print("\n[5/6] Engineering business features...")

    # Revenue = price + freight (total customer cost per item)
    df["revenue"] = df["price"] + df["freight_value"]

    # Price buckets for pricing analysis
    df["price_bucket"] = pd.cut(
        df["price"],
        bins=[0, 25, 50, 100, 200, 500, float("inf")],
        labels=["$0-25", "$25-50", "$50-100", "$100-200", "$200-500", "$500+"],
    )

    # Rename category for readability
    df["category"] = df["product_category_name_english"]

    # Clean up category names
    df["category"] = df["category"].str.replace("_", " ").str.title()

    # Customer state region mapping (Brazil)
    region_map = {
        "SP": "Southeast", "RJ": "Southeast", "MG": "Southeast", "ES": "Southeast",
        "PR": "South", "SC": "South", "RS": "South",
        "BA": "Northeast", "PE": "Northeast", "CE": "Northeast", "MA": "Northeast",
        "PB": "Northeast", "RN": "Northeast", "AL": "Northeast", "SE": "Northeast", "PI": "Northeast",
        "DF": "Central-West", "GO": "Central-West", "MT": "Central-West", "MS": "Central-West",
        "AM": "North", "PA": "North", "AC": "North", "RO": "North",
        "RR": "North", "AP": "North", "TO": "North",
    }
    df["customer_region"] = df["customer_state"].map(region_map).fillna("Other")

    print(f"   Added: revenue, price_bucket, category (cleaned), customer_region")
    print(f"   Unique categories: {df['category'].nunique()}")
    print(f"   Revenue range: R${df['revenue'].min():.2f} – R${df['revenue'].max():.2f}")

    return df


# ──────────────────────────────────────────────
# STEP 6: Save Cleaned Data
# ──────────────────────────────────────────────
def save_data(df: pd.DataFrame, output_path: str) -> None:
    """Save as Parquet for fast, compressed storage."""
    print(f"\n[6/6] Saving cleaned data to {output_path}...")

    df.to_parquet(output_path, index=False, engine="pyarrow")

    file_size = os.path.getsize(output_path) / (1024 ** 2)
    print(f"   ✅ Saved! File size: {file_size:.1f} MB")
    print(f"   Total rows: {len(df):,}")
    print(f"   Total columns: {df.shape[1]}")
    print(f"\n   Key columns for analysis:")
    key_cols = [
        "order_id", "customer_unique_id", "category", "price",
        "freight_value", "revenue", "order_purchase_timestamp",
        "order_month", "order_hour", "review_score", "price_bucket",
        "customer_state", "customer_region", "delivery_days",
    ]
    for col in key_cols:
        if col in df.columns:
            print(f"     • {col} ({df[col].dtype})")


# ──────────────────────────────────────────────
# MAIN PIPELINE
# ──────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  Olist E-Commerce Data Cleaning Pipeline")
    print("  Dataset: Brazilian E-Commerce (2016-2018)")
    print("=" * 60)

    total_start = time.time()

    # 1. Load all CSVs
    datasets = load_all_datasets(DATA_DIR)

    # 2. Merge into one table
    df = merge_datasets(datasets)

    # 3. Handle missing values
    df = handle_missing(df)

    # 4. DateTime features
    df = engineer_datetime(df)

    # 5. Business features
    df = engineer_features(df)

    # 6. Save
    save_data(df, OUTPUT_FILE)

    total_time = time.time() - total_start
    print(f"\n🎉 Pipeline complete in {total_time:.1f}s")
    print(f"   Output: {OUTPUT_FILE}")
    print(f"   Ready for analysis!\n")


if __name__ == "__main__":
    main()
