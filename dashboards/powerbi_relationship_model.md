# Phase 16 — Power BI Relationship Model

After importing the CSV files from `data/powerbi/`, create these relationships in Power BI Model View.

## Recommended Relationships

| From Table | From Column | To Table | To Column | Cardinality | Filter Direction |
|---|---|---|---|---|---|
| fact_transactions_powerbi | customer_id | dim_customers_powerbi | customer_id | Many-to-one | Single |
| fact_transactions_powerbi | partner_id | dim_partners_powerbi | partner_id | Many-to-one | Single |
| fact_transactions_powerbi | product_id | dim_products_powerbi | product_id | Many-to-one | Single |
| fact_transactions_powerbi | location_id | dim_locations_powerbi | location_id | Many-to-one | Single |
| fact_transactions_powerbi | transaction_date | dim_date_powerbi | date | Many-to-one | Single |
| fact_payments_powerbi | transaction_id | fact_transactions_powerbi | transaction_id | Many-to-one or One-to-one | Single |
| fact_returns_powerbi | transaction_id | fact_transactions_powerbi | transaction_id | Many-to-one or One-to-one | Single |

## Notes

- Keep `fact_transactions_powerbi` as the main fact table.
- Use dimensions for slicers: customer, partner, product, location, and date.
- Avoid bidirectional relationships unless required.
- For dashboard pages, most measures should be calculated from `fact_transactions_powerbi`.
- If Power BI does not automatically detect a relationship, create it manually.

## Data Model Story for Interviews

The model follows a star schema. Transactions are treated as the main fact table, while customers, partners, products, locations, and date are dimension tables. This structure supports slicing KPIs by geography, product category, partner health, payment behavior, and time.
