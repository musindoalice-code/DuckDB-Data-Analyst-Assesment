# BrightLearn AI Data Analyst Assessment

![Status](https://shields.io)
![Database](https://shields.io)
![SQL](https://shields.io)
![Dashboard](https://shields.io)

This repository contains my complete solution for the **BrightLearn AI Data Analyst Assessment**. 

The project analyzes synthetic retail data from a **40-store South African pharmacy group** selling front shop, dispensary, beauty, and baby products alongside its **Wellness Club** loyalty program. Using **315,182 sales line items** in `assessment.duckdb`, I built a clean, Databricks-compatible SQL layer (`views.sql`) and an interactive executive dashboard to answer six real-world business questions and reconcile conflicting reports down to the exact rand.

---

## 🎯 What I Set Out to Do
In a retail pharmacy business, numbers easily get tangled between regulated prescription fees, front-shop promotions, loyalty tier changes, and a 4-4-5 fiscal calendar. On top of a clean 8-table "Gold" warehouse, the business was still relying on two undocumented spreadsheets (`product_cost_greg` and `mkt_category_month`) and 12 legacy BI reports.

My goal was to build a **single source of truth**: reusable SQL views that answer leadership's questions accurately while explaining—in plain business terms—why older spreadsheets and legacy reports didn't match.

---

## 💡 What I Discovered & Learned

### Key Discoveries in the Data
* **Marketing's "+180% Campaign Lift" Was Mostly Selection Bias:** Marketing claimed the March 2026 campaign drove over 180% higher spend among recipients. By comparing pre- and post-campaign behavior against a holdout group (Difference-in-Differences), I found that recipients were already higher spenders before the mailer went out. The *true* net uplift was **+R1,693.38 per member** (~R4.10M total)—still a solid win, but very different from Marketing's headline claim.
* **Legacy Report R01 Inflated Sales by Counting Returns Twice:** R01's owner believed their March 2026 figure was right and the Gold number was wrong. Digging into the logic revealed that R01 summed absolute till activity (`ABS(gross_amount)`), turning **6,422 customer returns (-R4.68M)** into positive sales, while also mixing up calendar dates, discounts, and dispensing fees.
* **The "100% Profit Margin" Trap:** Because `product_cost_greg` was maintained manually in Merchandise, thousands of SKUs—including **R18.90M in Beauty** and **R17.69M in Dispensary** sales—had missing unit costs (`NULL`). Treating missing costs as `R0` would have artificially inflated gross margins.
* **Loyalty Tier History Double-Counting:** Because Wellness Club tiers are reviewed every 1 January and 1 July (closing old rows and opening new ones in `dim_customer`), querying the customer table without filtering on `is_current_tier = TRUE` inflates the active member count.

### What I Learned
* **Reconciliation Earns Trust:** Stakeholders rarely abandon a familiar report just because a data analyst says it's wrong. Walking an owner line-by-line through the exact rand differences (dates, discounts, dispensing fees, and returns) to achieve a **R0.00 residual variance** is what turns skepticism into adoption.
* **Domain Rules Drive SQL Logic:** Understanding South African pharmacy rules—like regulated Single Exit Prices (`list_price`), dispensing fee bands on scripts, and 4-4-5 fiscal periods starting on the Monday of the week holding 1 March—was essential to writing accurate queries.
* **Statistical Power Protects Budgets:** Running sample size math before scaling a campaign prevents teams from running underpowered tests that can't reliably detect realistic changes.

---

## 🗂️ Understanding the Dataset (`assessment.duckdb`)

The database contains **8 Gold-layer tables** and **2 unverified business files** passed down without documentation:

| Table | Layer | Grain & Business Notes |
| :--- | :---: | :--- |
| `fact_sales_line` | Gold | One product line per transaction (`315,182` rows). `customer_key` is `NULL` for walk-in trade. `net_amount = gross_amount - discount_amount + dispensing_fee`. |
| `fact_campaign_audience` | Gold | One member selected for a campaign; `audience_group` tracks treatment vs. holdout. |
| `dim_customer` | Gold | One row per member per tier version (SCD Type 2), bounded by `tier_valid_from` and `tier_valid_to`. |
| `dim_product` | Gold | Product catalog; `is_script` flags regulated prescription medicine (`list_price` = Single Exit Price). |
| `dim_store` | Gold | The 40 retail pharmacy locations across South Africa. |
| `dim_date` | Gold | Maps calendar dates to the **4-4-5 fiscal calendar** (starts Monday of the week holding 1 March). |
| `legacy_reports` | Gold | Metadata, owner definitions, and 90-day view counts for the 12 legacy BI reports (`R01`–`R12`). |
| `legacy_report_figures` | Gold | The last published figures from each legacy report. |
| `product_cost_greg` | *Non-Gold* | Manual unit cost sheet kept by Merchandise—the only cost data available, with gaps across several SKUs. |
| `mkt_category_month` | *Non-Gold* | Marketing's own monthly sales summary by category (uses calendar months and excludes key adjustments). |

---

## 📊 Executive Answers & Key Findings

1. **Fiscal Category Performance (Head of Retail — Q1):** Built period-by-period net sales views across all 6 categories for `FY2026` and `FY2027` to date using the 4-4-5 fiscal calendar (`vw_q1_net_sales_by_category`).
2. **Wellness Club Member Value (Wellness Club Manager — Q2):** Filtering on `is_current_tier = TRUE`, there are **6,240 active members**, of whom **6,230** shopped in the trailing 12 months—generating **R142,524,460.32** in net sales (**R22,840.46** per member; **R22,877.97** per active shopper).
3. **18-Month Growth Drivers (Merchandise Director — Q3):** Decomposed 18-month net sales growth by category and store into **price vs. volume** effects (`vw_q3_growth_price_vs_volume`), comparing the first 9 months against the most recent 9 months.
4. **Category Profitability & Marketing Reconciliation (Head of Retail — Q4):** Separated defended gross profit (where unit cost is known) from uncosted SKU sales so numbers can be backed up in an audit. **Beauty** leads defended gross margin at **R23.67M** (with R18.90M in uncosted sales), followed by **Front Shop** (R19.07M), **Baby** (R13.52M), **Dispensary** (R11.96M), **Pharmacy OTC** (R9.10M), and **Wellness Food** (R3.13M). Accounted for every rand of variance against `mkt_category_month` and recommended reporting strictly from the Gold layer.
5. **March 2026 Campaign & Holdout Sizing (Marketing — Q5):** Across 2,422 treatment vs. 1,054 holdout members in `WC-2026-03`, average 12-week spend rose **+R1,951.66** in treatment vs. **+R258.29** in holdout—a **net Difference-in-Differences uplift of +R1,693.38 per member** (~R4.10M total incremental net sales). While positive, the evidence does not support Marketing's inflated +180% claim. To detect a **5% uplift** (`R419.83` above the `R8,396.68` holdout baseline, SD `R9,189.08`) at **80% statistical power** ($\alpha = 0.05$), the next campaign requires **7,512 holdout members per group**.
6. **Legacy BI Governance & R01 Reconciliation (Analytics Lead — Q6):** Seven of the 12 legacy reports conflict with Gold definitions (`R01, R03, R05, R07, R08, R09, R11`). Recommended retiring **R09** (0 views in 90 days), **R10** (4 views; redundant subset of R05), and **R07** (one-off biased campaign report) first. Reconciled **R01 (March 2026)** to **Gold (FY2027 Period 1: `2026-02-23` to `2026-03-22`)** down to **R0.00 residual variance** across all 6 categories by bridging:
   * Calendar March dates vs. 4-4-5 fiscal period cutoffs
   * Gross till sales vs. net sales after discounts
   * Exclusion of regulated pharmacy dispensing fees
   * R01 counting returns positively as till volume (`ABS(gross_amount)`)

---

## 🚀 Recommendations & Assumptions

### Evidence-Backed Recommendations
1. **Decommission Conflicting Legacy Reports & Adopt Gold Views:** Immediately retire **R09, R10, and R07**, and migrate stakeholders onto the standardized Gold SQL views so Retail, Finance, and Marketing work off identical fiscal and net-sales rules.
2. **Formalize SKU Cost Governance with Merchandise & Finance:** Replace the manual `product_cost_greg` spreadsheet with an automated supplier cost feed to close the cost gap in Beauty (R18.90M uncosted) and Dispensary (R17.69M uncosted).
3. **Enforce Holdout Sizing & Cost Tracking on Campaigns:** Require **7,512 members per arm** (treatment and holdout) when testing for a 5% spend lift, and capture direct campaign execution costs (SMS/print spend) so Marketing can measure true net ROI rather than top-line revenue alone.

### Key Assumptions & Who to Ask
* **Missing SKU Costs (`product_cost_greg`):** Assumed `NULL` cost rows represent missing data rather than zero-cost items, reporting them separately as "uncosted net sales." *Ask:* **Merchandise & Finance** for complete historical supplier cost schedules.
* **Walk-In Transactions (`customer_key IS NULL`):** Assumed unlinked sales represent non-member walk-in trade rather than system errors. *Ask:* **POS Operations / Data Engineering** to confirm loyalty card scan capture rates at the till.
* **Campaign Execution Spend:** Assumed incremental net sales represent gross top-line lift prior to marketing overhead. *Ask:* **Marketing Operations** for mailer/SMS unit costs to calculate net profitability.

---


💻 Step-by-Step Setup & Reproduction Guide

Follow every step below to build the database from scratch, verify the row counts, create the views, and launch the dashboard.

Step 0: Check Prerequisites

Before starting, ensure you have:
• DuckDB CLI (v1.1 or later) installed and available in your terminal.
• Any modern web browser (Chrome, Edge, Safari, Firefox) to view the HTML dashboard.
• [TODO: Add your dashboard tool and version if applicable, e.g., Power BI Desktop v2.138+ / Tableau Desktop 2024.3]

Step 1: Clone the Repository & Extract Data

1. Clone or download this repository to your local machine and open your terminal in the project's root folder.
2. Unzip the supplied assessment data files into a folder named Files/ inside the root directory (so that load_data.sql can locate the source files).

Step 2: Import the Raw Data & Build assessment.duckdb

Run the load script to create the DuckDB database and populate all 10 tables:
• On macOS / Linux:
  bash duckdb assessment.duckdb < load_data.sql   
• On Windows (PowerShell):
  powershell duckdb assessment.duckdb -c ".read load_data.sql"   

Step 3: Verify the Data Load

Confirm that all sales records imported properly without missing rows:
• On macOS / Linux:
  bash duckdb assessment.duckdb -c "SELECT COUNT(*) AS row_count FROM fact_sales_line;"   
• On Windows (PowerShell):
  powershell duckdb assessment.duckdb -c "SELECT COUNT(*) AS row_count FROM fact_sales_line;"   
Expected Output: 315182

Step 4: Create the 8 Analytical Views

Execute views.sql to build all reporting views (vw_q1 through vw_q6b) inside assessment.duckdb:
• On macOS / Linux:
  bash duckdb assessment.duckdb < views.sql   
• On Windows (PowerShell):
  powershell duckdb assessment.duckdb -c ".read views.sql"   

Step 5: Verify the Views (Optional Quick Check)

Check that all 8 views were created and return data:
bash duckdb assessment.duckdb -c "SELECT table_name FROM information_schema.views ORDER BY table_name;" 

Step 6: Launch the Interactive Dashboard

1. Navigate to the dashboard/ folder in your file explorer.
2. Double-click Head of Retail - Monthly Executive Dashboard.html (or drag it into any web browser) to explore the interactive visuals.

## 📁 Repository Contents & SQL Views

### Files in This Repository

| File / Folder | Description |
| :--- | :--- |

