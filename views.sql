-- =============================================================================
-- BrightLearn AI Data Analyst Assessment - Complete SQL Views (Q1-Q6)
-- Compatible with both DuckDB and Databricks SQL (no DuckDB-only shortcuts).
-- =============================================================================

-- 1. Net Sales by Category for FY2026 and FY2027 (to date)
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
    p.category;

-- 2. Wellness Club Active Member Count & Trailing 12-Month Spend per Member
CREATE OR REPLACE VIEW vw_q2_wellness_club_annual_spend AS
WITH current_members AS (
    SELECT DISTINCT customer_key
    FROM dim_customer
    WHERE is_current_tier = TRUE
),
anchor_date AS (
    SELECT MAX(d.date_key) AS max_date
    FROM fact_sales_line s
    JOIN dim_date d
        ON s.date_key = d.date_key
),
member_spend_12m AS (
    SELECT
        cm.customer_key,
        COALESCE(SUM(
            CASE
                WHEN d.date_key > ad.max_date - INTERVAL '364' DAY
                THEN s.net_amount ELSE 0
            END
        ), 0) AS spend_12m
    FROM current_members cm
    CROSS JOIN anchor_date ad
    LEFT JOIN fact_sales_line s
        ON cm.customer_key = s.customer_key
    LEFT JOIN dim_date d
        ON s.date_key = d.date_key
    GROUP BY cm.customer_key
)
SELECT
    COUNT(*) AS total_current_members,
    SUM(CASE WHEN spend_12m > 0 THEN 1 ELSE 0 END) AS active_shopping_members_12m,
    SUM(spend_12m) AS total_member_net_sales_12m,
    AVG(spend_12m) AS avg_annual_spend_all_members,
    AVG(CASE WHEN spend_12m > 0 THEN spend_12m END) AS avg_annual_spend_active_shoppers
FROM member_spend_12m;

-- 3. 18-Month Net Sales Growth by Category & Store (Price vs. Volume)
CREATE OR REPLACE VIEW vw_q3_growth_price_vs_volume AS
WITH date_bounds AS (
    SELECT
        MIN(d.date_key) AS min_dt,
        MAX(d.date_key) AS max_dt
    FROM fact_sales_line s
    JOIN dim_date d
        ON s.date_key = d.date_key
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
    JOIN dim_date d
        ON s.date_key = d.date_key
    JOIN dim_product p
        ON s.product_key = p.product_key
    JOIN dim_store st
        ON s.store_key = st.store_key
    CROSS JOIN date_bounds db
    GROUP BY
        CASE
            WHEN d.date_key <= db.min_dt + INTERVAL '273' DAY THEN 'P1_First_9M'
            ELSE 'P2_Last_9M'
        END,
        p.category,
        st.store_name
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

-- 4. Category Earnings (Gross Margin) & Marketing Summary Reconciliation Bridge
CREATE OR REPLACE VIEW vw_q4_category_earnings_reconciliation AS
WITH latest_cost AS (
    SELECT
        product_key,
        cost_price
    FROM (
        SELECT
            product_key,
            cost_price,
            ROW_NUMBER() OVER (
                PARTITION BY product_key
                ORDER BY as_of DESC NULLS LAST
            ) AS rn
        FROM product_cost_greg
        WHERE cost_price IS NOT NULL
    ) ranked
    WHERE rn = 1
),
gold_cat AS (
    SELECT
        p.category,
        SUM(s.gross_amount) AS gold_gross_sales,
        SUM(s.discount_amount) AS total_discounts,
        SUM(CASE WHEN s.discount_funder = 'vendor' THEN s.discount_amount ELSE 0 END) AS vendor_funded_discounts,
        SUM(CASE WHEN s.discount_funder != 'vendor' OR s.discount_funder IS NULL THEN s.discount_amount ELSE 0 END) AS retailer_funded_discounts,
        SUM(s.dispensing_fee) AS dispensing_fees,
        SUM(s.net_amount) AS gold_net_sales,
        SUM(CASE WHEN c.cost_price IS NOT NULL THEN s.quantity * c.cost_price ELSE 0 END) AS known_cogs,
        SUM(CASE WHEN c.cost_price IS NULL THEN s.net_amount ELSE 0 END) AS net_sales_missing_cost,
        SUM(CASE WHEN c.cost_price IS NOT NULL THEN s.net_amount - (s.quantity * c.cost_price) ELSE 0 END) AS defended_gross_margin
    FROM fact_sales_line s
    JOIN dim_product p
        ON s.product_key = p.product_key
    LEFT JOIN latest_cost c
        ON s.product_key = c.product_key
    GROUP BY p.category
),
mkt_cat AS (
    SELECT
        category,
        SUM(sales_value) AS mkt_reported_sales
    FROM mkt_category_month
    GROUP BY category
)
SELECT
    g.category,
    ROUND(g.gold_gross_sales, 2) AS gold_gross_sales,
    ROUND(g.total_discounts, 2) AS total_discounts,
    ROUND(g.vendor_funded_discounts, 2) AS vendor_funded_discounts,
    ROUND(g.retailer_funded_discounts, 2) AS retailer_funded_discounts,
    ROUND(g.dispensing_fees, 2) AS dispensing_fees,
    ROUND(g.gold_net_sales, 2) AS gold_net_sales,
    ROUND(COALESCE(m.mkt_reported_sales, 0), 2) AS mkt_reported_sales,
    ROUND(COALESCE(m.mkt_reported_sales, 0) - g.gold_net_sales, 2) AS variance_mkt_minus_gold_net,
    ROUND(g.known_cogs, 2) AS known_cogs,
    ROUND(g.defended_gross_margin, 2) AS defended_gross_margin,
    ROUND(g.net_sales_missing_cost, 2) AS net_sales_missing_cost
FROM gold_cat g
LEFT JOIN mkt_cat m
    ON g.category = m.category;

-- 5A. March 2026 Campaign Evaluation (WC-2026-03) - Difference-in-Differences
CREATE OR REPLACE VIEW vw_q5a_campaign_wc202603_evaluation AS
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

-- 5B. Holdout Sample Size Calculation to Detect a 5% Uplift
CREATE OR REPLACE VIEW vw_q5b_next_campaign_holdout_size AS
SELECT
    member_count AS prior_holdout_count,
    avg_post_12w_spend AS baseline_mean_spend,
    sd_post_12w_spend AS baseline_sd_spend,
    0.05 * avg_post_12w_spend AS minimum_detectable_effect_5pct,
    CEIL(
        (2.0 * POWER(1.96 + 0.84, 2) * POWER(sd_post_12w_spend, 2))
        / NULLIF(POWER(0.05 * avg_post_12w_spend, 2), 0)
    ) AS required_holdout_members_per_group
FROM vw_q5a_campaign_wc202603_evaluation
WHERE audience_group = 'holdout';

-- 6A. Legacy Reports Governance Audit (All 12 Reports)
CREATE OR REPLACE VIEW vw_q6a_legacy_reports_audit AS
SELECT
    report_id,
    report_name,
    tool,
    owner_team,
    refresh,
    views_90d,
    last_viewed,
    CASE
        WHEN report_id IN ('R9', 'R10', 'R7') THEN 'Retire First'
        WHEN report_id = 'R8' THEN 'Candidate for Consolidation'
        ELSE 'Retain / Migrate'
    END AS governance_action,
    CASE
        WHEN report_id = 'R9' THEN '0 views in 90 days; unmaintained calendar-month Qlik extract.'
        WHEN report_id = 'R10' THEN 'Near-zero usage (4 views); redundant subset of R5 discount reporting.'
        WHEN report_id = 'R7' THEN 'Once-off historical campaign report with unadjusted selection bias.'
        WHEN report_id = 'R8' THEN 'Low usage (19 views); incomplete v2 rebuild of R1 using calendar months.'
        ELSE 'Active operational/analytical usage.'
    END AS retirement_rationale,
    CASE
        WHEN report_id IN ('R1', 'R3', 'R5', 'R7', 'R8', 'R9', 'R11') THEN TRUE
        ELSE FALSE
    END AS conflicts_with_gold,
    CASE
        WHEN report_id = 'R1' THEN 'Uses calendar month, gross till sales before discounts, and adds returns positively.'
        WHEN report_id = 'R3' THEN 'Counts all loyalty master rows without filtering SCD Type 2 is_current_tier = TRUE.'
        WHEN report_id = 'R7' THEN 'Raw post-send comparison ignores pre-campaign spend differences (selection bias).'
        WHEN report_id = 'R8' THEN 'Uses calendar month instead of 4-4-5 fiscal calendar.'
        WHEN report_id IN ('R5', 'R9', 'R11') THEN 'Uses calendar month instead of 4-4-5 fiscal period.'
        ELSE 'Aligned with Gold layer definitions.'
    END AS gold_conflict_reason
FROM legacy_reports;

-- 6B. R1 (Calendar March 2026) vs. Gold (FY2027 Period 1) Line-by-Line Bridge
CREATE OR REPLACE VIEW vw_q6b_r1_vs_gold_reconciliation AS
WITH r1_reported AS (
    SELECT
        dimension AS category,
        value AS r1_reported_sales
    FROM legacy_report_figures
    WHERE report_id = 'R1'
),
sales_bridge AS (
    SELECT
        p.category,
        SUM(CASE WHEN d.fiscal_year = 2027 AND d.fiscal_period = 1 THEN s.net_amount ELSE 0 END) AS gold_fy27_p1_net_sales,
        SUM(CASE WHEN d.year = 2026 AND d.month = 3 THEN s.net_amount ELSE 0 END) AS cal_mar26_net_sales,
        SUM(CASE WHEN d.year = 2026 AND d.month = 3 THEN s.gross_amount ELSE 0 END) AS cal_mar26_gross_sales,
        SUM(CASE WHEN d.year = 2026 AND d.month = 3 THEN s.discount_amount ELSE 0 END) AS cal_mar26_discounts,
        SUM(CASE WHEN d.year = 2026 AND d.month = 3 THEN s.dispensing_fee ELSE 0 END) AS cal_mar26_dispensing_fees,
        SUM(CASE
            WHEN d.year = 2026 AND d.month = 3 AND (s.gross_amount < 0 OR s.quantity < 0)
            THEN ABS(s.gross_amount) - s.gross_amount
            ELSE 0
        END) AS cal_mar26_return_sign_flip,
        SUM(CASE WHEN d.year = 2026 AND d.month = 3 THEN ABS(s.gross_amount) ELSE 0 END) AS cal_mar26_r1_reconstructed
    FROM fact_sales_line s
    JOIN dim_date d
        ON s.date_key = d.date_key
    JOIN dim_product p
        ON s.product_key = p.product_key
    WHERE (d.fiscal_year = 2027 AND d.fiscal_period = 1)
        OR (d.year = 2026 AND d.month = 3)
    GROUP BY p.category
)
SELECT
    b.category,
    ROUND(b.gold_fy27_p1_net_sales, 2) AS gold_fy27_p1_net_sales,
    ROUND(b.cal_mar26_net_sales - b.gold_fy27_p1_net_sales, 2) AS step1_cal_vs_fiscal_diff,
    ROUND(b.cal_mar26_discounts, 2) AS step2_add_discounts,
    ROUND(-b.cal_mar26_dispensing_fees, 2) AS step3_less_dispensing_fees,
    ROUND(b.cal_mar26_return_sign_flip, 2) AS step4_add_return_flip,
    ROUND(r.r1_reported_sales, 2) AS r1_reported_sales,
    ROUND(r.r1_reported_sales - b.cal_mar26_r1_reconstructed, 2) AS residual_diff
FROM sales_bridge b
LEFT JOIN r1_reported r
    ON b.category = r.category;
