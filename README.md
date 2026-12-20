# BrightLearn AI Data Analyst Assessment

![Status](https://shields.io)
![Database](https://shields.io)
![SQL](https://shields.io)
![Dashboard](https://shields.io)

This repository holds my complete solution for the **BrightLearn AI Data Analyst Assessment**. Working with a retail and pharmacy dataset (`assessment.duckdb` — **315,182 sales line items**), I built a clean analytical layer in SQL and an interactive executive dashboard to answer six core business questions around category performance, loyalty member value, 18-month growth drivers, profitability, campaign lift, and BI report governance.

---

## 🎯 What I Set Out to Do
My goal wasn't just to pull numbers—it was to build a **single source of truth** that executives could trust. Retail data gets messy fast when different teams use different definitions for sales, returns, and fiscal calendars. I wanted to create reusable, Databricks-compatible SQL views (`views.sql`) that power an interactive dashboard while bridging the gap between legacy reports and modern "Gold" metrics down to the exact cent.

---

## 💡 What I Discovered & Learned

### Key Discoveries in the Data
* **Returns Were Inflating Legacy Numbers:** Legacy report `R1` looked much higher than our Gold sales numbers because it treated customer returns (`6,422` rows totaling `-R4,682,443`) as positive till activity (`ABS(gross_amount)`) instead of subtracting them.
* **The "100% Margin" Trap:** High-volume categories like Beauty (`R18.90M`) and Dispensary (`R17.69M`) had thousands of sales lines missing supplier unit costs (`cost_price IS NULL`). Treating missing costs as `R0` would have falsely inflated profit margins.
* **Campaign Selection Bias:** Simply comparing campaign recipients to non-recipients overstated success. Using a Difference-in-Differences (DiD) approach isolated the true behavioral lift from baseline spending habits.
* **Severe Report Bloat:** Out of 12 legacy BI reports, 7 contradicted Gold definitions, and several were either completely unused or duplicates of newer reports.

### What I Learned
* **Reconciliation Builds Stakeholder Trust:** Executives won't adopt a new dashboard if it clashes with a report they've used for years—even when the new numbers are right. Building a transparent, rand-for-rand bridge to explain *why* numbers differ is just as important as the analysis itself.
* **Defensive SQL Prevents Silent Errors:** Working with Slowly Changing Dimensions (`dim_customer` tier history) and partial cost tables reinforced how important it is to filter active states (`is_current_tier = TRUE`) and isolate uncosted revenue rather than letting `NULL`s skew totals.
* **Power Analysis Saves Marketing Budget:** Running sample size calculations upfront showed that detecting a realistic 5% campaign lift requires **7,512 holdout members per group**—a critical guardrail against running underpowered A/B tests.

---

## 📊 Executive Summary & Key Findings

* **Wellness Club Member Value (Q2):** Out of **6,240** active Wellness Club members, **6,230** shopped in the past 12 months—generating **R142,524,460.32** in net sales (**R22,840.46** per member, or **R22,877.97** per active shopper).
* **Category Profitability (Q4):** **Beauty** leads defended gross margin at **R23.67M** (excluding R18.90M in uncosted SKU sales), followed by **Front Shop** (R19.07M), **Baby** (R13.52M), **Dispensary** (R11.96M), **Pharmacy OTC** (R9.10M), and **Wellness Food** (R3.13M).
* **March 2026 Campaign Lift & Sample Sizing (Q5):** Across 2,422 treatment members vs. 1,054 holdout members in `WC-2026-03`, average 12-week spend rose by **+R1,951.66** in the treatment group vs. **+R258.29** in holdout. This gives a **net Difference-in-Differences uplift of +R1,693.38 per member** (~R4.10M total incremental net sales). To detect a 5% uplift (`R419.83` above the `R8,396.68` holdout baseline, SD `R9,189.08`) at 80% power ($\alpha = 0.05$), future campaigns need **7,512 holdout members per group**.
* **Legacy Report Reconciliation (Q6):** Reconciling legacy report **R1** (March 2026) against **Gold** (FY2027 Period 1: `2026-02-23` to `2026-03-22`) produces **R0.00 variance** across all 6 categories once adjusted for:
  1. Calendar month vs. 4-4-5 fiscal cutoff dates
  2. Gross till sales vs. net sales after discounts
  3. Exclusion of pharmacy dispensing fees
  4. R1 counting returns as positive till activity

---

## 🚀 Strategic Recommendations & Next Steps

1. **Retire Outdated BI Reports Immediately:** Decommission **R9** (0 views in 90 days), **R10** (4 views; redundant subset of R5), and **R7** (one-off biased campaign report), and align the remaining conflicting reports with Gold definitions.
2. **Close the Cost Data Gap:** Request complete historical and current supplier SKU cost schedules from **Merchandise & Finance** so uncosted sales (especially in Beauty and Dispensary) can be included in true gross profit reporting.
3. **Audit Guest Checkouts:** Partner with **POS & Data Engineering** to verify whether sales rows with `NULL` `customer_key` represent true non-member checkouts or unmapped loyalty card swipes.
4. **Track Campaign Execution Costs:** Gather direct marketing spend (SMS, mailers, promo execution) from **Marketing Operations** to pair with revenue lift and calculate true net campaign ROI.
5. **Enforce Sample Size Minimums:** Require at least **7,512 members per arm** (treatment and holdout) on future loyalty campaigns aiming to measure a 5% spend uplift.

---

## 📁 Repository Structure & Data Model

| File / Folder | What It Does |
| :--- | :--- |
| **`views.sql`** | Standalone ANSI/Databricks-compatible SQL script creating the 8 analytical views (`vw_q1`–`vw_q6b`). |
| **`SUBMISSION.md`** | Deep-dive executive write-up covering methodology, rand-for-rand reconciliations, and assumptions. |
| **`dashboard/`** | Interactive HTML executive dashboard (`Head of Retail - Monthly Executive Dashboard.html`) and screenshots. |

### Analytical Views (`views.sql`)
All views use standard SQL syntax that runs natively in both **DuckDB** and **Databricks SQL**:

| View Name | Granularity | Question |
| :--- | :--- | :---: |
| `vw_q1_net_sales_by_category` | One row per `(fiscal_year, fiscal_period, category)` | **Q1** |
| `vw_q2_wellness_club_annual_spend` | Single summary row across active loyalty members | **Q2** |
| `vw_q3_growth_price_vs_volume` | One row per `(category, store_name)` comparing first 9M vs. last 9M | **Q3** |
| `vw_q4_category_earnings_reconciliation` | One row per category bridging Gold margin vs. Marketing summary | **Q4** |
| `vw_q5a_campaign_wc202603_evaluation` | One row per `audience_group` (treatment vs. holdout) | **Q5** |
| `vw_q5b_next_campaign_holdout_size` | Single summary row with required statistical power sample size | **Q5** |
| `vw_q6a_legacy_reports_audit` | One row per legacy report (`R1`–`R12`) | **Q6** |
| `vw_q6b_r1_vs_gold_reconciliation` | One row per category reconciling R1 (Mar 2026) vs. Gold (FY27 P1) | **Q6** |

---

## 💻 How to Import, Build & Run

### Prerequisites
* **DuckDB** (`v1.1` or later)
* **Any web browser** (Chrome, Edge, Safari, Firefox) to view the dashboard
* *[TODO: Add your dashboard tool and version if applicable, e.g., Power BI Desktop v2.138+ / Tableau Desktop 2024.3]*

### Step-by-Step Setup
1. **Unzip the Data:** Extract the supplied assessment files into a `Files/` directory in the root of this repository.
2. **Import Data & Build the Database:**
   * **macOS / Linux:**
     ```bash
     duckdb assessment.duckdb < load_data.sql
     ```
   * **Windows PowerShell:**
     ```powershell
     duckdb assessment.duckdb -c ".read load_data.sql"
     ```
3. **Verify the Import:** Confirm all rows loaded properly by running:
   ```sql
   SELECT COUNT(*) FROM fact_sales_line;
   -- Expected output: 315182
   ```
4. **Create the Analytical Views:**
   * **macOS / Linux:**
     ```bash
     duckdb assessment.duckdb < views.sql
     ```
   * **Windows PowerShell:**
     ```powershell
     duckdb assessment.duckdb -c ".read views.sql"
     ```
5. **Open the Dashboard:** Double-click or open `dashboard/Head of Retail - Monthly Executive Dashboard.html` in your web browser.

---

## 📈 Interactive Dashboard

The dashboard lets stakeholders slice net sales, defended margin, member spend, and campaign uplift by **fiscal year (`FY2026–FY2027`)**, **fiscal period**, **product category**, **store**, and **campaign audience group**.

🎥 **Walkthrough Recording:** *[TODO: Paste walkthrough video link here]*
