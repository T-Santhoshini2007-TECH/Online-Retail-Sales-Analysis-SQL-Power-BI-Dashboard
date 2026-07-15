"""
STEP 2: LOAD CSV DATA INTO SQLITE
===================================
Run from the project root folder:
    python sql/02_load_data.py

What this does:
1. Reads the raw Online Retail CSV (handles encoding issues automatically)
2. Does light cleaning (standardizes column names, drops fully-empty rows)
3. Creates the database using the schema in 01_create_tables.sql
4. Loads the cleaned data into the SQLite database at db/retail.db

Why SQLite: it's a single file, needs zero server setup, and Power BI
can connect to it directly (via an ODBC driver) or you can export query
results as CSV for Power BI — both paths are covered in the README.
"""

import pandas as pd
import sqlite3
import os
import sys

RAW_PATH = "data/online_retail.csv"
DB_PATH = "db/retail.db"
SCHEMA_PATH = "sql/01_create_tables.sql"

os.makedirs("db", exist_ok=True)

# -----------------------------------------------------------------------
# 1. LOAD THE RAW CSV (try multiple encodings — this dataset is notorious
#    for needing latin1/cp1252 instead of utf-8)
# -----------------------------------------------------------------------
df = None
last_error = None
for enc in ["utf-8", "latin1", "cp1252", "ISO-8859-1"]:
    for sep in [",", ";", "\t"]:
        try:
            df = pd.read_csv(RAW_PATH, encoding=enc, sep=sep, engine="python", on_bad_lines="skip")
            # A correct read should find more than 1 column. If we only got
            # 1 column, the separator guess was wrong — keep trying.
            if df.shape[1] > 1:
                print(f"STEP 1: Loaded successfully using encoding='{enc}', sep='{sep}'")
                break
            else:
                df = None
        except Exception as e:
            last_error = e
    if df is not None:
        break

if df is None:
    print(f"ERROR: Could not read {RAW_PATH} with any common encoding.")
    print(f"Last error: {last_error}")
    print("Make sure the file exists at data/online_retail.csv")
    print("(If your download is .xlsx instead of .csv, open it in Excel")
    print(" and use 'Save As' -> CSV, or tell me and I'll adjust the script.)")
    sys.exit(1)

print(f"Shape (rows, columns): {df.shape}")
print("Columns found:", df.columns.tolist())

# -----------------------------------------------------------------------
# 2. NORMALIZE COLUMN NAMES
# -----------------------------------------------------------------------
# The dataset's real column names vary slightly by source (e.g.
# "InvoiceNo" vs "Invoice", "CustomerID" vs "Customer ID"). We map
# whatever we find to our standard schema names.
df.columns = [c.strip() for c in df.columns]


def find_column(possible_names, columns):
    normalized = {c.lower().replace(" ", "").replace("_", ""): c for c in columns}
    for name in possible_names:
        key = name.lower().replace(" ", "").replace("_", "")
        if key in normalized:
            return normalized[key]
    return None


col_map = {
    "invoice_no": find_column(["InvoiceNo", "Invoice"], df.columns),
    "stock_code": find_column(["StockCode"], df.columns),
    "description": find_column(["Description"], df.columns),
    "quantity": find_column(["Quantity"], df.columns),
    "invoice_date": find_column(["InvoiceDate"], df.columns),
    "unit_price": find_column(["UnitPrice", "Price"], df.columns),
    "customer_id": find_column(["CustomerID", "Customer ID"], df.columns),
    "country": find_column(["Country"], df.columns),
}

missing = [k for k, v in col_map.items() if v is None]
if missing:
    print(f"\nERROR: Could not find these expected columns: {missing}")
    print("Available columns are:", df.columns.tolist())
    print("Edit col_map near the top of this script to match your file's actual names.")
    sys.exit(1)

print(f"\nSTEP 2: Column mapping resolved: {col_map}")

# Rename to our standard schema names.
df = df.rename(columns={v: k for k, v in col_map.items()})
df = df[list(col_map.keys())]

# -----------------------------------------------------------------------
# 3. LIGHT CLEANING
# -----------------------------------------------------------------------
before = len(df)
# Drop rows with no invoice number or no description — not usable.
df = df.dropna(subset=["invoice_no", "description"])
print(f"\nSTEP 3: Dropped {before - len(df)} rows missing invoice_no/description.")

# Parse the date properly.
# Show a few raw values before parsing, so we can diagnose format issues.
print("\nSample raw invoice_date values before parsing:")
print(df["invoice_date"].head(5).tolist())

# This dataset uses day-month-year with a DOT as the time separator,
# e.g. "01-12-2010 8.26" means Dec 1, 2010 at 8:26. That's an unusual
# format pandas can't guess automatically, so we match it explicitly.
parsed = pd.to_datetime(df["invoice_date"], format="%d-%m-%Y %H.%M", errors="coerce")

# Fallback attempts in case some rows use a slightly different pattern.
if parsed.isnull().mean() > 0.5:
    parsed = pd.to_datetime(df["invoice_date"], format="%m/%d/%Y %H:%M", errors="coerce")
if parsed.isnull().mean() > 0.5:
    parsed = pd.to_datetime(df["invoice_date"], format="%d/%m/%Y %H:%M", errors="coerce")
if parsed.isnull().mean() > 0.5:
    parsed = pd.to_datetime(df["invoice_date"], errors="coerce")

df["invoice_date"] = parsed
bad_dates = df["invoice_date"].isnull().sum()
print(f"Rows with unparseable invoice_date: {bad_dates}")

# customer_id often has legitimate missing values (guest checkouts) —
# we keep those rows but they'll be excluded from customer-level queries.
missing_customers = df["customer_id"].isnull().sum()
print(f"Rows with missing customer_id (kept, but excluded from customer analysis): {missing_customers}")

# -----------------------------------------------------------------------
# 4. CREATE THE DATABASE SCHEMA
# -----------------------------------------------------------------------
conn = sqlite3.connect(DB_PATH)
with open(SCHEMA_PATH, "r") as f:
    schema_sql = f.read()
conn.executescript(schema_sql)
print(f"\nSTEP 4: Schema created in {DB_PATH}")

# -----------------------------------------------------------------------
# 5. LOAD DATA INTO SQLITE
# -----------------------------------------------------------------------
df["invoice_date"] = df["invoice_date"].astype(str)  # SQLite stores dates as text
df.to_sql("retail_transactions", conn, if_exists="append", index=False)

row_count = conn.execute("SELECT COUNT(*) FROM retail_transactions").fetchone()[0]
print(f"\nSTEP 5: Loaded {row_count} rows into 'retail_transactions' table.")

conn.close()
print(f"\nDone! Database ready at: {DB_PATH}")
print("Next: run the analysis queries with sql/03_run_queries.py")