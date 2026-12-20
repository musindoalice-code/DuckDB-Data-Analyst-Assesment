BrightLearn AI Data Analyst Assessment — Submission \& Audit Trail





1\.** How to Run the Analysis**



• Prerequisites: DuckDB CLI (v1.1+) and a modern web browser (Chrome, Edge, Firefox, or Safari) for the standalone HTML dashboard.

• Database Build \& Verification Steps:

&#x09;1. Unzip the supplied CSV extracts into Files/zip/.

&#x09;2. From inside Files/zip/, build assessment.duckdb:

&#x09;	• macOS/Linux: duckdb ../../assessment.duckdb < ../../load\_data.sql

&#x09;	• Windows PowerShell: duckdb ../../assessment.duckdb -c ".read ../../load\_data.sql"

&#x09;3. Verify table load completeness (315,182 expected rows):sql

SELECT COUNT(\*) AS sales\_line\_count FROM fact\_sales\_line;



&#x09;4. Create the eight Databricks-compatible analytical views (vw\_q1 through vw\_q6b):

&#x09;	• macOS/Linux: duckdb ../../assessment.duckdb < ../../views.sql

&#x09;	• Windows PowerShell: duckdb ../../assessment.duckdb -c ".read ../../views.sql"

&#x09;5. Dashboard Launch: Open dashboard/Head of Retail - Monthly Executive Dashboard.html in any web browser.



2\. Certified Recurring Metrics





Metric Name	Grain	Formula	Population \& Rules	Time Basis	Source Tables	Known Limitations

**Net Sales (net\_sales)**

&#x09;Sales line item (sales\_line\_key)	SUM(net\_amount) where net\_amount = gross\_amount - discount\_amount + dispensing\_fee	All 315,182 lines (308,760 sales + 6,422 signed returns netted); includes walk-in and member trade.	4-4-5 Fiscal Period (fiscal\_year, fiscal\_period) or Calendar Month (year, month).	fact\_sales\_line, dim\_date, dim\_product, dim\_store	Walk-in transactions have NULL customer\_key and are excluded from member-level metrics.

**Active Wellness Club Members**

&#x09;Customer (customer\_key)	COUNT(DISTINCT customer\_key)	Current loyalty records filtered on is\_current\_tier = TRUE.	Point-in-time current snapshot.	dim\_customer	Historical tier membership counts require interval joins on tier\_valid\_from / tier\_valid\_to.

**Annual Spend per Member**

&#x09;Customer (customer\_key)	SUM(net\_amount) / COUNT(DISTINCT customer\_key)	Current members (is\_current\_tier = TRUE); walk-in (NULL customer\_key) sales excluded.	Trailing 365 days ending on latest transaction date in fact\_sales\_line.	dim\_customer, fact\_sales\_line, dim\_date	Members with zero purchases in the 12-month window (10 of 6,240) are retained in the population denominator.

**Defended Gross Margin**

&#x09;Product / Category (category)	SUM(net\_amount - (quantity \* cost\_price))	Restricted to sales lines whose product\_key has a non-null cost\_price in product\_cost\_greg.	Full 18-month trading history (2025-01-01 to 2026-06-30).	fact\_sales\_line, dim\_product, product\_cost\_greg	Excludes uncosted SKUs (cost\_price IS NULL) so missing costs are never overstated as 100% margin.

**Campaign Incremental Uplift (DiD)**

&#x09;Member (customer\_key)	AVG(post\_12w - pre\_12w)\_treatment - AVG(post\_12w - pre\_12w)\_holdout	All assigned members in fact\_campaign\_audience (campaign\_id = 'WC-2026-03'), including zero-spend members.	12 weeks pre-send (2025-12-08 to 2026-03-01) vs. 12 weeks post-send (2026-03-02 to 2026-05-24).	fact\_campaign\_audience, fact\_sales\_line, dim\_date	Does not deduct direct campaign print/mailing costs or promotional discount funding.





**3\. Answers to Questions 1–6**





**Q1. Net Sales by Category — FY2026 \& FY2027 to Date (vw\_q1\_net\_sales\_by\_category)**



• Result: Across FY2026 (Periods 1–12) and FY2027 periods to date (102 category-period rows), fiscal net sales total R199,663,290.91, led by Beauty (R55,063,003.67) and Dispensary (R51,590,433.77), followed by Front shop (R37,948,569.52), Baby (R29,107,241.38), Pharmacy OTC (R19,398,675.91), and Wellness food (R6,555,366.66). The earliest 30,880 rows (2025-01-01 to 2025-02-23, net sales R20,585,284.89) belong to fiscal year 2025 and fall outside the FY2026–FY2027 reporting window; the full 18-month history, as bridged in vw_q4, totals R220,248,575.80.

• Checks Run: Verified row grain (fiscal\_year, fiscal\_period, category), confirmed zero NULL product/date keys, and reconciled period totals directly to fact\_sales\_line.



**Q2. Wellness Club Membership \& Annual Spend (vw\_q2\_wellness\_club\_annual\_spend)**



• Result:

&#x09;• Total Current Wellness Club Members (is\_current\_tier = TRUE): 6,240

&#x09;• Active Shopping Members (Trailing 12 Months): 6,230 (99.84% active rate)

&#x09;• Total Member Net Sales (Trailing 12 Months): R142,524,460.32

&#x09;• Average Annual Spend — All Current Members: R22,840.46

&#x09;• Average Annual Spend — Active Shoppers Only: R22,877.97



**Q3. 18-Month Net Sales Growth by Category \& Store — Price vs. Volume (vw\_q3\_growth\_price\_vs\_volume)**



• Result: Comparing the second 9-month window against the first 9-month window (273-day halves), Beauty is the primary growth driver across the network (occupying 7 of the top 10 category-store growth positions), led by Western Park 026 (+R882,596.56 total growth: +R509,136.83 volume growth and +R373,459.73 price/mix growth). Conversely, Dispensary growth at Western Park 026 (+R249,106.42) was purely volume-driven (+R359,811.14 volume gain offsetting -R110,704.72 lower average realized price per unit).



**Q4. Category Earnings \& Marketing Summary Reconciliation (vw\_q4\_category\_earnings\_reconciliation)**



• Which Categories Earn the Most \& How Much Is Defensible: Beauty leads defended gross margin at R22,215,420.88, followed by Front shop (R17,429,220.86), Baby (R12,659,248.16), Dispensary (R10,801,065.17), Pharmacy OTC (R8,462,371.07), and Wellness food (R2,977,151.09)—totaling R74,544,477.23 in defended gross margin. Because R65,520,736.72 of net sales belongs to SKUs with NULL unit costs in product\_cost\_greg, only the margin on costed SKUs can be defended.

• Which Figure to Report: Report the Gold Layer (fact\_sales\_line + deduplicated product\_cost\_greg). Marketing's summary (mkt\_category\_month) understates Gold net sales in every single category by -R18,473,229.28 in aggregate (R201,775,346.52 vs. R220,248,575.80), ignores product costs, and uses unstandardized month labels (Sept-25).



Category	Gold Net Sales	Mkt Reported Sales	Variance (Mkt − Gold)	Known COGS	Defended Gross Margin	Net Sales Missing Cost

Beauty

&#x09;R60,488,453.74	R55,333,128.36	-R5,155,325.38	R19,369,688.92	R22,215,420.88	R18,903,343.94

Front shop

&#x09;R42,199,465.03	R38,696,004.09	-R3,503,460.94	R14,543,233.77	R17,429,220.86	R10,227,010.40

Baby

&#x09;R32,000,163.19	R29,194,527.62	-R2,805,635.57	R8,963,010.58	R12,659,248.16	R10,377,904.45

Dispensary

&#x09;R56,962,789.22	R52,414,298.12	-R4,548,491.10	R28,466,744.45	R10,801,065.17	R17,694,979.60

Pharmacy OTC

&#x09;R21,461,522.82	R19,639,826.63	-R1,821,696.19	R6,543,514.63	R8,462,371.07	R6,455,637.12

Wellness food

&#x09;R7,136,181.80	R6,497,561.70	-R638,620.10	R2,297,169.50	R2,977,151.09	R1,861,861.21





**Q5. March 2026 Wellness Club Activation (WC-2026-03) \& Holdout Sizing (vw\_q5a \& vw\_q5b)**



• Campaign Value \& Assessment of "180%+ Uplift" Claim: Marketing's claim is inflated by baseline selection bias. Using Difference-in-Differences across 2,422 treatment members (+R1,951.66 pre-to-post change) vs. 1,054 holdout members (+R258.29 organic trend), the true causal uplift is +R1,693.38 per member, generating R4,101,366.36 in verified incremental net sales. Scaling up is supported provided promotional discount and mailing costs remain below the gross margin earned on that R4.10M lift.

• Holdout Sample Size for 5% Uplift: At α = 0.05 (two-tailed, Z = 1.96) and 80% power (Z = 0.84) against the holdout baseline (μ = R8,396.68, σ = R9,189.08, 5% MDE = R419.83), detecting a 5% uplift requires 7,512 members per group. Because the total active club is 6,240 members, a single campaign must either target a larger MDE (8%–10%) or pool across multiple waves.



**Q6. Legacy Reports Audit \& Line-by-Line R1 Reconciliation (vw\_q6a \& vw\_q6b)**



• Three Reports to Retire First: R9 (Baby Range Performance — 0 views in 90 days), R10 (Front Shop Promo Tracker — 4 views; redundant subset of R5), and R7 (Wellness Club Campaign Uplift — once-off report with selection bias).

• Conflicting Definitions (7 of 12): R1, R3, R5, R7, R8, R9, and R11 conflict with Gold definitions (calendar month vs. 4-4-5 fiscal period, un-deduplicated SCD Type 2 customer counts in R3, or gross/return rules in R1).

• R1 (March 2026) vs. Gold (FY2027 Period 1) Line-by-Line Explanation: Reconciles to R0.00 residual variance across every category via four business rules: (1) calendar March (31 days) vs. FY27 Period 1 (2026-02-23 to 2026-03-22, 28 days), (2) gross till sales vs. net sales after discounts, (3) exclusion of dispensing fees in R1, and (4) R1 flipping returns (gross\_amount < 0) into positive till activity.



Category	Gold FY27 P1 Net Sales	Step 1: Calendar vs. Fiscal Cutoff	Step 2: Add Back Discounts	Step 3: Remove Dispensing Fees	Step 4: Flip Returns to Positive	R1 Reported (Mar 2026)	Unexplained Residual

Beauty

&#x09;R3,461,628.11	+R464,555.97	+R516,547.64	R0.00	+R160,006.16	R4,602,737.88	R0.00

Front shop

&#x09;R2,246,114.62	+R272,426.70	+R132,827.25	R0.00	+R126,251.76	R2,777,620.33	R0.00

Dispensary

&#x09;R3,051,725.04	+R260,917.15	R0.00	-R757,127.57	+R91,458.42	R2,646,973.04	R0.00

| Baby | R1,864,583.38 | +R244,774.57 | +R55,604.87 | R0.00 | +R84,042.18 | R2,249,005.00 | R0.00 |

| Pharmacy OTC | R1,190,716.23 | +R149,715.50 | +R29,562.84 | R0.00 | +R43,668.68 | R1,413,663.25 | R0.00 |

| Wellness food | R410,809.61 | +R31,170.76 | +R34,933.90 | R0.00 | +R15,633.72 | R492,547.99 | R0.00 |





**4\. Assumptions and Judgment Calls**



1\. Deduplicating product\_cost\_greg (621 rows → 575 distinct SKUs): Applied ROW\_NUMBER() OVER (PARTITION BY product\_key ORDER BY as\_of DESC NULLS LAST) = 1 so updated SKU costs (e.g., P00056) select the latest effective cost without fanning out sales lines.

2\. SCD Type 2 Customer Filtering: Filtered dim\_customer on is\_current\_tier = TRUE for Q2 active membership (6,240 members) to prevent multi-version row inflation.

3\. Returns Preservation: Retained all 6,422 negative return rows (-R4,682,443 net) in fact\_sales\_line so net revenue reflects true post-return performance.

4\. Equal 9-Month Growth Split (Q3): Partitioned the 18-month history into two equal 273-day halves so seasonal and period-length distortions are minimized when separating volume vs. price effects.



**5\. Reconciliation and Unresolved Issues**



• Missing SKU Costs (R65.52M uncosted net sales in product\_cost\_greg): Requires Merchandise \& Finance to supply missing cost\_price records and confirm whether vendor-funded discounts rebate directly into gross margin.

• Marketing Summary Gap (-R18.47M variance in mkt\_category\_month): Requires Marketing Operations to confirm why their monthly extract omits \~8.4% of Gold net sales across all 18 months (and standardize Sept-25 formatting).

• Campaign Execution Costs: fact\_campaign\_audience tracks audience assignment and sales lift (+R4.10M) but lacks direct print/SMS/discount cost data; Marketing Finance must supply campaign spend to compute net ROI.



**6\. Recommendations**



1\. Retire R9, R10, and R7 Immediately \& Standardize on Gold Views: Decommission R9, R10, and R7, and migrate R1/R8 stakeholders to vw\_q1\_net\_sales\_by\_category on the 4-4-5 fiscal calendar. Measurement: Zero legacy query runs after 30 days and 100% alignment between Finance and Merchandise monthly packs.

2\. Automate Supplier Cost Ingestion into Gold: Replace manual product\_cost\_greg spreadsheets with an automated ERP cost feed carrying mandatory effective\_from dates. Measurement: Reduce uncosted net sales from R65.52M (29.7% of revenue) to <1%.

3\. Enforce Randomized Holdouts \& Realistic MDE Targets for Loyalty Campaigns: Require a pre-registered randomized control group on all Wellness Club campaigns and size holdouts for an 8%–10% MDE (or multi-wave pooling) given the 6,240-member ceiling. Measurement: Verified positive net margin uplift (incremental gross margin minus campaign cost) within 12 weeks post-send.





7\. Dashboard and Recording



• Dashboard Access: Open dashboard/Head of Retail - Monthly Executive Dashboard.html in any modern web browser (self-contained executive dashboard powered by the verified vw\_q1–vw\_q6b view outputs, featuring interactive period/category filters and KPI cards).

**• Walkthrough Recording Link: \[TODO: Paste your \~3-minute screen recording link here before final upload]**

