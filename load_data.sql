-- =============================================================================
-- BrightLearn AI Data Analyst Assessment - Database Load Script
-- Run from inside the folder containing the extracted CSV files
-- (e.g. Files/zip/), with the database path relative to the repo root:
--   duckdb ../../assessment.duckdb < ../../load_data.sql
-- =============================================================================

CREATE OR REPLACE TABLE dim_date AS
SELECT
    CAST(date_key AS DATE) AS date_key,
    CAST(year AS BIGINT) AS year,
    CAST(month AS BIGINT) AS month,
    CAST(month_name AS VARCHAR) AS month_name,
    CAST(quarter AS VARCHAR) AS quarter,
    CAST(day_of_week AS VARCHAR) AS day_of_week,
    CAST(is_weekend AS BOOLEAN) AS is_weekend,
    CAST(fiscal_year AS BIGINT) AS fiscal_year,
    CAST(fiscal_quarter AS VARCHAR) AS fiscal_quarter,
    CAST(fiscal_period AS BIGINT) AS fiscal_period,
    CAST(fiscal_week AS BIGINT) AS fiscal_week,
    CAST(fiscal_period_label AS VARCHAR) AS fiscal_period_label
FROM read_csv_auto('1792578539336_dim_date.csv', sample_size = -1);

CREATE OR REPLACE TABLE dim_product AS
SELECT * FROM read_csv_auto('1792578543727_dim_product.csv', sample_size = -1);

CREATE OR REPLACE TABLE dim_store AS
SELECT * FROM read_csv_auto('1792578546840_dim_store.csv', sample_size = -1);

CREATE OR REPLACE TABLE dim_customer AS
SELECT * FROM read_csv_auto('1792578570221_dim_customer.csv', sample_size = -1);

CREATE OR REPLACE TABLE legacy_reports AS
SELECT * FROM read_csv_auto('1792578555101_legacy_reports.csv', sample_size = -1);

CREATE OR REPLACE TABLE legacy_report_figures AS
SELECT * FROM read_csv_auto('1792578559313_legacy_report_figures.csv', sample_size = -1);

CREATE OR REPLACE TABLE mkt_category_month AS
SELECT * FROM read_csv_auto('1792578562369_mkt_category_month.csv', sample_size = -1);

CREATE OR REPLACE TABLE fact_campaign_audience AS
SELECT * FROM read_csv_auto('1792578565901_fact_campaign_audience.csv', sample_size = -1);

CREATE OR REPLACE TABLE product_cost_greg AS
SELECT * FROM read_csv_auto('1792578575335_product_cost_greg.csv', sample_size = -1);

CREATE OR REPLACE TABLE fact_sales_line AS
SELECT
    CAST(sales_line_key AS VARCHAR) AS sales_line_key,
    CAST(transaction_id AS VARCHAR) AS transaction_id,
    CAST(date_key AS DATE) AS date_key,
    CAST(store_key AS VARCHAR) AS store_key,
    CAST(customer_key AS VARCHAR) AS customer_key,
    CAST(product_key AS VARCHAR) AS product_key,
    CAST(quantity AS BIGINT) AS quantity,
    CAST(gross_amount AS DOUBLE) AS gross_amount,
    CAST(discount_amount AS DOUBLE) AS discount_amount,
    CAST(discount_funder AS VARCHAR) AS discount_funder,
    CAST(dispensing_fee AS DOUBLE) AS dispensing_fee,
    CAST(net_amount AS DOUBLE) AS net_amount
FROM read_csv_auto('1792578578870_fact_sales_line.csv', sample_size = -1);
