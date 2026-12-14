# Retail and Wellness Club Analytics

## Project Overview

This project looks at the sales and customer performance of a retail pharmacy business operating across South Africa.

The main purpose of the assessment was to use the available business data to answer questions that would normally come from retail management. These included sales performance, customer spending, category performance, campaign effectiveness and the reliability of existing management reports.

I used SQL to explore the data, investigate the relationships between tables and create views for the different business questions. I also worked on presenting the results in a management dashboard.

## Business Questions

The analysis was structured around six main areas:

1. **Sales performance:** Net sales by product category and fiscal period for FY2026 and FY2027.
2. **Wellness Club:** Membership numbers and annual member spending.
3. **Sales growth:** Changes in sales by category and store, including the contribution of price and sales volume.
4. **Category performance:** Understanding category earnings and reconciling Marketing's figures with the gold data.
5. **Campaign analysis:** Evaluating the March 2026 Wellness Club campaign and assessing the evidence for future campaigns.
6. **Reporting review:** Reviewing the existing reports, identifying conflicting definitions and reconciling the R01 report.

## Tools and Technologies

- SQL – data analysis and creation of analytical views.
- DuckDB – database storage and querying.
- Rill – management dashboard development.
- GitHub – project documentation and version control.

## Project Files

| File | Purpose |
|---|---|
| `assessment.duckdb` | Database containing the assessment data. |
| `views.sql` | SQL views used to answer the business questions. |
| `SUBMISSION.md` | Instructions, metric definitions, assumptions and decisions. |
| `dashboard/` | Dashboard configuration and related files. |

## Approach

I started by examining the available tables and understanding what each one represented. I then used SQL to investigate the data and prepare the calculations required for each business question.

One area that required particular attention was the distinction between calendar reporting and the 4-4-5 fiscal calendar. I also had to consider how customer tier history, prescription sales, discounts and campaign audience groups affected the calculations.

The dashboard was designed to bring the main management questions together in one place.

## Key Findings

*Complete this section using your own verified results.*

- Sales performance: [Insert your finding and supporting figure.]
- Customer performance: [Insert your finding.]
- Category performance: [Insert your finding.]
- Campaign effectiveness: [Insert your finding and limitations.]
- Reporting differences: [Insert your R01 reconciliation finding.]

## Assumptions and Limitations

The analysis uses the definitions and information provided with the assessment data.

Where the available data does not fully establish a business definition, I have documented the assumption made and the additional clarification required.

I have also identified calculations that need further validation before they can be treated as certified management measures.

## Management Recommendations

*Add two or three recommendations supported by your analysis.*

1. [Recommendation, evidence and business reason.]
2. [Recommendation, evidence and business reason.]
3. [Recommendation, evidence and business reason.]

## How to Run the Project

1. Install DuckDB.
2. Place the assessment database in the project folder.
3. Open the database.
4. Run `views.sql` from beginning to end.
5. Check that the views return the expected results.
6. Open the dashboard using the documented setup instructions.

## What I Learned

This assessment gave me an opportunity to work through business questions using SQL rather than looking at the data only from a technical perspective.

It also highlighted the importance of checking metric definitions, understanding the underlying data and making sure that figures presented to management can be explained and traced back to their source.

The work helped me develop my understanding of how data analysis supports retail reporting and business decisions.
