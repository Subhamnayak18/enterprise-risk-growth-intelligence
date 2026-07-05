/*
Phase 6: Partner Health Analytics Queries
Project: Enterprise Risk & Growth Intelligence Platform
Dialect: Azure SQL / T-SQL

Purpose:
Calculate Partner Health Score and identify at-risk, churned, stable, and champion partners.
*/

/* ============================================================
1. Partner Health Score Calculation
Business question: Which partners are healthy and which need intervention?
Formula:
30% Growth Score + 25% SLA Score + 20% Rating Score + 15% Failure Control Score + 10% Activity Score
============================================================ */
WITH partner_scores AS (
    SELECT
        p.partner_id,
        p.category_focus,
        p.partner_status,
        p.is_churned,
        p.avg_rating,
        p.sla_adherence_rate,
        p.cancellation_rate,
        p.partner_failure_rate,
        p.monthly_order_growth_rate,
        p.inactive_days,
        p.monthly_capacity,
        CAST(
            CASE
                WHEN ((p.monthly_order_growth_rate + 0.35) / 0.90) * 100 < 0 THEN 0
                WHEN ((p.monthly_order_growth_rate + 0.35) / 0.90) * 100 > 100 THEN 100
                ELSE ((p.monthly_order_growth_rate + 0.35) / 0.90) * 100
            END AS DECIMAL(10,2)
        ) AS growth_score,
        CAST(p.sla_adherence_rate * 100 AS DECIMAL(10,2)) AS sla_score,
        CAST((p.avg_rating / 5.0) * 100 AS DECIMAL(10,2)) AS rating_score,
        CAST(
            CASE
                WHEN (1 - (p.partner_failure_rate / 0.18)) * 100 < 0 THEN 0
                WHEN (1 - (p.partner_failure_rate / 0.18)) * 100 > 100 THEN 100
                ELSE (1 - (p.partner_failure_rate / 0.18)) * 100
            END AS DECIMAL(10,2)
        ) AS failure_control_score,
        CAST(
            CASE
                WHEN (1 - (p.inactive_days / 180.0)) * 100 < 0 THEN 0
                WHEN (1 - (p.inactive_days / 180.0)) * 100 > 100 THEN 100
                ELSE (1 - (p.inactive_days / 180.0)) * 100
            END AS DECIMAL(10,2)
        ) AS activity_score
    FROM dbo.partners p
), final_scores AS (
    SELECT
        *,
        CAST(
            0.30 * growth_score
            + 0.25 * sla_score
            + 0.20 * rating_score
            + 0.15 * failure_control_score
            + 0.10 * activity_score
            AS DECIMAL(10,2)
        ) AS partner_health_score
    FROM partner_scores
)
SELECT
    partner_id,
    category_focus,
    partner_status,
    is_churned,
    avg_rating,
    sla_adherence_rate,
    partner_failure_rate,
    monthly_order_growth_rate,
    inactive_days,
    growth_score,
    sla_score,
    rating_score,
    failure_control_score,
    activity_score,
    partner_health_score,
    CASE
        WHEN is_churned = 1 OR partner_health_score < 40 THEN 'Churned'
        WHEN partner_health_score < 60 THEN 'At-risk'
        WHEN partner_health_score < 80 THEN 'Stable'
        ELSE 'Champion'
    END AS partner_segment
FROM final_scores
ORDER BY partner_health_score ASC;
GO

/* ============================================================
2. Partner Segment Summary
Business question: How many partners are champions, stable, at-risk, and churned?
============================================================ */
WITH final_scores AS (
    SELECT
        p.partner_id,
        p.is_churned,
        CAST(
            0.30 * CASE WHEN ((p.monthly_order_growth_rate + 0.35) / 0.90) * 100 < 0 THEN 0 WHEN ((p.monthly_order_growth_rate + 0.35) / 0.90) * 100 > 100 THEN 100 ELSE ((p.monthly_order_growth_rate + 0.35) / 0.90) * 100 END
            + 0.25 * (p.sla_adherence_rate * 100)
            + 0.20 * ((p.avg_rating / 5.0) * 100)
            + 0.15 * CASE WHEN (1 - (p.partner_failure_rate / 0.18)) * 100 < 0 THEN 0 WHEN (1 - (p.partner_failure_rate / 0.18)) * 100 > 100 THEN 100 ELSE (1 - (p.partner_failure_rate / 0.18)) * 100 END
            + 0.10 * CASE WHEN (1 - (p.inactive_days / 180.0)) * 100 < 0 THEN 0 WHEN (1 - (p.inactive_days / 180.0)) * 100 > 100 THEN 100 ELSE (1 - (p.inactive_days / 180.0)) * 100 END
        AS DECIMAL(10,2)) AS partner_health_score
    FROM dbo.partners p
)
SELECT
    CASE
        WHEN is_churned = 1 OR partner_health_score < 40 THEN 'Churned'
        WHEN partner_health_score < 60 THEN 'At-risk'
        WHEN partner_health_score < 80 THEN 'Stable'
        ELSE 'Champion'
    END AS partner_segment,
    COUNT(*) AS partners,
    CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER () AS DECIMAL(10,2)) AS partner_share_pct,
    CAST(AVG(partner_health_score) AS DECIMAL(10,2)) AS avg_health_score
FROM final_scores
GROUP BY CASE
        WHEN is_churned = 1 OR partner_health_score < 40 THEN 'Churned'
        WHEN partner_health_score < 60 THEN 'At-risk'
        WHEN partner_health_score < 80 THEN 'Stable'
        ELSE 'Champion'
    END
ORDER BY avg_health_score DESC;
GO

/* ============================================================
3. At-Risk Partner Intervention List
Business question: Which partners need account manager action and what action should be taken?
============================================================ */
WITH partner_txn AS (
    SELECT
        p.partner_id,
        COUNT(t.transaction_id) AS transactions,
        SUM(t.transaction_value) AS revenue,
        AVG(CAST(t.is_failed AS FLOAT)) AS actual_failure_rate,
        AVG(CAST(r.is_returned AS FLOAT)) AS actual_return_rate
    FROM dbo.partners p
    LEFT JOIN dbo.transactions t ON p.partner_id = t.partner_id
    LEFT JOIN dbo.returns r ON t.transaction_id = r.transaction_id
    GROUP BY p.partner_id
), scores AS (
    SELECT
        p.*,
        pt.transactions,
        pt.revenue,
        pt.actual_failure_rate,
        pt.actual_return_rate,
        CAST(
            0.30 * CASE WHEN ((p.monthly_order_growth_rate + 0.35) / 0.90) * 100 < 0 THEN 0 WHEN ((p.monthly_order_growth_rate + 0.35) / 0.90) * 100 > 100 THEN 100 ELSE ((p.monthly_order_growth_rate + 0.35) / 0.90) * 100 END
            + 0.25 * (p.sla_adherence_rate * 100)
            + 0.20 * ((p.avg_rating / 5.0) * 100)
            + 0.15 * CASE WHEN (1 - (p.partner_failure_rate / 0.18)) * 100 < 0 THEN 0 WHEN (1 - (p.partner_failure_rate / 0.18)) * 100 > 100 THEN 100 ELSE (1 - (p.partner_failure_rate / 0.18)) * 100 END
            + 0.10 * CASE WHEN (1 - (p.inactive_days / 180.0)) * 100 < 0 THEN 0 WHEN (1 - (p.inactive_days / 180.0)) * 100 > 100 THEN 100 ELSE (1 - (p.inactive_days / 180.0)) * 100 END
        AS DECIMAL(10,2)) AS partner_health_score
    FROM dbo.partners p
    JOIN partner_txn pt ON p.partner_id = pt.partner_id
)
SELECT TOP 50
    partner_id,
    category_focus,
    partner_status,
    transactions,
    CAST(revenue AS DECIMAL(18,2)) AS revenue,
    partner_health_score,
    CAST(actual_failure_rate AS DECIMAL(10,4)) AS actual_failure_rate,
    CAST(actual_return_rate AS DECIMAL(10,4)) AS actual_return_rate,
    sla_adherence_rate,
    avg_rating,
    inactive_days,
    CASE
        WHEN is_churned = 1 THEN 'Win-back campaign or replacement planning'
        WHEN inactive_days >= 45 THEN 'Account manager outreach for reactivation'
        WHEN sla_adherence_rate < 0.75 THEN 'SLA improvement plan'
        WHEN avg_rating < 3.7 THEN 'Quality training and rating improvement plan'
        WHEN partner_failure_rate > 0.08 THEN 'Failure root-cause review'
        ELSE 'Monitor closely'
    END AS recommended_action
FROM scores
WHERE is_churned = 1 OR partner_health_score < 60 OR inactive_days >= 45
ORDER BY partner_health_score ASC, revenue DESC;
GO

/* ============================================================
4. Partner Performance Trend
Business question: Which partners are showing recent decline?
============================================================ */
WITH monthly_partner AS (
    SELECT
        t.partner_id,
        DATEFROMPARTS(YEAR(t.transaction_date), MONTH(t.transaction_date), 1) AS month_start,
        COUNT(*) AS transactions,
        SUM(t.transaction_value) AS revenue,
        AVG(CAST(t.is_failed AS FLOAT)) AS failure_rate
    FROM dbo.transactions t
    GROUP BY t.partner_id, DATEFROMPARTS(YEAR(t.transaction_date), MONTH(t.transaction_date), 1)
), trend AS (
    SELECT
        partner_id,
        month_start,
        transactions,
        revenue,
        failure_rate,
        LAG(transactions) OVER (PARTITION BY partner_id ORDER BY month_start) AS previous_month_transactions,
        LAG(revenue) OVER (PARTITION BY partner_id ORDER BY month_start) AS previous_month_revenue
    FROM monthly_partner
)
SELECT TOP 100
    partner_id,
    month_start,
    transactions,
    previous_month_transactions,
    CAST(revenue AS DECIMAL(18,2)) AS revenue,
    CAST(previous_month_revenue AS DECIMAL(18,2)) AS previous_month_revenue,
    CAST(100.0 * (transactions - previous_month_transactions) / NULLIF(previous_month_transactions, 0) AS DECIMAL(10,2)) AS transaction_mom_change_pct,
    CAST(failure_rate AS DECIMAL(10,4)) AS failure_rate
FROM trend
WHERE previous_month_transactions IS NOT NULL
ORDER BY transaction_mom_change_pct ASC;
GO

/* ============================================================
5. Partner Benchmarking by Category
Business question: Who are the best and weakest partners within each category?
============================================================ */
WITH partner_performance AS (
    SELECT
        p.partner_id,
        p.category_focus,
        COUNT(t.transaction_id) AS transactions,
        SUM(t.transaction_value) AS revenue,
        AVG(CAST(t.is_failed AS FLOAT)) AS failure_rate,
        AVG(CAST(r.is_returned AS FLOAT)) AS return_rate,
        p.avg_rating,
        p.sla_adherence_rate
    FROM dbo.partners p
    LEFT JOIN dbo.transactions t ON p.partner_id = t.partner_id
    LEFT JOIN dbo.returns r ON t.transaction_id = r.transaction_id
    GROUP BY p.partner_id, p.category_focus, p.avg_rating, p.sla_adherence_rate
)
SELECT
    *,
    RANK() OVER (PARTITION BY category_focus ORDER BY revenue DESC) AS revenue_rank_in_category,
    RANK() OVER (PARTITION BY category_focus ORDER BY failure_rate ASC) AS failure_rank_in_category,
    RANK() OVER (PARTITION BY category_focus ORDER BY avg_rating DESC) AS rating_rank_in_category
FROM partner_performance
WHERE transactions > 20
ORDER BY category_focus, revenue_rank_in_category;
GO
