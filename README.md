DuckDB Data Analyst — Retail Sales & Dimensional Analysis


📋 Project Overview

This project contains the end-to-end data exploration, data quality validation, and analytical SQL/Python workflow for the DuckDB Data Analyst Assessment. Using DuckDB inside a Databricks workspace environment, the analysis connects to a star-schema retail database (assessment.duckdb) containing 315,182 sales line items to evaluate product performance, temporal trends, customer tier contributions, and fiscal year category sales.
This project looks at the sales and customer performance of a retail pharmacy business operating across South Africa.

The main purpose of the assessment was to use the available business data to answer questions that would normally come from retail management. These included sales performance, customer spending, category performance, campaign effectiveness and the reliability of existing management reports.

I used SQL to explore the data, investigate the relationships between tables and create views for the different business questions. I also worked on presenting the results in a management dashboard.


• Tools & Technologies: DuckDB, SQL, Python (pandas, matplotlib, seaborn), Databricks Notebooks
- SQL – data analysis and creation of analytical views.
- DuckDB – database storage and querying.
- Rill – management dashboard development.
- GitHub – project documentation and version control.

## Business Questions

The analysis was structured around six main areas:

1. **Sales performance:** Net sales by product category and fiscal period for FY2026 and FY2027.
2. **Wellness Club:** Membership numbers and annual member spending.
3. **Sales growth:** Changes in sales by category and store, including the contribution of price and sales volume.
4. **Category performance:** Understanding category earnings and reconciling Marketing's figures with the gold data.
5. **Campaign analysis:** Evaluating the March 2026 Wellness Club campaign and assessing the evidence for future campaigns.
6. **Reporting review:** Reviewing the existing reports, identifying conflicting definitions and reconciling the R01 report.




🗄️ Database Schema (assessment.duckdb)

The database follows a dimensional star schema alongside legacy reporting and marketing tables:

Table Name	Type	Description
fact_sales_line
	Fact Table	Core transactional line-item sales data (315,182 rows).
fact_campaign_audience
	Fact Table	Marketing campaign targeting and audience records.
dim_customer
	Dimension	Customer profiles including slowly changing tier history (is_current_tier).
dim_product
	Dimension	Product catalog, names, and category classifications.
dim_store
	Dimension	Store locations and attributes.
dim_date
	Dimension	Calendar and fiscal calendar attributes (fiscal_year, fiscal_period).
product_cost_greg
	Reference	Product cost lookup data.
mkt_category_month
	Aggregate	Monthly category-level marketing metrics.
legacy_reports / legacy_report_figures
	Legacy	Historical baseline report metadata and figures for reconciliation.


⚙️ Workflow & Analysis Breakdown


1. Environment Setup & Database Attachment

• Installed duckdb and seaborn in the Databricks notebook environment.
• Connected to a local DuckDB instance (brightlearn.duckdb) and mounted assessment.duckdb in READ_ONLY mode to prevent accidental mutations during initial exploration.
• Verified ingestion integrity by confirming fact_sales_line matched the expected 315,182 source rows from workspace.default.data_analyst_fact_sales_line.

2. Schema Inspection & Data Quality Auditing

Executed automated schema checks (DESCRIBE) and data quality audits across core fact and dimension tables:
• Completeness Checks: Audited fact_sales_line for NULL values across foreign keys (transaction_id, product_key, store_key, and customer_key).
• Duplicate Detection: Checked composite grain (transaction_id, product_key) for duplicate line-item entries.
• Temporal Coverage: Validated MIN(date_key), MAX(date_key), and total distinct trading days.

3. Dimensional & Fiscal Year Analysis

• Product & Monthly Performance: Joined fact_sales_line with dim_product and dim_date to identify the top 5 revenue-generating products and track monthly net sales trajectories.
• Customer Tier Segmentation: Filtered dim_customer on is_current_tier = TRUE to accurately aggregate distinct customers and net sales by current loyalty tier without double-counting historical tier changes.
• FY2026–FY2027 Category Breakdown: Aggregated net_amount across fiscal_year (2026 & 2027) and fiscal_period by product category using DuckDB SQL and pandas grouping.

4. Assessment Tasks 1–6 (Views & Visualizations)

**(Note: Add your specific summary of the SQL views created and charts generated in Tasks 1–6 here.)**

🚀 How to Run This Project

1. Install Dependencies:
Ensure Python 3.x is available along with the required packages:bash
pip install duckdb pandas matplotlib seaborn
Use code with caution.
2. Database Placement:
Place assessment.duckdb in your working directory and update the db_path variable in the script to match your local file path:python
con = duckdb.connect("path/to/assessment.duckdb")
Use code with caution.
3. Execute Notebooks / Scripts:
	• Run Part 1 to attach the database and run initial exploratory queries.
	• Run Parts 2–6+ sequentially to execute row-count assertions, data quality checks, dimensional aggregations, and chart generation.

BrightLearn AI Data Analyst Assessment

This repository contains the Databricks-compatible SQL views (views.sql), analytical summary (SUBMISSION.md), and interactive dashboard built for the BrightLearn AI Data Analyst Assessment. Working with a dimensional retail and pharmacy database (assessment.duckdb — 315,182 sales line items), this work answers six core executive questions covering fiscal category performance, Wellness Club member value, 18-month price-vs-volume growth, category profitability reconciliation, March 2026 campaign uplift and holdout sizing, and legacy BI report governance.

Contents


File	What it is
views.sql
	Standalone ANSI/Databricks-compatible SQL script creating the 8 analytical views (vw_q1 through vw_q6b) that power every reported figure.
SUBMISSION.md
	Executive write-up detailing methodology, verified findings, rand-for-rand reconciliations, assumptions, and business recommendations.
dashboard/
	Interactive dashboard files and screenshots connected directly to the vw_q* views in assessment.duckdb.


Prerequisites

• DuckDB 1.1 or later
• [TODO: Add your dashboard tool and version, e.g., Power BI Desktop v2.138+ / Tableau Desktop 2024.3]

How to reproduce

1. Unzip the supplied data into [TODO: folder name, e.g., data/].
2. Build the database:
	• macOS/Linux: duckdb assessment.duckdb < load_data.sql
	• Windows PowerShell: duckdb assessment.duckdb -c ".read load_data.sql"
3. Check the load: SELECT COUNT(*) FROM fact_sales_line; should return 315,182.
4. Create the views:
	• macOS/Linux: duckdb assessment.duckdb < views.sql
	• Windows PowerShell: duckdb assessment.duckdb -c ".read views.sql"
5. Point [TODO: Dashboard Tool] at assessment.duckdb using [TODO: your connection steps, e.g., DuckDB ODBC driver / Python connector].

Views


View	Grain	Answers question
vw_q1_net_sales_by_category
	One row per (fiscal_year, fiscal_period, category)	Q1
vw_q2_wellness_club_annual_spend
	Single summary row across active loyalty members	Q2
vw_q3_growth_price_vs_volume
	One row per (category, store_name) comparing first 9M vs. last 9M	Q3
vw_q4_category_earnings_reconciliation
	One row per category bridging Gold margin vs. Marketing summary	Q4
vw_q5a_campaign_wc202603_evaluation
	One row per audience_group (treatment vs. holdout)	Q5
vw_q5b_next_campaign_holdout_size
	Single summary row with required power sample size	Q5
vw_q6a_legacy_reports_audit
	One row per legacy report (R1–R12)	Q6
vw_q6b_r1_vs_gold_reconciliation
	One row per category reconciling R1 Mar 2026 vs. Gold FY2027 P1	Q6


Dashboard


The interactive filters allow users to slice net sales, margin, member spend, and campaign uplift by fiscal year (FY2026–FY2027), fiscal period, product category, store, and campaign audience group.
Walkthrough recording: [TODO: paste walkthrough video link]

Key findings

• Wellness Club Member Base & Annual Spend (Q2): There are 6,240 current Wellness Club members (is_current_tier = TRUE), of whom 6,230 shopped in the trailing 12 months, generating R142,524,460.32 in net sales (R22,840.46 average annual spend per member; R22,877.97 per active shopper).
• Category Earnings & Cost Coverage (Q4): Beauty leads defended gross margin at R23,674,439.23 (with R18,903,343.94 in uncosted SKU sales), followed by Front shop (R19,072,779.46 defended margin), Baby (R13,520,422.45), Dispensary (R11,960,177.62), Pharmacy OTC (R9,098,664.71), and Wellness food (R3,130,369.27).
• March 2026 Campaign Evaluation & Holdout Sizing (Q5): Across 2,422 treatment members vs. 1,054 holdout members in WC-2026-03, treatment average 12-week spend rose by +R1,951.66 compared to +R258.29 in holdout—a Difference-in-Differences net uplift of +R1,693.38 per member (~R4.10M total incremental net sales), confirming positive lift after controlling for baseline selection bias. Detecting a 5% uplift (R419.83 above the R8,396.68 holdout baseline mean, SD R9,189.08) at 80% power (α = 0.05) requires 7,512 holdout members per group.
• Legacy Reports Governance & R1 Reconciliation (Q6): Retire R9 (0 views in 90 days), R10 (4 views; redundant subset of R5), and R7 (once-off biased campaign report) first; seven legacy reports (R1, R3, R5, R7, R8, R9, R11) conflict with Gold definitions. Reconciling R1 (March 2026) to Gold (FY2027 Period 1: 2026-02-23 to 2026-03-22) produces R0.00 residual variance across all 6 categories once adjusted for: (1) calendar March vs. 4-4-5 fiscal cutoff dates, (2) gross till sales vs. net sales after discounts, (3) exclusion of pharmacy dispensing fees, and (4) R1 counting returns positively as till activity (ABS(gross_amount)).

Data quality notes

• SCD Type 2 Customer Tier History (dim_customer): Filtered on is_current_tier = TRUE when calculating current Wellness Club membership (6,240 members) to prevent duplicate counting across historical tier transitions.
• Date Key Data Type (dim_date): date_key is stored directly as a DATE column (2026-02-23 to 2026-03-22 for FY2027 Period 1), requiring explicit alignment between calendar month boundaries (year, month) and the 4-4-5 fiscal calendar (fiscal_year, fiscal_period).
• Signed Returns in fact_sales_line: Identified 6,422 return rows (gross_amount < 0 / quantity < 0, totaling -R4,682,443 net), which Gold nets against sales while legacy report R1 sums as absolute till activity.
• Partial SKU Cost Coverage (product_cost_greg): Separated known COGS (cost_price IS NOT NULL) from uncosted SKU net sales (cost_price IS NULL) in vw_q4_category_earnings_reconciliation rather than treating missing costs as zero-cost 100% margin.

Limitations

• Missing Unit Costs (product_cost_greg): Several SKUs lack a cost_price entry (e.g., R18.90M in Beauty and R17.69M in Dispensary net sales have NULL cost), meaning true full-category gross profit cannot be finalized without full supplier cost tables; I would request complete historical/current SKU cost schedules from Merchandise & Finance.
• Unattributed Guest Transactions (fact_sales_line): Sales rows with NULL customer_key cannot be tied to Wellness Club cohorts or campaign holdout groups; I would confirm with POS / Data Engineering whether these represent non-member till checkouts or unmapped loyalty swipes.
• Campaign Cost & Margin Data: fact_campaign_audience captures audience assignment (treatment vs. holdout) and incremental net sales, but does not store direct campaign execution/mailing costs needed to compute net ROI; I would ask Marketing Operations for campaign spend figures.

Compatibility

Views use only SQL that also runs on Databricks SQL.


