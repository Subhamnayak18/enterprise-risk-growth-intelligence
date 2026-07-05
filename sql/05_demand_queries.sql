/*
Phase 6: Regional Demand Analytics Queries
Project: Enterprise Risk & Growth Intelligence Platform
Dialect: Azure SQL / T-SQL

Purpose:
Analyze regional demand, underserved markets, seasonality, and expansion opportunities.
*/

/* ============================================================
1. Regional Demand Summary
Business question: Which regions and cities generate the highest demand and revenue?
============================================================ */
SELECT
    l.region,
    l.city,
    l.market_tier,
    COUNT(*) AS transactions,
    CAST(SUM(t.transaction_value) AS DECIMAL(18,2)) AS revenue,
    CAST(AVG(t.transaction_value) AS DECIMAL(14,2)) AS avg_order_value,
    CAST(AVG(CAST(t.is_failed AS FLOAT)) AS DECIMAL(10,4)) AS failure_rate,
    CAST(AVG(CAST(r.is_returned AS FLOAT)) AS DECIMAL(10,4)) AS return_rate,
    CAST(AVG(l.demand_index) AS DECIMAL(10,3)) AS avg_demand_index,
    CAST(AVG(l.expansion_potential_score) AS DECIMAL(10,3)) AS avg_expansion_potential_score
FROM dbo.transactions t
JOIN dbo.locations l ON t.location_id = l.location_id
JOIN dbo.returns r ON t.transaction_id = r.transaction_id
GROUP BY l.region, l.city, l.market_tier
ORDER BY revenue DESC;
GO

/* ============================================================
2. Monthly Regional Seasonality
Business question: Which regions show seasonal demand spikes?
============================================================ */
WITH monthly_region AS (
    SELECT
        l.region,
        DATEFROMPARTS(YEAR(t.transaction_date), MONTH(t.transaction_date), 1) AS month_start,
        COUNT(*) AS transactions,
        SUM(t.transaction_value) AS revenue
    FROM dbo.transactions t
    JOIN dbo.locations l ON t.location_id = l.location_id
    GROUP BY l.region, DATEFROMPARTS(YEAR(t.transaction_date), MONTH(t.transaction_date), 1)
)
SELECT
    region,
    month_start,
    transactions,
    CAST(revenue AS DECIMAL(18,2)) AS revenue,
    CAST(AVG(transactions) OVER (PARTITION BY region ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS DECIMAL(12,2)) AS rolling_3m_transactions,
    CAST(100.0 * (transactions - LAG(transactions) OVER (PARTITION BY region ORDER BY month_start)) /
         NULLIF(LAG(transactions) OVER (PARTITION BY region ORDER BY month_start), 0) AS DECIMAL(10,2)) AS mom_transaction_growth_pct
FROM monthly_region
ORDER BY region, month_start;
GO

/* ============================================================
3. Category Demand by City
Business question: Which product categories are strongest in each city?
============================================================ */
WITH city_category AS (
    SELECT
        l.city,
        l.region,
        pr.category,
        COUNT(*) AS transactions,
        SUM(t.transaction_value) AS revenue,
        AVG(CAST(t.is_failed AS FLOAT)) AS failure_rate,
        AVG(CAST(r.is_returned AS FLOAT)) AS return_rate
    FROM dbo.transactions t
    JOIN dbo.locations l ON t.location_id = l.location_id
    JOIN dbo.products pr ON t.product_id = pr.product_id
    JOIN dbo.returns r ON t.transaction_id = r.transaction_id
    GROUP BY l.city, l.region, pr.category
)
SELECT
    *,
    RANK() OVER (PARTITION BY city ORDER BY revenue DESC) AS category_rank_in_city
FROM city_category
ORDER BY city, category_rank_in_city;
GO

/* ============================================================
4. Underserved Region Opportunity Score
Business question: Which cities have strong demand potential but insufficient partner/seller supply?
============================================================ */
WITH demand AS (
    SELECT
        l.city,
        l.region,
        COUNT(DISTINCT l.location_id) AS pincodes,
        COUNT(t.transaction_id) AS transactions,
        SUM(t.transaction_value) AS revenue,
        AVG(l.demand_index) AS avg_demand_index,
        AVG(l.expansion_potential_score) AS avg_expansion_potential_score,
        AVG(CAST(t.is_failed AS FLOAT)) AS failure_rate
    FROM dbo.locations l
    LEFT JOIN dbo.transactions t ON l.location_id = t.location_id
    GROUP BY l.city, l.region
), supply AS (
    SELECT
        l.city,
        COUNT(DISTINCT p.partner_id) AS active_partners
    FROM dbo.locations l
    LEFT JOIN dbo.partners p
        ON l.location_id = p.primary_location_id
       AND p.is_churned = 0
    GROUP BY l.city
)
SELECT
    d.city,
    d.region,
    d.pincodes,
    d.transactions,
    CAST(d.revenue AS DECIMAL(18,2)) AS revenue,
    s.active_partners,
    CAST(d.avg_demand_index AS DECIMAL(10,3)) AS avg_demand_index,
    CAST(d.avg_expansion_potential_score AS DECIMAL(10,3)) AS avg_expansion_potential_score,
    CAST(d.failure_rate AS DECIMAL(10,4)) AS failure_rate,
    CAST((d.avg_expansion_potential_score * 100.0) / NULLIF(s.active_partners, 0) AS DECIMAL(10,2)) AS underserved_opportunity_score,
    CASE
        WHEN d.avg_expansion_potential_score >= 0.90 AND s.active_partners < 25 THEN 'High priority: onboard sellers/inventory'
        WHEN d.failure_rate >= 0.04 THEN 'Fix logistics/risk before scaling'
        WHEN d.avg_expansion_potential_score >= 0.75 THEN 'Medium priority expansion'
        ELSE 'Monitor'
    END AS expansion_recommendation
FROM demand d
JOIN supply s ON d.city = s.city
ORDER BY underserved_opportunity_score DESC;
GO

/* ============================================================
5. Pincode-Level Demand and Risk Ranking
Business question: Which pincodes should operations prioritize?
============================================================ */
SELECT
    l.location_id,
    l.city,
    l.region,
    l.pincode,
    l.market_tier,
    COUNT(t.transaction_id) AS transactions,
    CAST(SUM(t.transaction_value) AS DECIMAL(18,2)) AS revenue,
    CAST(AVG(CAST(t.is_failed AS FLOAT)) AS DECIMAL(10,4)) AS failure_rate,
    CAST(AVG(CAST(r.is_returned AS FLOAT)) AS DECIMAL(10,4)) AS return_rate,
    CAST(AVG(l.logistics_risk_score) AS DECIMAL(10,3)) AS logistics_risk_score,
    CAST(AVG(l.expansion_potential_score) AS DECIMAL(10,3)) AS expansion_potential_score,
    NTILE(4) OVER (ORDER BY SUM(t.transaction_value) DESC) AS demand_quartile
FROM dbo.locations l
LEFT JOIN dbo.transactions t ON l.location_id = t.location_id
LEFT JOIN dbo.returns r ON t.transaction_id = r.transaction_id
GROUP BY l.location_id, l.city, l.region, l.pincode, l.market_tier
ORDER BY revenue DESC;
GO
