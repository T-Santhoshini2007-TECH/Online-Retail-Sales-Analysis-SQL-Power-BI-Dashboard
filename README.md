# Online Retail Sales Analysis — SQL + Power BI Dashboard

## Overview
An end-to-end data analytics project: loading raw transaction data into a
SQL database, writing analytical queries to answer real business questions,
and visualizing the results in an interactive Power BI dashboard.

## Problem Statement
This project analyzes UK-based online retail transactions to answer:
- What products and countries drive the most revenue?
- How does revenue trend over time?
- Who are the highest-value customers, and how often do customers return?
- What share of transactions are cancellations?

## Dataset
- **Source:** UCI / Kaggle — Online Retail Dataset
- **Size:** 541,909 raw transaction rows -> 540,455 after cleaning
- **Grain:** one row per product line item within an invoice
- **Time range:** December 2010 - December 2011
- **Key columns:** InvoiceNo, StockCode, Description, Quantity, InvoiceDate,
  UnitPrice, CustomerID, Country

## Tech Stack
Python (pandas, sqlite3), SQL, Power BI

## Approach
1. **Load** (`sql/02_load_data.py`) — read raw CSV with automatic encoding
   and delimiter detection, normalized column names, parsed the dataset's
   non-standard date format (`dd-mm-yyyy H.MM`), removed incomplete rows,
   and created a SQLite database with a defined schema
   (`sql/01_create_tables.sql`)
2. **Analyze & Export** (`sql/03_run_queries.py`) — ran 7 SQL queries
   covering top products, monthly revenue trend, revenue by country, top
   customers, average order value, cancellation rate, and customer
   purchase frequency; exported each result as a CSV into `powerbi/`
3. **Visualize** — built a 7-visual Power BI dashboard from the exported
   CSVs with a custom dark theme

## How to Run
```bash
pip install -r requirements.txt
python sql/02_load_data.py
python sql/03_run_queries.py
```

## Key Findings
- **Peak revenue month:** November 2011 (~$1.51M revenue, 2,830 orders) —
  likely holiday shopping buildup
- **Top-selling product:** DOTCOM POSTAGE (~$206K revenue)
- **Top country outside the UK:** Netherlands (~$285K revenue)
- **Top customer:** ID 14646 (Netherlands) — ~$280K spent across 74 orders
- **Average order value:** ~$528.63
- **Cancellation rate:** 1.72% of all transactions
- **Customer loyalty:** most customers (1,973) place 2-5 orders; only 337
  are power users placing 10+ orders — suggesting a retention/loyalty
  opportunity for the majority single- or low-frequency buyers

## Dashboard
![Dashboard](powerbi/dashboard_screenshot.png)

The dashboard includes:
- Monthly revenue trend (line chart)
- Top 10 products by revenue (bar chart)
- Revenue by country (bar chart)
- Top 10 customers by spend (table)
- Average order value & cancellation rate (metric cards)
- Customer purchase frequency segments (bar chart)

## Project Structure
```
sql-powerbi-project/
├── data/
│   └── online_retail.csv        # raw dataset
├── db/
│   └── retail.db                 # SQLite database (generated)
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_load_data.py
│   └── 03_run_queries.py
├── powerbi/
│   ├── q1_top_products_by_revenue.csv
│   ├── q2_monthly_revenue_trend.csv
│   ├── q3_revenue_by_country.csv
│   ├── q4_top_customers.csv
│   ├── q5_average_order_value.csv
│   ├── q6_cancellation_rate.csv
│   ├── q7_customer_frequency_segments.csv
│   ├── dashboard.pbix             # Power BI dashboard file
│   └── dashboard_screenshot.png
├── requirements.txt
└── README.md
```

## What I Learned
Building this project taught me how to take raw, messy real-world data
(inconsistent encodings, a non-standard date format, mixed delimiters)
all the way through to a polished, decision-ready dashboard. Debugging the
SQL date parsing — where every row initially failed silently — reinforced
how important it is to inspect raw data values directly rather than
assume a standard format. On the Power BI side, I learned how automatic
date-hierarchy detection can distort a time series and how to control
column data types and custom sort order to fix it.

## Author
Santhoshini T — [GitHub](https://github.com/T-Santhoshini2007-TECH) |
[LinkedIn](https://linkedin.com/in/santhoshini-t2007)
