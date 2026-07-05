# Phase 5 — Azure SQL Database Setup Guide

## Objective

Load the synthetic marketplace datasets into Azure SQL Database with primary keys, foreign keys, and validation queries.

## Files Used

| File | Purpose |
|---|---|
| `sql/01_create_tables.sql` | Creates all Azure SQL tables, keys, relationships, and indexes |
| `sql/02_load_data.sql` | Optional Azure Blob Storage bulk-load template |
| `sql/03_basic_validation_queries.sql` | Validates row counts, KPIs, and table relationships |
| `src/load_to_azure_sql.py` | Recommended local CSV-to-Azure-SQL loading script |
| `.env.example` | Template for Azure SQL credentials |

## Recommended Loading Method

For this project, use `src/load_to_azure_sql.py` because your CSV files are on your laptop.

## Setup Steps

1. Create an Azure SQL Database in the Azure portal.
2. Configure the firewall to allow your current IP.
3. Open the database Query Editor, Azure Data Studio, or SSMS.
4. Run `sql/01_create_tables.sql`.
5. Copy `.env.example` to `.env`.
6. Fill your Azure SQL server, database, username, and password.
7. Run:

```powershell
python src/load_to_azure_sql.py
```

8. Run `sql/03_basic_validation_queries.sql` to confirm successful loading.

## Expected Row Counts

These are the default Phase 3 dataset sizes:

| Table | Expected Rows |
|---|---:|
| locations | About 80 |
| products | 600 |
| customers | 12,000 |
| partners | 800 |
| transactions | 100,000 |
| payments | 100,000 |
| returns | 100,000 |

## Important Notes

- Data is synthetic and created for portfolio/interview use.
- Do not upload `.env` to GitHub.
- Keep `.env.example` in GitHub because it shows what variables are required without exposing secrets.
- `failure_probability_simulated` should be used only for validation/explanation, not as an ML feature later.
