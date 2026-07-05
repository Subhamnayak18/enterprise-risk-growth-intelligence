/*
Phase 5: Data Loading Script Template for Azure SQL Database
Project: Enterprise Risk & Growth Intelligence Platform

Recommended beginner-friendly option:
- Use src/load_to_azure_sql.py to load local CSV files directly from your laptop.

This SQL file is an optional Azure Blob Storage BULK INSERT template.
Use it only if you upload CSV files to Azure Blob Storage.
*/

/*
STEP 1: Upload these CSVs to one Azure Blob Storage container:
- locations.csv
- products.csv
- customers.csv
- partners.csv
- transactions.csv
- payments.csv
- returns.csv

STEP 2: Replace placeholders below:
- <StrongMasterKeyPassword!123>
- <your_storage_account>
- <your_container>
- <your_sas_token_without_leading_question_mark>
*/

/* Create a master key if your database does not already have one */
-- CREATE MASTER KEY ENCRYPTION BY PASSWORD = '<StrongMasterKeyPassword!123>';
-- GO

/* Create database scoped credential using a SAS token */
-- CREATE DATABASE SCOPED CREDENTIAL csv_blob_credential
-- WITH IDENTITY = 'SHARED ACCESS SIGNATURE',
-- SECRET = '<your_sas_token_without_leading_question_mark>';
-- GO

/* Create external data source pointing to your blob container */
-- CREATE EXTERNAL DATA SOURCE project_csv_blob
-- WITH (
--     TYPE = BLOB_STORAGE,
--     LOCATION = 'https://<your_storage_account>.blob.core.windows.net/<your_container>',
--     CREDENTIAL = csv_blob_credential
-- );
-- GO

/* Load parent/dimension tables first */
-- BULK INSERT dbo.locations
-- FROM 'locations.csv'
-- WITH (DATA_SOURCE = 'project_csv_blob', FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', TABLOCK);
-- GO

-- BULK INSERT dbo.products
-- FROM 'products.csv'
-- WITH (DATA_SOURCE = 'project_csv_blob', FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', TABLOCK);
-- GO

-- BULK INSERT dbo.customers
-- FROM 'customers.csv'
-- WITH (DATA_SOURCE = 'project_csv_blob', FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', TABLOCK);
-- GO

-- BULK INSERT dbo.partners
-- FROM 'partners.csv'
-- WITH (DATA_SOURCE = 'project_csv_blob', FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', TABLOCK);
-- GO

/* Load fact/supporting tables after parents */
-- BULK INSERT dbo.transactions
-- FROM 'transactions.csv'
-- WITH (DATA_SOURCE = 'project_csv_blob', FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', TABLOCK);
-- GO

-- BULK INSERT dbo.payments
-- FROM 'payments.csv'
-- WITH (DATA_SOURCE = 'project_csv_blob', FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', TABLOCK);
-- GO

-- BULK INSERT dbo.returns
-- FROM 'returns.csv'
-- WITH (DATA_SOURCE = 'project_csv_blob', FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', TABLOCK);
-- GO

-- PRINT 'CSV loading from Azure Blob completed.';
