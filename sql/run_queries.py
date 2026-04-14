"""
sql/run_queries.py — Execute SQL queries against the cleaned dataset
=====================================================================
Uses SQLite in-memory database — no separate DB setup needed.
Loads cleaned parquet → SQLite → runs all 8 business queries.
"""

import os
import sys
import sqlite3
import pandas as pd

# ──────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────
DATA_FILE = os.path.join("data", "olist_cleaned.parquet")
SQL_FILE = os.path.join("sql", "queries.sql")


def load_data_to_sqlite(parquet_path: str):
    """Load parquet into an in-memory SQLite database."""
    print("Loading data into SQLite...")

    if not os.path.exists(parquet_path):
        print(f"❌ File not found: {parquet_path}")
        print("Run 'python data_cleaning.py' first.")
        sys.exit(1)

    df = pd.read_parquet(parquet_path)
    conn = sqlite3.connect(":memory:")
    df.to_sql("ecommerce", conn, index=False, if_exists="replace")

    print(f"   ✓ Loaded {len(df):,} rows into SQLite table 'ecommerce'\n")
    return conn


def parse_queries(sql_path: str):
    """Parse the SQL file into individual named queries."""
    with open(sql_path, "r") as f:
        content = f.read()

    queries = []
    blocks = content.split("-- Q")[1:]  # Split on query markers

    for block in blocks:
        lines = block.strip().split("\n")
        # First line has the query name
        name_line = lines[0]
        name = "Q" + name_line.split("\n")[0].strip()

        # Find the SQL (starts with SELECT)
        sql_lines = []
        capture = False
        for line in lines:
            if line.strip().upper().startswith("SELECT"):
                capture = True
            if capture:
                sql_lines.append(line)

        sql = "\n".join(sql_lines).rstrip(";") if sql_lines else ""
        if sql:
            queries.append((name, sql))

    return queries


def run_all_queries(conn, queries):
    """Execute all queries and display results."""
    print("=" * 70)
    print("  RUNNING BUSINESS QUERIES")
    print("=" * 70)

    for name, sql in queries:
        print(f"\n{'─' * 70}")
        # Clean up name for display
        display_name = name.split("_", 1)[-1].replace("_", " ").title() if "_" in name else name
        print(f"  📊 {name}")
        print(f"{'─' * 70}")

        try:
            result = pd.read_sql_query(sql, conn)
            print(result.to_string(index=False))
            print(f"\n   ({len(result)} rows returned)")
        except Exception as e:
            print(f"   ❌ Error: {e}")

    print(f"\n{'=' * 70}")
    print("  All queries complete!")
    print(f"{'=' * 70}\n")


def main():
    conn = load_data_to_sqlite(DATA_FILE)
    queries = parse_queries(SQL_FILE)
    print(f"Found {len(queries)} queries in {SQL_FILE}\n")
    run_all_queries(conn, queries)
    conn.close()


if __name__ == "__main__":
    main()
