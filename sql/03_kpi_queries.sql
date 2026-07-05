/*
Phase 6: KPI Analytics Queries
Project: Enterprise Risk & Growth Intelligence Platform
Dialect: Azure SQL / T-SQL

Purpose:
Answer leadership-level KPI questions using transactions, payments, returns, partners, products, and locations.
*/

/* ============================================================
1. Executive KPI Summary
Business question: What is the overall business health?
============================================================ */
SELECT
    COUNT(DISTINCT t.transaction_id) AS total_transactions,
    CAST(SUM(t.transaction_value) AS DECIMAL(18,2)) AS total_transaction_value,
    CAST(AVG(t.transaction_value) AS DECIMAL(14,2)) AS average_order_value,
    CAST(AVG(CAST(t.is_failed AS FLOAT)) AS DECIMAL(10,4)) AS failure_rate,
    CAST(AVG(CAST(p.is_cod AS FLOAT)) AS DECIMAL(10,4)) AS cod_share,
    CAST(SUM(CASE WHEN r.is_returned = 1 THEN 1 ELSE 0 END) * 1.0 /
         NULLIF(SUM(CASE WHEN t.is_failed = 0 THEN 1 ELSE 0 END), 0) AS DECIMAL(10,4)) AS return_rate_among_delivered,
    CAST(SUM(CASE WHEN t.is_failed = 1 THEN t.transaction_value ELSE 0 END) AS DECIMAL(18,2)) AS failed_transaction_value,
    CAST(SUM(CASE WHEN r.is_returned = 1 THEN r.refund_amount ELSE 0 END) AS DECIMAL(18,2)) AS refund_loss,
    CAST(SUM(CASE WHEN r.is_returned = 1 THEN r.reverse_logistics_cost ELSE 0 END) AS DECIMAL(18,2)) AS reverse_logistics_cost
FROM dbo.transactions t
JOIN dbo.payments p ON t.transaction_id = p.transaction_id
JOIN dbo.returns r ON t.transaction_id = r.transaction_id;
GO

/* ============================================================
2. Monthly KPI Trend
Business question: Are revenue, failures, COD share, and returns improving or worsening over time?
============================================================ */
WITH monthly AS (
    SELECT
        DATEFROMPARTS(YEAR(t.transaction_date), MONTH(t.transaction_date), 1) AS month_start,
        COUNT(*) AS transactions,
        SUM(t.transaction_value) AS revenue,
        AVG(CAST(t.is_failed AS FLOAT)) AS failure_rate,
        AVG(CAST(p.is_cod AS FLOAT)) AS cod_share,
        AVG(CAST(r.is_returned AS FLOAT)) AS return_rate,
        SUM(CASE WHEN t.is_failed = 1 THEN t.transaction_value ELSE 0 END) AS failed_value
    FROM dbo.transactions t
    JOIN dbo.payments p ON t.transaction_id = p.transaction_id
    JOIN dbo.returns r ON t.transaction_id = r.transaction_id
    GROUP BY DATEFROMPARTS(YEAR(t.transaction_date), MONTH(t.transaction_date), 1)
)
SELECT
    month_start,
    transactions,
    CAST(revenue AS DECIMAL(18,2)) AS revenue,
    CAST(failure_rate AS DECIMAL(10,4)) AS failure_rate,
    CAST(cod_share AS DECIMAL(10,4)) AS cod_share,
    CAST(return_rate AS DECIMAL(10,4)) AS return_rate,
    CAST(failed_value AS DECIMAL(18,2)) AS failed_value,
    CAST(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month_start)) /
         NULLIF(LAG(revenue) OVER (ORDER BY month_start), 0) AS DECIMAL(10,2)) AS revenue_mom_growth_pct,
    CAST(AVG(failure_rate) OVER (ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS DECIMAL(10,4)) AS rolling_3m_failure_rate
FROM monthly
ORDER BY month_start;
GO

/* ============================================================
3. Payment Method Risk Summary
Business question: Which payment methods create the most operational risk?
============================================================ */
SELECT
    p.payment_method,
    COUNT(*) AS transactions,
    CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER () AS DECIMAL(10,2)) AS transaction_share_pct,
    CAST(SUM(t.transaction_value) AS DECIMAL(18,2)) AS revenue,
    CAST(AVG(t.transaction_value) AS DECIMAL(14,2)) AS avg_order_value,
    CAST(AVG(CAST(t.is_failed AS FLOAT)) AS DECIMAL(10,4)) AS failure_rate,
    CAST(AVG(CAST(r.is_returned AS FLOAT)) AS DECIMAL(10,4)) AS return_rate,
    CAST(SUM(CASE WHEN t.is_failed = 1 THEN t.transaction_value ELSE 0 END) AS DECIMAL(18,2)) AS failed_value
FROM dbo.transactions t
JOIN dbo.payments p ON t.transaction_id = p.transaction_id
JOIN dbo.returns r ON t.transaction_id = r.transaction_id
GROUP BY p.payment_method
ORDER BY failure_rate DESC, transactions DESC;
GO

/* ============================================================
4. Category Performance Summary
Business question: Which categories drive growth, failures, and returns?
============================================================ */
SELECT
    pr.category,
    COUNT(*) AS transactions,
    CAST(SUM(t.transaction_value) AS DECIMAL(18,2)) AS revenue,
    CAST(AVG(t.transaction_value) AS DECIMAL(14,2)) AS avg_order_value,
    CAST(AVG(CAST(t.is_failed AS FLOAT)) AS DECIMAL(10,4)) AS failure_rate,
    CAST(AVG(CAST(r.is_returned AS FLOAT)) AS DECIMAL(10,4)) AS return_rate,
    CAST(SUM(r.refund_amount) AS DECIMAL(18,2)) AS refund_loss,
    RANK() OVER (ORDER BY SUM(t.transaction_value) DESC) AS revenue_rank,
    RANK() OVER (ORDER BY AVG(CAST(r.is_returned AS FLOAT)) DESC) AS return_risk_rank
FROM dbo.transactions t
JOIN dbo.products pr ON t.product_id = pr.product_id
JOIN dbo.returns r ON t.transaction_id = r.transaction_id
GROUP BY pr.category
ORDER BY revenue DESC;
GO

/* ============================================================
5. SLA and Failure Relationship
Business question: Does slower delivery SLA increase failure/return risk?
============================================================ */
SELECT
    CASE
        WHEN t.delivery_sla_days <= 2 THEN 'Fast SLA: <=2 days'
        WHEN t.delivery_sla_days <= 4 THEN 'Medium SLA: 3-4 days'
        ELSE 'Slow SLA: >4 days'
    END AS sla_band,
    COUNT(*) AS transactions,
    CAST(AVG(t.transaction_value) AS DECIMAL(14,2)) AS avg_order_value,
    CAST(AVG(CAST(t.is_failed AS FLOAT)) AS DECIMAL(10,4)) AS failure_rate,
    CAST(AVG(CAST(r.is_returned AS FLOAT)) AS DECIMAL(10,4)) AS return_rate
FROM dbo.transactions t
JOIN dbo.returns r ON t.transaction_id = r.transaction_id
GROUP BY
    CASE
        WHEN t.delivery_sla_days <= 2 THEN 'Fast SLA: <=2 days'
        WHEN t.delivery_sla_days <= 4 THEN 'Medium SLA: 3-4 days'
        ELSE 'Slow SLA: >4 days'
    END
ORDER BY failure_rate DESC;
GO
