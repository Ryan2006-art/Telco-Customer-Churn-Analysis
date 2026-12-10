# Telco-Customer-Churn-Analysis

# Telco Customer Churn Analysis & Retention Strategy

## Project Overview

An end-to-end customer retention and revenue-at-risk analysis of 7,043 telecom customers using SQL, Python, Excel, and Power BI DAX. The objective was to identify primary churn drivers, quantify lost Monthly Recurring Revenue (MRR), build an offline interactive retention dashboard, and formulate prioritized retention strategies.

## Tools & Skills Demonstrated

• SQL (MySQL / SQLite): Common Table Expressions (CTEs), conditional cohort grouping (CASE WHEN), multi-dimensional aggregations, and window functions (DENSE_RANK() OVER(...)).
• Python (pandas, openpyxl, matplotlib): Data auditing, type casting, automated Excel workbook generation, and executive visual reporting.
• Interactive Dashboard (HTML/JS): Offline browser-based retention dashboard with dynamic filters for Contract Type, Payment Method, Internet Service, and Tenure Cohort.
• Power BI (DAX): Custom measures for dynamic Churn Rate % and Churned Monthly Revenue.

# Key Findings

1. Overall Churn & Revenue Impact: Out of 7,043 customers, 1,869 churned (26.54%), resulting in $139,130.85 in lost Monthly Recurring Revenue (30.50% of the total $456,116.60 MRR). Churned customers paid $13.17 more per month on average than retained customers ($74.44 vs. $61.27).
2. The First-Year Drop-Off: Customers in their first 0–12 months churned at 47.44% ($89,936.70 lost MRR), compared to just 9.51% among customers with 49+ months of tenure.
3. High-Risk Contract & Billing Combinations: Month-to-month contracts had a 42.71% churn rate ($120,847.10 lost MRR), and pairing Month-to-month billing with Electronic check payments pushed churn to 53.73% ($77,315.60 lost MRR).
4. Service & Add-On Gaps: Fiber optic users churned at 41.89% ($114,300.05 lost MRR). Among internet subscribers, customers without Online Security (41.77% churn) or Tech Support (41.64% churn) left at nearly triple the rate of customers who had those add-ons (~15%).

# Prioritized Retention Recommendations

1. Convert Month-to-Month & Electronic Check Users ($120.8k MRR exposure): Offer targeted 1-year contract upgrade incentives and auto-pay discounts during months 1–6.
2. Audit Fiber Optic Onboarding & Pricing ($114.3k MRR exposure): Investigate early-tenure service quality and bundle free 90-day Tech Support / Online Security trials for new Fiber subscribers.
3. Launch a First-90-Day Onboarding Program ($89.9k MRR exposure in 0–12m cohort): Proactive check-ins at days 15, 45, and 75 to build product adoption before early cancellation.

# Repository Files

• queries.sql — Complete SQL queries (CTEs, CASE WHEN, window functions) answering all business questions.
• telco_churn_dashboard.html — Standalone interactive retention dashboard.
• telco_churn_report.pdf — Executive PDF report with charts, tables, and prioritized strategies.
• telco_churn_cleaned.xlsx — Audited multi-tab Excel workbook (Raw_Data, Cleaned_Data, Summary_KPIs, Analysis_Tables, Cleaning_Log).

