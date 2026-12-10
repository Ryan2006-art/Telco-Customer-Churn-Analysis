-- Q1. Overall customer churn
SELECT COUNT(*) AS customers,
       SUM(CASE WHEN Churn = 'No' THEN 1 ELSE 0 END) AS retained,
       SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
       ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS churn_pct
FROM telco_customers;

-- Q2. Churn and churned monthly charges by customer segment
WITH segments AS (
    SELECT 'Tenure' AS dimension,
           CASE WHEN tenure <= 12 THEN '0–12 Months'
                WHEN tenure <= 24 THEN '13–24 Months'
                WHEN tenure <= 48 THEN '25–48 Months'
                ELSE '49+ Months' END AS segment,
           Churn, MonthlyCharges
    FROM telco_customers
    UNION ALL SELECT 'Internet Service', InternetService, Churn, MonthlyCharges FROM telco_customers
    UNION ALL SELECT 'Tech Support', TechSupport, Churn, MonthlyCharges FROM telco_customers
    UNION ALL SELECT 'Online Security', OnlineSecurity, Churn, MonthlyCharges FROM telco_customers
    UNION ALL SELECT 'Senior Citizen', CASE WHEN SeniorCitizen = 1 THEN 'Yes' ELSE 'No' END,
                     Churn, MonthlyCharges FROM telco_customers
)
SELECT dimension, segment, COUNT(*) AS customers,
       SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
       ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS churn_pct,
       ROUND(SUM(CASE WHEN Churn = 'Yes' THEN MonthlyCharges ELSE 0 END), 2) AS churned_mrr
FROM segments
GROUP BY dimension, segment
ORDER BY dimension, churn_pct DESC, segment;

-- Q3. Contract and payment breakdowns, with combination risk ranks
WITH segments AS (
    SELECT 'Contract' AS dimension, Contract AS contract_type,
           'All' AS payment_method, Churn, MonthlyCharges
    FROM telco_customers
    UNION ALL SELECT 'Payment', 'All', PaymentMethod, Churn, MonthlyCharges FROM telco_customers
    UNION ALL SELECT 'Combination', Contract, PaymentMethod, Churn, MonthlyCharges FROM telco_customers
), totals AS (
    SELECT dimension, contract_type, payment_method, COUNT(*) AS customers,
           SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
           ROUND(SUM(CASE WHEN Churn = 'Yes' THEN MonthlyCharges ELSE 0 END), 2) AS churned_mrr
    FROM segments
    GROUP BY dimension, contract_type, payment_method
)
SELECT dimension, contract_type, payment_method, customers, churned,
       ROUND(100.0 * churned / customers, 2) AS churn_pct, churned_mrr,
       CASE WHEN dimension = 'Combination' THEN
           DENSE_RANK() OVER (PARTITION BY dimension ORDER BY 100.0 * churned / customers DESC)
       END AS risk_rank
FROM totals
ORDER BY CASE dimension WHEN 'Contract' THEN 1 WHEN 'Payment' THEN 2 ELSE 3 END,
         churn_pct DESC, contract_type, payment_method;

-- Q4. Monthly recurring charges and churn exposure
WITH revenue AS (
    SELECT SUM(MonthlyCharges) AS total_mrr,
           SUM(CASE WHEN Churn = 'Yes' THEN MonthlyCharges ELSE 0 END) AS churned_mrr,
           AVG(CASE WHEN Churn = 'Yes' THEN MonthlyCharges END) AS avg_churned,
           AVG(CASE WHEN Churn = 'No' THEN MonthlyCharges END) AS avg_retained
    FROM telco_customers
)
SELECT ROUND(total_mrr, 2) AS total_mrr,
       ROUND(churned_mrr, 2) AS churned_mrr,
       ROUND(100.0 * churned_mrr / total_mrr, 2) AS mrr_lost_pct,
       ROUND(avg_churned, 2) AS avg_churned,
       ROUND(avg_retained, 2) AS avg_retained
FROM revenue;
