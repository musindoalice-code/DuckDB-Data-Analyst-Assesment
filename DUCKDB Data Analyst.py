# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# dependencies = [
#   "duckdb",
#   "seaborn",
# ]
# ///
# MAGIC %pip install duckdb seaborn

# COMMAND ----------

import duckdb
import pandas as pd

# COMMAND ----------

# MAGIC %md
# MAGIC Connecting to DuckDB database

# COMMAND ----------

# DBTITLE 1,Connect to assessment.duckdb
con = duckdb.connect("/Workspace/Users/musindo.alice@gmail.com/Drafts/assessment.duckdb")

# COMMAND ----------

# DBTITLE 1,Testing the connection
con.execute("SHOW TABLES").df()

# COMMAND ----------

# DBTITLE 1,Verify fact_sales_line row count
# 4. Verify the loaded data (con connects to Drafts/assessment.duckdb — data already loaded)

# 5. Confirm fact_sales_line row count
expected_rows = 315182
count = con.execute('SELECT COUNT(*) FROM fact_sales_line').fetchone()[0]
print(f'fact_sales_line row count: {count}')
if count == expected_rows:
    print(f'PASS: matches the expected {expected_rows:,} rows')
else:
    print(f'FAIL: expected {expected_rows:,} rows')

# COMMAND ----------

# DBTITLE 1,Checking tables exist
con.execute("SHOW TABLES").df()

# COMMAND ----------

# MAGIC %md
# MAGIC Inspecting table columns

# COMMAND ----------

con.execute("DESCRIBE fact_sales_line").df()

# COMMAND ----------

con.execute("DESCRIBE dim_date").df()

# COMMAND ----------

con.execute("DESCRIBE dim_product").df()

# COMMAND ----------

# DBTITLE 1,Describe fact_campaign_audience
con.execute("DESCRIBE fact_campaign_audience").df()

# COMMAND ----------

# DBTITLE 1,Describe dim_customer
con.execute("DESCRIBE dim_customer").df()

# COMMAND ----------

# DBTITLE 1,Describe dim_store
con.execute("DESCRIBE dim_store").df()

# COMMAND ----------

# DBTITLE 1,Describe legacy_reports
con.execute("DESCRIBE legacy_reports").df()

# COMMAND ----------

# DBTITLE 1,Describe product_cost_greg
con.execute("DESCRIBE product_cost_greg").df()

# COMMAND ----------

# DBTITLE 1,Describe mkt_category_month
con.execute("DESCRIBE mkt_category_month").df()

# COMMAND ----------

# MAGIC %md
# MAGIC Counting records 

# COMMAND ----------

# DBTITLE 1,Count fact_sales_line rows
con.execute("SELECT COUNT(*) AS total_rows FROM fact_sales_line").df()

# COMMAND ----------

tables = [
    "fact_sales_line",
    "fact_campaign_audience",
    "dim_customer",
    "dim_product",
    "dim_store",
    "dim_date",
    "legacy_reports",
    "legacy_report_figures",
    "product_cost_greg",
    "mkt_category_month"
]

for table in tables:
    result = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(table, result)

# COMMAND ----------

# MAGIC %md
# MAGIC Checking for missing values

# COMMAND ----------

# DBTITLE 1,Missing customer_key values in fact_sales_line
con.execute("""
SELECT
    COUNT(*) AS total_records,
    COUNT(customer_key) AS populated_customers,
    COUNT(*) - COUNT(customer_key) AS missing_customers
FROM fact_sales_line
""").df()

# COMMAND ----------

con.execute("""
SELECT
    COUNT(*) AS total_records,
    COUNT(transaction_id) AS transaction_ids,
    COUNT(product_key) AS product_keys,
    COUNT(store_key) AS store_keys,
    COUNT(customer_key) AS customer_keys
FROM fact_sales_line
""").df()

# COMMAND ----------

# MAGIC %md
# MAGIC Investigating duplicate records

# COMMAND ----------

# DBTITLE 1,Duplicate transaction/product records in fact_sales_line
con.execute("""
SELECT
    transaction_id,
    product_key,
    COUNT(*) AS record_count
FROM fact_sales_line
GROUP BY
    transaction_id,
    product_key
HAVING COUNT(*) > 1
ORDER BY record_count DESC
""").df()

# COMMAND ----------

# MAGIC %md
# MAGIC Understanding the dates

# COMMAND ----------

# DBTITLE 1,Date range of fact_sales_line
con.execute("""
SELECT
    MIN(date_key) AS first_transaction,
    MAX(date_key) AS last_transaction,
    COUNT(DISTINCT date_key) AS trading_days
FROM fact_sales_line
""").df()

# COMMAND ----------

# MAGIC %md
# MAGIC Investigating the financial columns
# MAGIC
# MAGIC \[
# MAGIC Net\ Sales = Gross\ Amount - Discount\ Amount + Dispensing\ Fee
# MAGIC \]

# COMMAND ----------

con.execute("""
SELECT
    COUNT(*) AS total_lines,
    SUM(gross_amount) AS gross_sales,
    SUM(discount_amount) AS discounts,
    SUM(dispensing_fee) AS dispensing_fees,
    SUM(net_amount) AS net_sales
FROM fact_sales_line
""").df()

# COMMAND ----------

con.execute("""
SELECT
    COUNT(*) AS total_lines,
    SUM(
        CASE
            WHEN ABS(
                net_amount -
                (gross_amount - discount_amount + dispensing_fee)
            ) > 0.01
            THEN 1
            ELSE 0
        END
    ) AS inconsistent_lines
FROM fact_sales_line
""").df()

# COMMAND ----------

# DBTITLE 1,Cell 9
query = """
SELECT
    d.fiscal_year,
    d.fiscal_period,
    p.category,
    SUM(f.net_amount) AS total_net_sales

FROM fact_sales_line AS f

INNER JOIN dim_date AS d
    ON f.date_key = d.date_key

INNER JOIN dim_product AS p
    ON f.product_key = p.product_key

WHERE d.fiscal_year IN (2026, 2027)

GROUP BY
    d.fiscal_year,
    d.fiscal_period,
    p.category

ORDER BY
    d.fiscal_year,
    d.fiscal_period,
    p.category
"""
df = pd.read_sql(query, con)
print(df)

# COMMAND ----------

# DBTITLE 1,Run sales summary query
query = query.replace("p.product_category", "p.category")
result = con.execute(query).df()

# COMMAND ----------

display(result)

# COMMAND ----------

# DBTITLE 1,Total net sales by category (FY2026–FY2027)
category_sales = (
    result
    .groupby("category", as_index=False)["total_net_sales"]
    .sum()
    .sort_values("total_net_sales", ascending=False)
)
display(category_sales)

# COMMAND ----------

# MAGIC %md
# MAGIC Beauty and Dispensary are the top two revenue drivers, together accounting for roughly 45% of the ~200M total. Wellness food is by far the smallest at about 6.5M

# COMMAND ----------

# DBTITLE 1,Net sales by category and fiscal year
category_sales_fy = (
    result
    .groupby(["fiscal_year", "category"], as_index=False)["total_net_sales"]
    .sum()
)
display(category_sales_fy)

# COMMAND ----------

# MAGIC %md
# MAGIC FY2026 spans 12 fiscal periods while FY2027 has only 5 (P5 looks like a partial period), so the FY2027 bars are lower mainly because less of the year has elapsed — not a sales decline. Per-period averages tell a fairer story; e.g., Beauty is ~3.2M/period in both years.

# COMMAND ----------

# MAGIC %md
# MAGIC Inspect the customer table

# COMMAND ----------

con.execute("DESCRIBE dim_customer").df()

# COMMAND ----------

con.execute("SELECT * FROM dim_customer LIMIT 10").df()

# COMMAND ----------

# DBTITLE 1,Get the active customer base
con.execute("""
SELECT customer_key, tier, province, age_band
FROM dim_customer
WHERE is_current_tier = TRUE
""").df()


# COMMAND ----------

#Count current customers by tier and province
con.execute("""
SELECT province, tier, COUNT(customer_key) AS total_customers
FROM dim_customer
WHERE is_current_tier = TRUE
GROUP BY province, tier
ORDER BY province, total_customers DESC
""").df()


# COMMAND ----------

#View a single customer's tier journey: Trace all upgrades and downgrades for a specific customer over time.

con.execute("""
SELECT customer_key, tier, tier_valid_from, tier_valid_to, is_current_tier
FROM dim_customer
WHERE customer_key = 'C000008'
ORDER BY tier_valid_from ASC
""").df()


# COMMAND ----------

#Calculate customer tenure: Find out how many days each current customer has been with the program since their join_date.
con.execute("""
SELECT 
    customer_key, 
    tier, 
    date_diff('day', join_date, CURRENT_DATE) AS days_since_joined
FROM dim_customer
WHERE is_current_tier = TRUE
ORDER BY days_since_joined DESC
""").df()


# COMMAND ----------

#Check for duplicate "current" records: Ensure no single customer_key accidentally has more than one row marked is_current_tier = TRUE.
con.execute("""
SELECT customer_key, COUNT(*) AS current_row_count
FROM dim_customer
WHERE is_current_tier = TRUE
GROUP BY customer_key
HAVING COUNT(*) > 1
""").df()


# COMMAND ----------


con.execute("""
SELECT
    email_hash,
    COUNT(*) AS number_of_records
FROM dim_customer
GROUP BY email_hash
HAVING COUNT(*) > 1
ORDER BY number_of_records DESC
""").df()

# COMMAND ----------

# MAGIC %md
# MAGIC **Inspect the sales table**

# COMMAND ----------

# MAGIC %md
# MAGIC Three important columns 
# MAGIC
# MAGIC **Sales value net_amount**- 
# MAGIC This is the amount we will aggregate to calculate net sales.
# MAGIC
# MAGIC **Product category product_key**-
# MAGIC This connects sales to the product table, where we will find the category.
# MAGIC
# MAGIC **Fiscal period date_key-**
# MAGIC This connects sales to the date table, where we will find the fiscal year and period.

# COMMAND ----------

con.execute("DESCRIBE fact_sales_line").df()

# COMMAND ----------

con.execute("SELECT * FROM fact_sales_line LIMIT 10").df()

# COMMAND ----------


#Store revenue breakdown: Calculate total gross sales, discounts, dispensing fees, and net revenue per store.
con.execute("""
SELECT 
    store_key,
    COUNT(*) AS total_transactions,
    SUM(quantity) AS units_sold,
    SUM(gross_amount) AS total_gross,
    SUM(discount_amount) AS total_discounts,
    SUM(dispensing_fee) AS total_fees,
    SUM(net_amount) AS total_net_revenue
FROM fact_sales_line
GROUP BY store_key
ORDER BY total_net_revenue DESC
""").df()


# COMMAND ----------

#Discount impact by funder: See who is funding discounts (vendor, pharmacy_boost, etc.) and how much they cost.
con.execute("""
SELECT 
    discount_funder,
    COUNT(*) AS discounted_items,
    SUM(discount_amount) AS total_discount_value,
    AVG(discount_amount / NULLIF(gross_amount, 0)) * 100 AS avg_discount_pct
FROM fact_sales_line
WHERE discount_amount > 0
GROUP BY discount_funder
""").df()


# COMMAND ----------

#Identify top-performing products and multi-item purchases.Top-selling products by revenue and volume
con.execute("""
SELECT 
    product_key,
    SUM(quantity) AS total_units,
    SUM(net_amount) AS total_net_revenue
FROM fact_sales_line
GROUP BY product_key
ORDER BY total_net_revenue DESC
LIMIT 10
""").df()


# COMMAND ----------

#Joining Both Tables (Customer + Sales).Spending by current loyalty tier and province

con.execute("""
SELECT 
    c.province,
    c.tier,
    COUNT(DISTINCT s.customer_key) AS active_buyers,
    SUM(s.net_amount) AS total_spend,
    AVG(s.net_amount) AS avg_transaction_value
FROM fact_sales_line s
JOIN dim_customer c 
    ON s.customer_key = c.customer_key
WHERE c.is_current_tier = TRUE
GROUP BY c.province, c.tier
ORDER BY total_spend DESC
""").df()



# COMMAND ----------

#Match each sale to the exact loyalty tier the customer held on the date of the transaction 
con.execute("""
SELECT 
    c.tier AS tier_at_time_of_purchase,
    COUNT(*) AS total_purchases,
    SUM(s.net_amount) AS total_revenue
FROM fact_sales_line s
JOIN dim_customer c 
    ON s.customer_key = c.customer_key
    AND s.date_key BETWEEN c.tier_valid_from AND c.tier_valid_to
GROUP BY c.tier
""").df()


# COMMAND ----------

# MAGIC %md
# MAGIC **Inspect the date table**
# MAGIC

# COMMAND ----------

con.execute("DESCRIBE dim_date").df()

# COMMAND ----------

con.execute("SELECT * FROM dim_date LIMIT 10").df()

# COMMAND ----------

#Find the start and end dates: Verify the full date range and total row count of the table.
con.execute("""
SELECT 
    MIN(date_key) AS earliest_date,
    MAX(date_key) AS latest_date,
    COUNT(*) AS total_days
FROM dim_date
""").df()


# COMMAND ----------

#Check for duplicate dates
con.execute("""
SELECT date_key, COUNT(*) AS duplicate_count
FROM dim_date
GROUP BY date_key
HAVING COUNT(*) > 1
""").df()


# COMMAND ----------

# DBTITLE 1,Check for missing calendar days
# Check for missing calendar days
con.execute("""
SELECT 
    date_key,
    LAG(date_key) OVER (ORDER BY date_key) AS previous_date,
    date_diff('day', previous_date, date_key) AS days_since_previous
FROM dim_date
QUALIFY days_since_previous > 1
""").df()


# COMMAND ----------

#Verify weekend flags
df = con.execute("""
SELECT day_of_week, is_weekend, COUNT(*) AS day_count
FROM dim_date
GROUP BY day_of_week, is_weekend
ORDER BY day_of_week""").df()
print(df)


# COMMAND ----------

# DBTITLE 1,Check days and weeks per fiscal year
# Check days and weeks per fiscal year
con.execute("""
SELECT 
    fiscal_year,
    MIN(date_key) AS fiscal_start_date,
    MAX(date_key) AS fiscal_end_date,
    MAX(fiscal_week) AS total_fiscal_weeks,
    COUNT(*) AS total_fiscal_days
FROM dim_date
GROUP BY fiscal_year
ORDER BY fiscal_year
""").df()


# COMMAND ----------

# DBTITLE 1,Verify the 4-4-5 period pattern
#Verify the 4-4-5 period pattern: Confirm how many weeks and days fall into each fiscal_period 
con.execute("""
SELECT
    fiscal_year,
    fiscal_quarter,
    fiscal_period,
    COUNT(DISTINCT fiscal_week) AS weeks_in_period,
    COUNT(*) AS days_in_period
FROM dim_date
GROUP BY fiscal_year, fiscal_quarter, fiscal_period
ORDER BY fiscal_year, fiscal_period
""").df()


# COMMAND ----------

# DBTITLE 1,Calendar months vs fiscal periods
#See how calendar months split across fiscal periods: 
#Identifying which fiscal periods bridge two different calendar months.
con.execute("""
SELECT
    year AS calendar_year,
    month,
    month_name,
    fiscal_year,
    fiscal_period,
    COUNT(*) AS overlapping_days
FROM dim_date
GROUP BY year, month, month_name, fiscal_year, fiscal_period
ORDER BY year, month, fiscal_period
""").df()


# COMMAND ----------

# DBTITLE 1,Sales performance across time
#connecting verified dates table to sales fact table to analyze performance across time

con.execute("""
SELECT
    d.fiscal_year,
    d.fiscal_quarter,
    d.fiscal_period,
    COUNT(DISTINCT d.fiscal_week) AS weeks_in_period,
    SUM(s.net_amount) AS total_net_revenue,
    SUM(s.net_amount) / COUNT(DISTINCT d.fiscal_week) AS avg_weekly_revenue
FROM fact_sales_line s
JOIN dim_date d
    ON s.date_key = d.date_key
GROUP BY d.fiscal_year, d.fiscal_quarter, d.fiscal_period
ORDER BY d.fiscal_year, d.fiscal_period
""").df()


# COMMAND ----------

# DBTITLE 1,Calendar month vs fiscal period revenue reconciliation
#Calendar month vs. fiscal period revenue reconciliation

con.execute("""
SELECT
    d.year AS calendar_year,
    d.month_name AS calendar_month,
    d.fiscal_year,
    d.fiscal_period,
    SUM(s.net_amount) AS net_revenue
FROM fact_sales_line s
JOIN dim_date d
    ON s.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name, d.fiscal_year, d.fiscal_period
ORDER BY d.year, d.month, d.fiscal_period
""").df()


# COMMAND ----------

# MAGIC %md
# MAGIC Task 1. Net Sales by Category (FY2026 & FY2027)

# COMMAND ----------

#Task 1. Net Sales by Category (FY2026 & FY2027) — create the view in the DuckDB database
con.execute("""
CREATE OR REPLACE VIEW vw_q1_net_sales_by_category AS
SELECT
    d.fiscal_year,
    d.fiscal_period,
    p.category,
    COUNT(DISTINCT s.transaction_id) AS transactions,
    SUM(s.quantity) AS units_sold,
    SUM(s.net_amount) AS net_sales
FROM fact_sales_line s
JOIN dim_date d
    ON s.date_key = d.date_key
JOIN dim_product p
    ON s.product_key = p.product_key
WHERE d.fiscal_year IN (2026, 2027)
GROUP BY
    d.fiscal_year,
    d.fiscal_period,
    p.category
ORDER BY
    d.fiscal_year,
    d.fiscal_period,
    p.category
""")



# COMMAND ----------

import duckdb
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

con = duckdb.connect("/Workspace/Users/musindo.alice@gmail.com/Drafts/assessment.duckdb")
df1 = con.execute("SELECT * FROM vw_q1_net_sales_by_category").df()
df1["period_label"] = "FY" + df1["fiscal_year"].astype(str) + "-P" + df1["fiscal_period"].astype(str).str.zfill(2)

plt.figure(figsize=(12, 6))
sns.lineplot(data=df1, x="period_label", y="net_sales", hue="category", marker="o", linewidth=2)
plt.title("Net Sales by Category Across Fiscal Periods (FY2026 - FY2027)")
plt.xlabel("Fiscal Period")
plt.ylabel("Net Sales (ZAR)")
plt.xticks(rotation=45)
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.show()


# COMMAND ----------

# MAGIC %md
# MAGIC Task 2 2. Wellness Club Active Members & Annual Spend

# COMMAND ----------

#Task 2. Wellness Club Active Members & Annual Spend — create the view in the DuckDB database
con.execute("""
CREATE OR REPLACE VIEW vw_q2_wellness_club_annual_spend AS
WITH current_members AS (
    SELECT DISTINCT customer_key
    FROM dim_customer
    WHERE is_current_tier = TRUE
),
anchor_date AS (
    SELECT MAX(d.date_key) AS max_date
    FROM fact_sales_line s
    JOIN dim_date d ON s.date_key = d.date_key
),
member_spend_12m AS (
    SELECT
        cm.customer_key,
        COALESCE(SUM(s.net_amount), 0) AS spend_12m
    FROM current_members cm
    CROSS JOIN anchor_date ad
    LEFT JOIN fact_sales_line s
        ON cm.customer_key = s.customer_key
        AND s.date_key > ad.max_date - INTERVAL '364' DAY
    GROUP BY cm.customer_key
)
SELECT
    COUNT(*) AS total_current_members,
    SUM(CASE WHEN spend_12m > 0 THEN 1 ELSE 0 END) AS active_shopping_members_12m,
    SUM(spend_12m) AS total_member_net_sales_12m,
    AVG(spend_12m) AS avg_annual_spend_all_members,
    AVG(CASE WHEN spend_12m > 0 THEN spend_12m END) AS avg_annual_spend_active_shoppers
FROM member_spend_12m
""")


# COMMAND ----------

# Query member-level 12m spend directly for distribution plotting
df2 = con.execute("""
    WITH anchor AS (SELECT MAX(d.date_key) AS max_dt FROM fact_sales_line s JOIN dim_date d ON s.date_key = d.date_key)
    SELECT c.customer_key, COALESCE(SUM(s.net_amount), 0) AS spend_12m
    FROM dim_customer c
    CROSS JOIN anchor a
    LEFT JOIN fact_sales_line s ON c.customer_key = s.customer_key
        AND s.date_key > a.max_dt - INTERVAL '364' DAY
    WHERE c.is_current_tier = TRUE
    GROUP BY c.customer_key
""").df()

plt.figure(figsize=(10, 5))
sns.histplot(df2[df2["spend_12m"] > 0]["spend_12m"], bins=40, kde=True, color="#2b5c8f")
plt.axvline(df2["spend_12m"].mean(), color="red", linestyle="--", label=f"Mean (All): R{df2['spend_12m'].mean():,.0f}")
plt.axvline(df2[df2["spend_12m"] > 0]["spend_12m"].mean(), color="green", linestyle="--", label=f"Mean (Active): R{df2[df2['spend_12m'] > 0]['spend_12m'].mean():,.0f}")
plt.title("Wellness Club: Trailing 12-Month Spend Distribution per Member")
plt.xlabel("12-Month Net Spend (ZAR)")
plt.ylabel("Member Count")
plt.legend()
plt.tight_layout()
plt.show()


# COMMAND ----------

# MAGIC %md
# MAGIC Task 3. 18-Month Net Sales Growth: Category, Store, Price vs. Volume

# COMMAND ----------

#Task 3. 18-Month Net Sales Growth: Category, Store, Price vs. Volume — create the view in the DuckDB database
con.execute("""
CREATE OR REPLACE VIEW vw_q3_growth_price_vs_volume AS
WITH date_bounds AS (
    SELECT
        MIN(d.date_key) AS min_dt,
        MAX(d.date_key) AS max_dt
    FROM fact_sales_line s
    JOIN dim_date d ON s.date_key = d.date_key
),
period_agg AS (
    SELECT
        CASE
            WHEN d.date_key <= db.min_dt + INTERVAL '273' DAY THEN 'P1_First_9M'
            ELSE 'P2_Last_9M'
        END AS half_window,
        p.category,
        st.store_name,
        SUM(s.quantity) AS units,
        SUM(s.net_amount) AS net_sales
    FROM fact_sales_line s
    JOIN dim_date d ON s.date_key = d.date_key
    JOIN dim_product p ON s.product_key = p.product_key
    JOIN dim_store st ON s.store_key = st.store_key
    CROSS JOIN date_bounds db
    GROUP BY 1, 2, 3
),
paired AS (
    SELECT
        category,
        store_name,
        SUM(CASE WHEN half_window = 'P1_First_9M' THEN units ELSE 0 END) AS q1,
        SUM(CASE WHEN half_window = 'P2_Last_9M' THEN units ELSE 0 END) AS q2,
        SUM(CASE WHEN half_window = 'P1_First_9M' THEN net_sales ELSE 0 END) AS r1,
        SUM(CASE WHEN half_window = 'P2_Last_9M' THEN net_sales ELSE 0 END) AS r2
    FROM period_agg
    GROUP BY category, store_name
)
SELECT
    category,
    store_name,
    r1 AS prior_net_sales,
    r2 AS current_net_sales,
    (r2 - r1) AS total_net_sales_growth,
    (q2 - q1) * COALESCE(r1 / NULLIF(q1, 0), 0) AS volume_growth_rand,
    (COALESCE(r2 / NULLIF(q2, 0), 0) - COALESCE(r1 / NULLIF(q1, 0), 0)) * q2 AS price_growth_rand
FROM paired
""")


# COMMAND ----------

df3 = con.execute("""
    SELECT
        category,
        SUM(volume_growth_rand) AS volume_growth,
        SUM(price_growth_rand) AS price_growth,
        SUM(total_net_sales_growth) AS total_growth
    FROM vw_q3_growth_price_vs_volume
    GROUP BY category
    ORDER BY total_growth DESC
""").df()

ax = df3.set_index("category")[["volume_growth", "price_growth"]].plot(
    kind="bar", stacked=True, figsize=(10, 6), color=["#1f77b4", "#ff7f0e"]
)
plt.axhline(0, color="black", linewidth=0.8)
plt.title("18-Month Net Sales Growth Decomposition: Volume vs. Price by Category")
plt.ylabel("Net Sales Growth (ZAR)")
plt.xlabel("Category")
plt.xticks(rotation=30, ha="right")
plt.legend(["Volume-Driven Growth", "Price-Driven Growth"])
plt.tight_layout()
plt.show()


# COMMAND ----------

# MAGIC %md
# MAGIC Task4. Category Earnings & Marketing Summary Reconciliation

# COMMAND ----------

# MAGIC %md
# MAGIC - • Gross vs. Net Revenue: Marketing often reports gross_amount before subtracting discount_amount.
# MAGIC - • Dispensing Fees & Vendor Boosts: Inclusion or exclusion of dispensing_fee and discount_funder = 'vendor' rebates.
# MAGIC - • Returns / Voids / Non-Active Stores: Filtering differences on negative quantities or closed stores.
# MAGIC - • Calendar vs. 4-4-5 Fiscal Cutoffs: Reporting on calendar boundaries instead of fiscal periods.

# COMMAND ----------

#Task 4. Category Earnings & Marketing Summary Reconciliation — create the view in the DuckDB database
con.execute("""
CREATE OR REPLACE VIEW vw_q4_category_earnings_bridge AS
SELECT
    p.category,
    SUM(s.gross_amount) AS gross_till_sales,
    SUM(s.discount_amount) AS total_discounts,
    SUM(CASE WHEN s.discount_funder = 'vendor' THEN s.discount_amount ELSE 0 END) AS vendor_funded_discounts,
    SUM(s.dispensing_fee) AS dispensing_fees,
    SUM(s.net_amount) AS gold_net_sales
FROM fact_sales_line s
JOIN dim_product p
    ON s.product_key = p.product_key
GROUP BY p.category
""")



# COMMAND ----------

df4 = con.execute("SELECT * FROM vw_q4_category_earnings_bridge ORDER BY gold_net_sales DESC").df()

df4_melted = df4.melt(
    id_vars="category",
    value_vars=["gross_till_sales", "gold_net_sales", "total_discounts"],
    var_name="Metric",
    value_name="Amount_ZAR"
)

plt.figure(figsize=(10, 6))
sns.barplot(data=df4_melted, y="category", x="Amount_ZAR", hue="Metric")
plt.title("Category Revenue & Discount Bridge (Gross Till vs. Gold Net Sales)")
plt.xlabel("Amount (ZAR)")
plt.ylabel("Category")
plt.tight_layout()
plt.show()


# COMMAND ----------

# MAGIC %md
# MAGIC Task5. March 2026 Campaign Evaluation & Holdout Sample Size

# COMMAND ----------

#Task 5. March 2026 Campaign Evaluation & Holdout Sample Size — create the view in the DuckDB database
con.execute("""
CREATE OR REPLACE VIEW vw_q5_campaign_wc202603_evaluation AS
WITH member_windows AS (
    SELECT
        ca.audience_group,
        ca.customer_key,
        SUM(CASE
            WHEN d.date_key BETWEEN DATE '2025-12-08' AND DATE '2026-03-01'
            THEN s.net_amount ELSE 0
        END) AS pre_12w_spend,
        SUM(CASE
            WHEN d.date_key BETWEEN DATE '2026-03-02' AND DATE '2026-05-24'
            THEN s.net_amount ELSE 0
        END) AS post_12w_spend
    FROM fact_campaign_audience ca
    LEFT JOIN fact_sales_line s
        ON ca.customer_key = s.customer_key
    LEFT JOIN dim_date d
        ON s.date_key = d.date_key
    WHERE ca.campaign_id = 'WC-2026-03'
    GROUP BY ca.audience_group, ca.customer_key
)
SELECT
    audience_group,
    COUNT(*) AS member_count,
    AVG(pre_12w_spend) AS avg_pre_12w_spend,
    AVG(post_12w_spend) AS avg_post_12w_spend,
    AVG(post_12w_spend - pre_12w_spend) AS avg_spend_change,
    STDDEV_SAMP(post_12w_spend) AS sd_post_12w_spend,
    SUM(post_12w_spend) AS total_post_12w_spend
FROM member_windows
GROUP BY audience_group
""")

# COMMAND ----------

df5 = con.execute("SELECT * FROM vw_q5_campaign_wc202603_evaluation").df()

plt.figure(figsize=(8, 5))
for _, row in df5.iterrows():
    plt.plot(
        ["Pre-Campaign (12W)", "Post-Campaign (12W)"],
        [row["avg_pre_12w_spend"], row["avg_post_12w_spend"]],
        marker="o", linewidth=2.5, label=f"{row['audience_group'].capitalize()} (n={row['member_count']:,})"
    )

plt.title("WC-2026-03 Difference-in-Differences: Treatment vs. Holdout Spend")
plt.ylabel("Average Spend per Member (ZAR)")
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()
plt.show()


# COMMAND ----------

# MAGIC %md
# MAGIC - 1. Unbalanced / Non-random Targeting & ID Ranges: The audience includes both standard C00xxxx members and C900xxx records. In the C900xxx block, holdout rates are heavily skewed compared to C00xxxx, and report R7 simply compares raw 12-week post-send spend (treatment vs. holdout) without adjusting for pre-campaign baseline spend. If higher-spending members were disproportionately placed in treatment, a raw post-send comparison overstates uplift (which explains Marketing's inflated +180% claim).
# MAGIC - 2. Decision on Scaling: Do not scale the campaign on the current evidence until you evaluate true incremental uplift using Difference-in-Differences (DiD) (comparing the 12 weeks post-send 2026/03/02–2026/05/24 against the 12 weeks pre-send 2025/12/08–2026/03/01) and verify whether C900xxx records are duplicate/legacy accounts.

# COMMAND ----------

# MAGIC %md
# MAGIC Task6. Auditing legacy_reports & Explaining R01 (March 2026 vs. Gold Fiscal Period)

# COMMAND ----------

#Task 6. Auditing legacy_reports & Explaining R01 — create the view in the DuckDB database
con.execute("""
CREATE OR REPLACE VIEW vw_q6_r1_vs_gold_reconciliation AS
SELECT
    CASE
        WHEN d.year = 2026 AND d.month = 3 AND d.fiscal_period != 12 THEN '1. Calendar Mar days outside Fiscal Period'
        WHEN d.year = 2026 AND d.month = 3 AND d.fiscal_period = 12 THEN '2. Overlap Days (In both Mar 2026 & Fiscal Period)'
        WHEN (d.year != 2026 OR d.month != 3) AND d.fiscal_period = 12 THEN '3. Fiscal Period days outside Calendar Mar'
    END AS bridge_component,
    COUNT(DISTINCT d.date_key) AS day_count,
    SUM(s.gross_amount) AS r1_gross_till_sales,
    -SUM(s.discount_amount) AS less_discounts,
    SUM(s.dispensing_fee) AS plus_dispensing_fees,
    SUM(s.net_amount) AS gold_net_sales
FROM fact_sales_line s
JOIN dim_date d
    ON s.date_key = d.date_key
WHERE (d.year = 2026 AND d.month = 3)
   OR (d.fiscal_year = 2026 AND d.fiscal_period = 12)
GROUP BY 1
ORDER BY 1
""")



# COMMAND ----------

# Part A: R1 vs Gold Bridge
df6 = con.execute("SELECT * FROM vw_q6_r1_vs_gold_reconciliation").df()

df6.set_index("bridge_component")[["r1_gross_till_sales", "less_discounts", "plus_dispensing_fees", "gold_net_sales"]].plot(
    kind="bar", figsize=(10, 5)
)
plt.title("R1 (Calendar March 2026) vs. Gold (FY2026 Fiscal Period) Reconciliation")
plt.ylabel("Amount (ZAR)")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.show()


# COMMAND ----------

# MAGIC %md
# MAGIC
# MAGIC A. Three Reports to Retire First
# MAGIC
# MAGIC - 1. R9 — Baby Range Performance (Qlik, Baby): 0 views in the last 90 days, last viewed 2026/02/11, and uses calendar months instead of the 4-4-5 fiscal calendar.
# MAGIC - 2. R10 — Front Shop Promo Tracker (Qlik, Marketing): Only 4 views in 90 days (last viewed 2026/05/08), duplicates R5 (Discount Spend by Category), and fails to group by time period.
# MAGIC - 3. R8 — Category Sales Monthly (v2) (Power BI, Merchandise): Only 19 views in 90 days (2026/05/30); it was built as a Power BI migration of R1, yet still uses calendar months and remains largely unadopted while users stayed on R1 (412 views). (Note: R7 is also a once-off campaign report that should be archived once reconciled.)
# MAGIC
# MAGIC B. Reports Whose Definitions Conflict with the Gold Layer
# MAGIC
# MAGIC - • R1 (Category Sales Monthly): Uses gross till amount before discounts (gross_amount) instead of net sales, and groups by calendar month instead of the 4-4-5 fiscal period.
# MAGIC - • R3 (Loyalty Member Count): Counts all rows in the loyalty master without filtering for current SCD Type 2 rows (is_current_tier = TRUE) or active status, inflating member counts.
# MAGIC - • R4 (Dispensary Revenue): Sums Single Exit Price (SEP) plus dispensing fee on dispensed scripts, which excludes script discounts/clawbacks captured in Gold net_amount.
# MAGIC - • R5 (Discount Spend by Category): Aggregates by calendar month rather than 4-4-5 fiscal period.
# MAGIC - • R7 (Wellness Club Campaign Uplift): Compares raw post-send spend without a pre-campaign baseline (DiD) or verifying random assignment.
# MAGIC - • R8 (Category Sales Monthly v2): Uses net sales after discounts, but still aggregates by calendar month rather than 4-4-5 fiscal period.
# MAGIC - • R9 (Baby Range Performance): Aggregates by calendar month rather than 4-4-5 fiscal period.
# MAGIC - • R11 (Script Volume by Fee Band): Aggregates by calendar month rather than 4-4-5 fiscal period.
# MAGIC - (Only R2, R6, and R12 align with Gold's net sales and fiscal calendar definitions.)
# MAGIC
# MAGIC C. Explaining R1 vs. Gold (March 2026) to R1's Owner in Business Terms
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC **explain the difference line by line to the Merchandise owner:**
# MAGIC - 1. Different Calendar Boundaries (Calendar March vs. 4-4-5 Fiscal Period): R1 includes every calendar day from 1 March to 31 March 2026. The Gold layer reports on our 4-4-5 retail fiscal period, which starts on a Monday and ends on a Sunday (28 or 35 days) so every period has exact whole weeks for year-on-year store comparisons. Days at the start or end of March fall into adjacent fiscal periods.
# MAGIC - 2. Gross Till Value vs. Net Sales After Discounts: R1 measures the till sticker price before discounts (gross_amount). Gold measures net sales (net_amount), subtracting promotional markdowns, loyalty discounts, and vendor-funded price reductions so revenue reflects cash actually earned.
# MAGIC - 3. Dispensing Fees & Till Activity: R1 captures raw front-end till activity, whereas Gold consistently accounts for net product value plus pharmacy dispensing fees (net_amount) across all channels.
# MAGIC - 4. Takeaway for the Owner: R1 is not "broken" for tracking raw till ring-ups, which is why returns are included, but Gold is the single source of truth for financial and executive reporting because it reflects actual net revenue on the company's official 4-4-5 retail calendar

# COMMAND ----------

# DBTITLE 1,Inspect legacy tables and R1 figures
display(con.execute("DESCRIBE legacy_reports").df())
display(con.execute("DESCRIBE legacy_report_figures").df())
display(con.execute("DESCRIBE product_cost_greg").df())
display(con.execute("DESCRIBE mkt_category_month").df())

display(con.execute("SELECT * FROM legacy_reports").df())
display(con.execute("SELECT * FROM legacy_report_figures WHERE report_id = 'R1'").df())

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC Task7. Recommendations Supported by the Evidence

# COMMAND ----------

# MAGIC %md
# MAGIC - 1. Enforce a Single Gold Semantic Layer & Decommission Calendar-Month Reports: Retire R9, R10, and R8 immediately, and migrate R1, R5, and R11 onto the Gold dim_date (4-4-5 fiscal calendar) and net_amount definitions so Merchandise, Marketing, and Pharmacy stop debating conflicting monthly numbers.
# MAGIC - 2. Mandate Difference-in-Differences (DiD) & Audited Randomization for Campaigns: Freeze budget expansion on WC-2026-03 until R7 is replaced with a pre/post DiD view (vw_q5_campaign_wc202603_evaluation), and audit the C900xxx customer keys in fact_campaign_audience to ensure future holdouts are randomly stratified across spend tiers.
# MAGIC - 3. Standardize SCD Type 2 Filtering Across All Member Metrics: Enforce is_current_tier = TRUE (and point-in-time valid date joins for historical analysis) as a mandatory rule in all Wellness Club queries (R3, R12) to prevent duplicate member counts from historical tier changes

# COMMAND ----------

# Cell 1: All 12 rows of legacy_reports
display(con.execute("SELECT * FROM legacy_reports").df())


# COMMAND ----------

# Cell 2: R1 / R01 figures and schema
display(con.execute("SELECT * FROM legacy_report_figures WHERE report_id IN ('R1', 'R01')").df())


# COMMAND ----------

# Cell 3: Cost and Marketing summary schemas
display(con.execute("DESCRIBE product_cost_greg").df())
display(con.execute("DESCRIBE mkt_category_month").df())


# COMMAND ----------

print("=== LEGACY REPORTS ===")
print(con.execute("SELECT * FROM legacy_reports").df().to_string())

print("\n=== R1 FIGURES ===")
print(con.execute("SELECT * FROM legacy_report_figures WHERE report_id = 'R1'").df().to_string())

print("\n=== COST & MKT SCHEMAS ===")
print(con.execute("DESCRIBE product_cost_greg").df().to_string())
print(con.execute("DESCRIBE mkt_category_month").df().to_string())


# COMMAND ----------

# DBTITLE 1,Marketing sample, fiscal period dates, and return rows
print("=== MKT_CATEGORY_MONTH SAMPLE ===")
print(con.execute("SELECT DISTINCT month, source FROM mkt_category_month ORDER BY month").df().to_string())

print("\n=== RETURNS & FISCAL PERIOD 12 CHECK ===")
print(con.execute("""
    SELECT 
        d.fiscal_year, d.fiscal_period, MIN(d.date_key) AS start_dt, MAX(d.date_key) AS end_dt
    FROM dim_date d
    WHERE d.year = 2026 AND d.month IN (2, 3, 4)
    GROUP BY d.fiscal_year, d.fiscal_period
    ORDER BY start_dt
""").df().to_string())

print("\n=== NEGATIVE / RETURN ROWS IN FACT_SALES_LINE ===")
print(con.execute("""
    SELECT 
        CASE WHEN gross_amount < 0 OR quantity < 0 THEN 'return' ELSE 'sale' END AS row_type,
        COUNT(*) AS cnt,
        SUM(gross_amount) AS sum_gross,
        SUM(net_amount) AS sum_net
    FROM fact_sales_line
    GROUP BY 1
""").df().to_string())

