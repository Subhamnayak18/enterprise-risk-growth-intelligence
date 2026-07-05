/*
Phase 5: Azure SQL Database Setup
Project: Enterprise Risk & Growth Intelligence Platform
Purpose: Create normalized/star-schema tables for synthetic marketplace analytics data.

Run this script first in Azure SQL Query Editor, Azure Data Studio, or SQL Server Management Studio.
*/

/* Drop child tables first to avoid foreign-key conflicts */
IF OBJECT_ID('dbo.returns', 'U') IS NOT NULL DROP TABLE dbo.returns;
IF OBJECT_ID('dbo.payments', 'U') IS NOT NULL DROP TABLE dbo.payments;
IF OBJECT_ID('dbo.transactions', 'U') IS NOT NULL DROP TABLE dbo.transactions;
IF OBJECT_ID('dbo.customers', 'U') IS NOT NULL DROP TABLE dbo.customers;
IF OBJECT_ID('dbo.partners', 'U') IS NOT NULL DROP TABLE dbo.partners;
IF OBJECT_ID('dbo.products', 'U') IS NOT NULL DROP TABLE dbo.products;
IF OBJECT_ID('dbo.locations', 'U') IS NOT NULL DROP TABLE dbo.locations;
GO

CREATE TABLE dbo.locations (
    location_id VARCHAR(10) NOT NULL,
    city NVARCHAR(100) NOT NULL,
    region NVARCHAR(50) NOT NULL,
    state NVARCHAR(100) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    market_tier NVARCHAR(20) NOT NULL,
    demand_index DECIMAL(8,3) NOT NULL,
    cod_preference DECIMAL(8,3) NOT NULL,
    logistics_risk_score DECIMAL(8,3) NOT NULL,
    avg_delivery_sla_days DECIMAL(8,2) NOT NULL,
    expansion_potential_score DECIMAL(8,3) NOT NULL,
    CONSTRAINT PK_locations PRIMARY KEY (location_id)
);
GO

CREATE TABLE dbo.products (
    product_id VARCHAR(10) NOT NULL,
    category NVARCHAR(100) NOT NULL,
    sub_category NVARCHAR(100) NOT NULL,
    base_price DECIMAL(12,2) NOT NULL,
    product_return_proneness DECIMAL(8,3) NOT NULL,
    product_risk_score DECIMAL(8,3) NOT NULL,
    category_demand_weight DECIMAL(8,4) NOT NULL,
    is_fragile_or_fit_sensitive BIT NOT NULL,
    CONSTRAINT PK_products PRIMARY KEY (product_id)
);
GO

CREATE TABLE dbo.customers (
    customer_id VARCHAR(12) NOT NULL,
    signup_date DATE NOT NULL,
    home_location_id VARCHAR(10) NOT NULL,
    customer_segment NVARCHAR(30) NOT NULL,
    acquisition_channel NVARCHAR(50) NOT NULL,
    avg_monthly_orders DECIMAL(8,2) NOT NULL,
    customer_risk_profile DECIMAL(8,4) NOT NULL,
    customer_return_propensity DECIMAL(8,4) NOT NULL,
    loyalty_tier NVARCHAR(30) NOT NULL,
    CONSTRAINT PK_customers PRIMARY KEY (customer_id),
    CONSTRAINT FK_customers_locations FOREIGN KEY (home_location_id) REFERENCES dbo.locations(location_id)
);
GO

CREATE TABLE dbo.partners (
    partner_id VARCHAR(12) NOT NULL,
    onboarding_date DATE NOT NULL,
    primary_location_id VARCHAR(10) NOT NULL,
    category_focus NVARCHAR(100) NOT NULL,
    avg_rating DECIMAL(4,2) NOT NULL,
    sla_adherence_rate DECIMAL(8,4) NOT NULL,
    cancellation_rate DECIMAL(8,4) NOT NULL,
    partner_failure_rate DECIMAL(8,4) NOT NULL,
    monthly_order_growth_rate DECIMAL(8,4) NOT NULL,
    inactive_days INT NOT NULL,
    monthly_capacity INT NOT NULL,
    revenue_contribution_factor DECIMAL(10,3) NOT NULL,
    is_churned BIT NOT NULL,
    partner_status NVARCHAR(30) NOT NULL,
    CONSTRAINT PK_partners PRIMARY KEY (partner_id),
    CONSTRAINT FK_partners_locations FOREIGN KEY (primary_location_id) REFERENCES dbo.locations(location_id)
);
GO

CREATE TABLE dbo.transactions (
    transaction_id VARCHAR(15) NOT NULL,
    transaction_date DATE NOT NULL,
    customer_id VARCHAR(12) NOT NULL,
    partner_id VARCHAR(12) NOT NULL,
    product_id VARCHAR(10) NOT NULL,
    location_id VARCHAR(10) NOT NULL,
    quantity INT NOT NULL,
    transaction_value DECIMAL(14,2) NOT NULL,
    order_status NVARCHAR(30) NOT NULL,
    is_failed BIT NOT NULL,
    failure_probability_simulated DECIMAL(10,5) NOT NULL,
    delivery_sla_days DECIMAL(8,2) NOT NULL,
    CONSTRAINT PK_transactions PRIMARY KEY (transaction_id),
    CONSTRAINT FK_transactions_customers FOREIGN KEY (customer_id) REFERENCES dbo.customers(customer_id),
    CONSTRAINT FK_transactions_partners FOREIGN KEY (partner_id) REFERENCES dbo.partners(partner_id),
    CONSTRAINT FK_transactions_products FOREIGN KEY (product_id) REFERENCES dbo.products(product_id),
    CONSTRAINT FK_transactions_locations FOREIGN KEY (location_id) REFERENCES dbo.locations(location_id),
    CONSTRAINT CK_transactions_quantity CHECK (quantity > 0),
    CONSTRAINT CK_transactions_value CHECK (transaction_value >= 0),
    CONSTRAINT CK_transactions_status CHECK (order_status IN ('Delivered', 'Failed'))
);
GO

CREATE TABLE dbo.payments (
    payment_id VARCHAR(15) NOT NULL,
    transaction_id VARCHAR(15) NOT NULL,
    payment_method NVARCHAR(50) NOT NULL,
    payment_status NVARCHAR(50) NOT NULL,
    payment_value DECIMAL(14,2) NOT NULL,
    is_cod BIT NOT NULL,
    CONSTRAINT PK_payments PRIMARY KEY (payment_id),
    CONSTRAINT UQ_payments_transaction UNIQUE (transaction_id),
    CONSTRAINT FK_payments_transactions FOREIGN KEY (transaction_id) REFERENCES dbo.transactions(transaction_id),
    CONSTRAINT CK_payments_method CHECK (payment_method IN ('COD', 'UPI', 'Credit Card', 'Debit Card', 'Wallet', 'Net Banking')),
    CONSTRAINT CK_payments_value CHECK (payment_value >= 0)
);
GO

/* Returns table has one row per transaction.
   return_id is blank for non-returned transactions in the generated CSV,
   so transaction_id is used as the primary key. */
CREATE TABLE dbo.returns (
    transaction_id VARCHAR(15) NOT NULL,
    return_id VARCHAR(15) NULL,
    is_returned BIT NOT NULL,
    return_reason NVARCHAR(100) NULL,
    return_date DATE NULL,
    refund_amount DECIMAL(14,2) NOT NULL,
    reverse_logistics_cost DECIMAL(14,2) NOT NULL,
    CONSTRAINT PK_returns PRIMARY KEY (transaction_id),
    CONSTRAINT FK_returns_transactions FOREIGN KEY (transaction_id) REFERENCES dbo.transactions(transaction_id),
    CONSTRAINT CK_returns_refund CHECK (refund_amount >= 0),
    CONSTRAINT CK_returns_logistics CHECK (reverse_logistics_cost >= 0)
);
GO

/* Helpful analytics indexes */
CREATE INDEX IX_transactions_date ON dbo.transactions(transaction_date);
CREATE INDEX IX_transactions_customer ON dbo.transactions(customer_id);
CREATE INDEX IX_transactions_partner ON dbo.transactions(partner_id);
CREATE INDEX IX_transactions_product ON dbo.transactions(product_id);
CREATE INDEX IX_transactions_location ON dbo.transactions(location_id);
CREATE INDEX IX_transactions_failed ON dbo.transactions(is_failed);
CREATE INDEX IX_payments_method ON dbo.payments(payment_method);
CREATE INDEX IX_returns_flag ON dbo.returns(is_returned);
CREATE INDEX IX_partners_status ON dbo.partners(partner_status, is_churned);
CREATE INDEX IX_locations_city_region ON dbo.locations(region, city);
GO

PRINT 'Phase 5 table creation completed successfully.';
