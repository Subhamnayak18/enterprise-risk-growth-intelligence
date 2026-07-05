/*
Phase 6: Advanced SQL Analysis Queries
Project: Enterprise Risk & Growth Intelligence Platform
Dialect: Azure SQL / T-SQL

Purpose:
Show interview-level SQL skills: CTEs, joins, window functions, ranking, rolling averages, CASE WHEN, subqueries, cohort analysis, and action queues.
*/

/* ============================================================
1. Customer Repeat Analysis
Business question: How much business comes from repeat customers vs one-time customers?
============================================================ */
WITH customer_orders AS (
    SELECT
        c.customer_id,
        c.customer_segment,
        COUNT(t.transaction_id) AS orders,
        SUM(t.transaction_value) AS revenue,
        AVG(CAST(t.is_failed AS FLOAT)) AS failure_rate,
        AVG(CAST(r.is_returned AS FLOAT)) AS return_rate
    FROM dbo.customers c
    LEFT JOIN dbo.transactions t ON c.customer_id = t.customer_id
    LEFT JOIN dbo.returns r ON t.transaction_id = r.transaction_id
    GROUP BY c.customer_id, c.customer_segment
), customer_type AS (
    SELECT
        *,
        CASE
            WHEN orders = 0 THEN 'No order'
            WHEN orders = 1 THEN 'One-time'
            WHEN orders BETWEEN 2 AND 5 THEN 'Repeat'
            ELSE 'Power repeat'
        END AS repeat_segment
    FROM customer_orders
)
SELECT
    repeat_segment,
    COUNT(*) AS customers,
    CAST(AVG(CAST(orders AS FLOAT)) AS DECIMAL(10,2)) AS avg_orders_per_customer,
    CAST(SUM(revenue) AS DECIMAL(18,2)) AS revenue,
    CAST(AVG(failure_rate) AS DECIMAL(10,4)) AS avg_failure_rate,
    CAST(AVG(return_rate) AS DECIMAL(10,4)) AS avg_return_rate
FROM customer_type
GROUP BY repeat_segment
ORDER BY revenue DESC;
GO

/* ============================================================
2. Customer Cohort Analysis
Business question: How do customer cohorts behave after signup?
============================================================ */
WITH cohort_base AS (
    SELECT
        c.customer_id,
        DATEFROMPARTS(YEAR(c.signup_date), MONTH(c.signup_date), 1) AS signup_month,
        DATEFROMPARTS(YEAR(t.transaction_date), MONTH(t.transaction_date), 1) AS transaction_month,
        DATEDIFF(MONTH, DATEFROMPARTS(YEAR(c.signup_date), MONTH(c.signup_date), 1), DATEFROMPARTS(YEAR(t.transaction_date), MONTH(t.transaction_date), 1)) AS cohort_month,
        t.transaction_id,
        t.transaction_value
    FROM dbo.customers c
    JOIN dbo.transactions t ON c.customer_id = t.customer_id
    WHERE t.transaction_date >= c.signup_date
)
SELECT
    signup_month,
    cohort_month,
    COUNT(DISTINCT customer_id) AS active_customers,
    COUNT(transaction_id) AS transactions,
    CAST(SUM(transaction_value) AS DECIMAL(18,2)) AS revenue,
    CAST(AVG(transaction_value) AS DECIMAL(14,2)) AS avg_order_value
FROM cohort_base
WHERE cohort_month BETWEEN 0 AND 12
GROUP BY signup_month, cohort_month
ORDER BY signup_month, cohort_month;
GO

/* ============================================================
3. High-Risk Transaction Action Queue
Business question: Which transactions should operations prioritize for intervention?
Note: failure_probability_simulated is used here only for synthetic validation/action simulation.
It should not be used as an ML input feature later.
============================================================ */
WITH risk_ranked AS (
    SELECT
        t.transaction_id,
        t.transaction_date,
        t.transaction_value,
        t.failure_probability_simulated,
        t.delivery_sla_days,
        p.payment_method,
        p.is_cod,
        c.customer_segment,
        c.customer_risk_profile,
        pr.category,
        pr.product_risk_score,
        pa.partner_id,
        pa.sla_adherence_rate,
        pa.avg_rating,
        l.city,
        l.region,
        l.logistics_risk_score,
        NTILE(10) OVER (ORDER BY t.failure_probability_simulated DESC) AS risk_decile
    FROM dbo.transactions t
    JOIN dbo.payments p ON t.transaction_id = p.transaction_id
    JOIN dbo.customers c ON t.customer_id = c.customer_id
    JOIN dbo.products pr ON t.product_id = pr.product_id
    JOIN dbo.partners pa ON t.partner_id = pa.partner_id
    JOIN dbo.locations l ON t.location_id = l.location_id
)
SELECT TOP 100
    transaction_id,
    transaction_date,
    CAST(transaction_value AS DECIMAL(14,2)) AS transaction_value,
    CAST(failure_probability_simulated AS DECIMAL(10,5)) AS failure_probability_simulated,
    payment_method,
    customer_segment,
    category,
    partner_id,
    city,
    region,
    risk_decile,
    CASE
        WHEN risk_decile = 1 AND is_cod = 1 AND transaction_value >= 1500 THEN 'Prepaid nudge + confirmation call'
        WHEN risk_decile = 1 AND logistics_risk_score >= 0.35 THEN 'Address verification + better logistics partner'
        WHEN risk_decile <= 2 AND sla_adherence_rate < 0.75 THEN 'Manual review + partner SLA check'
        WHEN risk_decile <= 3 THEN 'Soft risk monitoring'
        ELSE 'Normal processing'
    END AS recommended_action,
    CONCAT(
        CASE WHEN is_cod = 1 THEN 'COD; ' ELSE '' END,
        CASE WHEN transaction_value >= 1500 THEN 'High value; ' ELSE '' END,
        CASE WHEN logistics_risk_score >= 0.35 THEN 'Risky location; ' ELSE '' END,
        CASE WHEN sla_adherence_rate < 0.75 THEN 'Low partner SLA; ' ELSE '' END,
        CASE WHEN product_risk_score >= 0.30 THEN 'Risky product category; ' ELSE '' END
    ) AS risk_drivers
FROM risk_ranked
WHERE risk_decile <= 3
ORDER BY failure_probability_simulated DESC;
GO

/* ============================================================
4. Customers with Above-Average Failure Rate
Business question: Which customers have materially higher risk than platform average?
============================================================ */
WITH platform_avg AS (
    SELECT AVG(CAST(is_failed AS FLOAT)) AS platform_failure_rate
    FROM dbo.transactions
), customer_failure AS (
    SELECT
        c.customer_id,
        c.customer_segment,
        COUNT(t.transaction_id) AS orders,
        AVG(CAST(t.is_failed AS FLOAT)) AS customer_failure_rate,
        SUM(t.transaction_value) AS revenue
    FROM dbo.customers c
    JOIN dbo.transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id, c.customer_segment
)
SELECT TOP 100
    cf.customer_id,
    cf.customer_segment,
    cf.orders,
    CAST(cf.revenue AS DECIMAL(18,2)) AS revenue,
    CAST(cf.customer_failure_rate AS DECIMAL(10,4)) AS customer_failure_rate,
    CAST(pa.platform_failure_rate AS DECIMAL(10,4)) AS platform_failure_rate
FROM customer_failure cf
CROSS JOIN platform_avg pa
WHERE cf.orders >= 5
  AND cf.customer_failure_rate > pa.platform_failure_rate * 2
ORDER BY cf.customer_failure_rate DESC, cf.orders DESC;
GO

/* ============================================================
5. Top Category per City using Window Ranking
Business question: What is the leading category in each city?
============================================================ */
WITH city_category AS (
    SELECT
        l.city,
        l.region,
        pr.category,
        COUNT(*) AS transactions,
        SUM(t.transaction_value) AS revenue
    FROM dbo.transactions t
    JOIN dbo.locations l ON t.location_id = l.location_id
    JOIN dbo.products pr ON t.product_id = pr.product_id
    GROUP BY l.city, l.region, pr.category
), ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY city ORDER BY revenue DESC) AS rn
    FROM city_category
)
SELECT
    city,
    region,
    category AS top_category,
    transactions,
    CAST(revenue AS DECIMAL(18,2)) AS revenue
FROM ranked
WHERE rn = 1
ORDER BY revenue DESC;
GO

/* ============================================================
6. Rolling 7-Day Failure Rate
Business question: Are daily failures suddenly increasing?
============================================================ */
WITH daily AS (
    SELECT
        transaction_date,
        COUNT(*) AS transactions,
        SUM(CAST(is_failed AS INT)) AS failed_transactions,
        AVG(CAST(is_failed AS FLOAT)) AS failure_rate
    FROM dbo.transactions
    GROUP BY transaction_date
)
SELECT
    transaction_date,
    transactions,
    failed_transactions,
    CAST(failure_rate AS DECIMAL(10,4)) AS failure_rate,
    CAST(AVG(failure_rate) OVER (ORDER BY transaction_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS DECIMAL(10,4)) AS rolling_7d_failure_rate
FROM daily
ORDER BY transaction_date;
GO

/* ============================================================
7. Revenue at Risk by Region and Payment Method
Business question: Where should risk intervention be prioritized?
============================================================ */
WITH risk_deciles AS (
    SELECT
        t.transaction_id,
        l.region,
        l.city,
        p.payment_method,
        t.transaction_value,
        NTILE(10) OVER (ORDER BY t.failure_probability_simulated DESC) AS risk_decile
    FROM dbo.transactions t
    JOIN dbo.locations l ON t.location_id = l.location_id
    JOIN dbo.payments p ON t.transaction_id = p.transaction_id
)
SELECT
    region,
    city,
    payment_method,
    COUNT(*) AS high_risk_transactions,
    CAST(SUM(transaction_value) AS DECIMAL(18,2)) AS revenue_at_risk,
    CAST(AVG(transaction_value) AS DECIMAL(14,2)) AS avg_order_value
FROM risk_deciles
WHERE risk_decile <= 2
GROUP BY region, city, payment_method
ORDER BY revenue_at_risk DESC;
GO

/* ============================================================
8. Final Decision Intelligence View
Business question: What action should be taken by transaction, partner, and region?
============================================================ */
WITH transaction_risk AS (
    SELECT
        t.transaction_id,
        t.transaction_date,
        t.partner_id,
        t.location_id,
        t.transaction_value,
        p.payment_method,
        NTILE(10) OVER (ORDER BY t.failure_probability_simulated DESC) AS risk_decile
    FROM dbo.transactions t
    JOIN dbo.payments p ON t.transaction_id = p.transaction_id
), partner_health AS (
    SELECT
        partner_id,
        CAST(
            0.30 * CASE WHEN ((monthly_order_growth_rate + 0.35) / 0.90) * 100 < 0 THEN 0 WHEN ((monthly_order_growth_rate + 0.35) / 0.90) * 100 > 100 THEN 100 ELSE ((monthly_order_growth_rate + 0.35) / 0.90) * 100 END
            + 0.25 * (sla_adherence_rate * 100)
            + 0.20 * ((avg_rating / 5.0) * 100)
            + 0.15 * CASE WHEN (1 - (partner_failure_rate / 0.18)) * 100 < 0 THEN 0 WHEN (1 - (partner_failure_rate / 0.18)) * 100 > 100 THEN 100 ELSE (1 - (partner_failure_rate / 0.18)) * 100 END
            + 0.10 * CASE WHEN (1 - (inactive_days / 180.0)) * 100 < 0 THEN 0 WHEN (1 - (inactive_days / 180.0)) * 100 > 100 THEN 100 ELSE (1 - (inactive_days / 180.0)) * 100 END
        AS DECIMAL(10,2)) AS partner_health_score
    FROM dbo.partners
)
SELECT TOP 200
    tr.transaction_id,
    tr.transaction_date,
    CAST(tr.transaction_value AS DECIMAL(14,2)) AS transaction_value,
    tr.payment_method,
    l.city,
    l.region,
    ph.partner_health_score,
    tr.risk_decile,
    CASE
        WHEN tr.risk_decile <= 2 AND tr.payment_method = 'COD' THEN 'Transaction intervention: prepaid nudge / confirmation call'
        WHEN ph.partner_health_score < 60 THEN 'Partner intervention: account manager outreach'
        WHEN l.expansion_potential_score >= 0.90 THEN 'Growth intervention: regional expansion planning'
        ELSE 'Monitor'
    END AS decision_recommendation
FROM transaction_risk tr
JOIN partner_health ph ON tr.partner_id = ph.partner_id
JOIN dbo.locations l ON tr.location_id = l.location_id
WHERE tr.risk_decile <= 3 OR ph.partner_health_score < 60 OR l.expansion_potential_score >= 0.90
ORDER BY tr.risk_decile ASC, tr.transaction_value DESC;
GO
