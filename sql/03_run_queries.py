"""
STEP 3: RUN THE ANALYSIS QUERIES
===================================
Run from the project root folder:
    python sql/03_run_queries.py

This connects to the SQLite database, runs each analysis query one at a
time, prints both the SQL and its results, and exports each result as a
CSV into powerbi/ — those CSVs are what you'll load into Power BI to
build your dashboard visuals.
"""

import sqlite3
import pandas as pd
import os

DB_PATH = "db/retail.db"
OUTPUT_DIR = "powerbi"

os.makedirs(OUTPUT_DIR, exist_ok=True)

if not os.path.exists(DB_PATH):
    print(f"ERROR: {DB_PATH} not found. Run sql/02_load_data.py first.")
    raise SystemExit(1)

conn = sqlite3.connect(DB_PATH)

# Each query is defined here with a short name used for the exported CSV
# filename. Keeping them in Python (rather than re-parsing the .sql file)
# makes it easy to export each result separately.
queries = {
    "q1_top_products_by_revenue": """
        SELECT description, SUM(quantity * unit_price) AS total_revenue,
               SUM(quantity) AS total_units_sold
        FROM retail_transactions
        WHERE quantity > 0
        GROUP BY description
        ORDER BY total_revenue DESC
        LIMIT 10;
    """,
    "q2_monthly_revenue_trend": """
        SELECT strftime('%Y-%m', invoice_date) AS month,
               SUM(quantity * unit_price) AS monthly_revenue,
               COUNT(DISTINCT invoice_no) AS num_orders
        FROM retail_transactions
        WHERE quantity > 0
        GROUP BY month
        ORDER BY month;
    """,
    "q3_revenue_by_country": """
        SELECT country, SUM(quantity * unit_price) AS total_revenue,
               COUNT(DISTINCT invoice_no) AS num_orders
        FROM retail_transactions
        WHERE quantity > 0
        GROUP BY country
        ORDER BY total_revenue DESC
        LIMIT 15;
    """,
    "q4_top_customers": """
        SELECT customer_id, country, SUM(quantity * unit_price) AS total_spent,
               COUNT(DISTINCT invoice_no) AS num_orders
        FROM retail_transactions
        WHERE quantity > 0 AND customer_id IS NOT NULL
        GROUP BY customer_id
        ORDER BY total_spent DESC
        LIMIT 10;
    """,
    "q5_average_order_value": """
        SELECT AVG(order_total) AS average_order_value
        FROM (
            SELECT invoice_no, SUM(quantity * unit_price) AS order_total
            FROM retail_transactions
            WHERE quantity > 0
            GROUP BY invoice_no
        );
    """,
    "q6_cancellation_rate": """
        SELECT
            SUM(CASE WHEN invoice_no LIKE 'C%' THEN 1 ELSE 0 END) AS cancelled_rows,
            COUNT(*) AS total_rows,
            ROUND(100.0 * SUM(CASE WHEN invoice_no LIKE 'C%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_cancelled
        FROM retail_transactions;
    """,
    "q7_customer_frequency_segments": """
        SELECT order_count_bucket, COUNT(*) AS num_customers
        FROM (
            SELECT customer_id, COUNT(DISTINCT invoice_no) AS order_count,
                CASE
                    WHEN COUNT(DISTINCT invoice_no) = 1 THEN '1 order'
                    WHEN COUNT(DISTINCT invoice_no) BETWEEN 2 AND 5 THEN '2-5 orders'
                    WHEN COUNT(DISTINCT invoice_no) BETWEEN 6 AND 10 THEN '6-10 orders'
                    ELSE '10+ orders'
                END AS order_count_bucket
            FROM retail_transactions
            WHERE quantity > 0 AND customer_id IS NOT NULL
            GROUP BY customer_id
        )
        GROUP BY order_count_bucket
        ORDER BY num_customers DESC;
    """,
}

for name, sql in queries.items():
    print(f"\n{'=' * 60}")
    print(f"{name}")
    print("=" * 60)
    print("SQL:")
    print(sql.strip())
    print("\nResult:")
    result = pd.read_sql_query(sql, conn)
    print(result.to_string(index=False))

    out_path = os.path.join(OUTPUT_DIR, f"{name}.csv")
    result.to_csv(out_path, index=False)
    print(f"-> Saved: {out_path}")

conn.close()
print(f"\nAll queries complete. CSVs for Power BI are in the '{OUTPUT_DIR}/' folder.")
print("Next: open Power BI Desktop, use 'Get Data' -> 'Text/CSV' and load")
print("each CSV in powerbi/, or connect directly to db/retail.db via an")
print("ODBC SQLite driver (see README for both options).")