-- =====================================================================
-- DUCKDB DATA ANALYST ASSESSMENT - VIEWS (TASKS 1-6)
--
-- Verified 2026-12-20 against a fresh load of the assessment data
-- (DuckDB 2.0.1): all six views create cleanly and return rows.
--   vw_q1_net_sales_by_category        102 rows
--   vw_q2_wellness_club_annual_spend      1 row  (6,240 current members)
--   vw_q3_growth_price_vs_volume        240 rows
--   vw_q4_category_earnings_bridge        6 rows
--   vw_q5_campaign_wc202603_evaluation    2 rows  (treatment / holdout)
--   vw_q6_r1_vs_gold_reconciliation       2 rows
--
-- Run after load_data.sql has created the 10 tables.
-- Source: compiled from assessment_all_code.py (DUCKDB Data Analyst notebook).
-- =====================================================================

-- ---------------------------------------------------------------------
-- TASK 1. NET SALES BY CATEGORY (FY2026 & FY2027)
-- ---------------------------------------------------------------------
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
    p.category;

-- ---------------------------------------------------------------------
-- TASK 2. WELLNESS CLUB ACTIVE MEMBERS & ANNUAL SPEND
-- (trailing 12 months from the latest transaction date)
-- ---------------------------------------------------------------------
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
FROM member_spend_12m;

-- ---------------------------------------------------------------------
-- TASK 3. 18-MONTH NET SALES GROWTH: CATEGORY, STORE, PRICE VS. VOLUME
-- ---------------------------------------------------------------------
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
FROM paired;

-- ---------------------------------------------------------------------
-- TASK 4. CATEGORY EARNINGS & MARKETING SUMMARY RECONCILIATION
-- ---------------------------------------------------------------------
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
GROUP BY p.category;

-- ---------------------------------------------------------------------
-- TASK 5. MARCH 2026 CAMPAIGN (WC-2026-03) EVALUATION & HOLDOUT
-- ---------------------------------------------------------------------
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
GROUP BY audience_group;

-- ---------------------------------------------------------------------
-- TASK 6. AUDITING legacy_reports & EXPLAINING R01
-- (March 2026 calendar vs. Gold fiscal period 12 reconciliation)
-- ---------------------------------------------------------------------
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
ORDER BY 1;
