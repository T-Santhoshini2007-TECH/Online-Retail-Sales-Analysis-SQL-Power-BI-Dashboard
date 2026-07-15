-- =========================================================
-- STEP 1: DATABASE SCHEMA
-- =========================================================
-- This defines the table structure for our retail transactions.
-- Run automatically by 02_load_data.py — you don't need to run this
-- file manually, but it's here so you can see and explain the schema
-- design (this is a legitimate thing to walk through in interviews).

DROP TABLE IF EXISTS retail_transactions;

CREATE TABLE retail_transactions (
    invoice_no      TEXT,       -- Invoice/transaction ID. Starts with 'C' if cancelled.
    stock_code      TEXT,       -- Product code
    description     TEXT,       -- Product name
    quantity        INTEGER,    -- Units purchased (negative = return/cancellation)
    invoice_date    TEXT,       -- Date and time of transaction (stored as ISO text in SQLite)
    unit_price      REAL,       -- Price per unit
    customer_id     TEXT,       -- Customer identifier (some rows may be missing this)
    country         TEXT        -- Customer's country
);

-- Index on invoice_date speeds up date-range and trend queries.
CREATE INDEX idx_invoice_date ON retail_transactions(invoice_date);

-- Index on customer_id speeds up customer-level aggregation queries.
CREATE INDEX idx_customer_id ON retail_transactions(customer_id);
