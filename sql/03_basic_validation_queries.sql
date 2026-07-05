/*
Phase 5: Basic Validation Queries
Run this after loading data into Azure SQL.
*/

/* 1. Row count validation */
SELECT 'locations' AS table_name, COUNT(*) AS row_count FROM dbo.locations
UNION ALL SELECT 'products', COUNT(*) FROM dbo.products
UNION ALL SELECT 'customers', COUNT(*) FROM dbo.customers
UNION ALL SELECT 'partners', COUNT(*) FROM dbo.partners
UNION ALL SELECT 'transactions', COUNT(*) FROM dbo.transactions
UNION ALL SELECT 'payments', COUNT(*) FROM dbo.payments
UNION ALL SELECT 'returns', COUNT(*) FROM dbo.returns;
GO

/* 2. Date range validation */
SELECT
    MIN(transaction_date) AS min_transaction_date,
    MAX(transaction_date) AS max_transaction_date,
    COUNT(*) AS total_transactions
FROM dbo.transactions;
GO

/* 3. KPI assumption validation */
SELECT
    COUNT(*) AS total_transactions,
    CAST(AVG(CAST(p.is_cod AS FLOAT)) AS DECIMAL(10,4)) AS cod_share,
    CAST(AVG(CAST(t.is_failed AS FLOAT)) AS DECIMAL(10,4)) AS failure_rate,
    CAST(SUM(CASE WHEN r.is_returned = 1 THEN 1 ELSE 0 END) * 1.0 /
         NULLIF(SUM(CASE WHEN t.is_failed = 0 THEN 1 ELSE 0 END), 0) AS DECIMAL(10,4)) AS return_rate_among_delivered,
    CAST(AVG(CAST(pa.is_churned AS FLOAT)) AS DECIMAL(10,4)) AS partner_churn_rate,
    CAST(AVG(t.transaction_value) AS DECIMAL(14,2)) AS avg_transaction_value,
    CAST(SUM(t.transaction_value) AS DECIMAL(18,2)) AS total_transaction_value
FROM dbo.transactions t
JOIN dbo.payments p
    ON t.transaction_id = p.transaction_id
JOIN dbo.returns r
    ON t.transaction_id = r.transaction_id
CROSS JOIN dbo.partners pa;
GO

/* 4. Foreign key orphan checks. All counts should be 0. */
SELECT 'transactions_missing_customer' AS check_name, COUNT(*) AS issue_count
FROM dbo.transactions t
LEFT JOIN dbo.customers c ON t.customer_id = c.customer_id
WHERE c.customer_id IS NULL
UNION ALL
SELECT 'transactions_missing_partner', COUNT(*)
FROM dbo.transactions t
LEFT JOIN dbo.partners p ON t.partner_id = p.partner_id
WHERE p.partner_id IS NULL
UNION ALL
SELECT 'transactions_missing_product', COUNT(*)
FROM dbo.transactions t
LEFT JOIN dbo.products pr ON t.product_id = pr.product_id
WHERE pr.product_id IS NULL
UNION ALL
SELECT 'transactions_missing_location', COUNT(*)
FROM dbo.transactions t
LEFT JOIN dbo.locations l ON t.location_id = l.location_id
WHERE l.location_id IS NULL
UNION ALL
SELECT 'payments_missing_transaction', COUNT(*)
FROM dbo.payments p
LEFT JOIN dbo.transactions t ON p.transaction_id = t.transaction_id
WHERE t.transaction_id IS NULL
UNION ALL
SELECT 'returns_missing_transaction', COUNT(*)
FROM dbo.returns r
LEFT JOIN dbo.transactions t ON r.transaction_id = t.transaction_id
WHERE t.transaction_id IS NULL;
GO

/* 5. Payment method risk summary */
SELECT
    p.payment_method,
    COUNT(*) AS transactions,
    CAST(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER () AS DECIMAL(10,2)) AS transaction_share_pct,
    CAST(AVG(CAST(t.is_failed AS FLOAT)) AS DECIMAL(10,4)) AS failure_rate,
    CAST(AVG(CAST(r.is_returned AS FLOAT)) AS DECIMAL(10,4)) AS return_rate,
    CAST(AVG(t.transaction_value) AS DECIMAL(14,2)) AS avg_order_value
FROM dbo.transactions t
JOIN dbo.payments p ON t.transaction_id = p.transaction_id
JOIN dbo.returns r ON t.transaction_id = r.transaction_id
GROUP BY p.payment_method
ORDER BY transactions DESC;
GO

/* 6. Regional demand and risk summary */
SELECT
    l.region,
    l.city,
    COUNT(*) AS transactions,
    CAST(SUM(t.transaction_value) AS DECIMAL(18,2)) AS total_transaction_value,
    CAST(AVG(t.transaction_value) AS DECIMAL(14,2)) AS avg_order_value,
    CAST(AVG(CAST(t.is_failed AS FLOAT)) AS DECIMAL(10,4)) AS failure_rate,
    CAST(AVG(CAST(r.is_returned AS FLOAT)) AS DECIMAL(10,4)) AS return_rate,
    CAST(AVG(l.expansion_potential_score) AS DECIMAL(10,3)) AS avg_expansion_potential_score
FROM dbo.transactions t
JOIN dbo.locations l ON t.location_id = l.location_id
JOIN dbo.returns r ON t.transaction_id = r.transaction_id
GROUP BY l.region, l.city
ORDER BY transactions DESC;
GO
