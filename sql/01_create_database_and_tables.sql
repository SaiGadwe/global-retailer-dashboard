/*
    Gada Electronics International — Create Database & Tables
    Target: SQL Server (SSMS / SQLEXPRESS)

    Notes:
    - Column names use underscores to match the SSMS Import Flat File output.
    - The exchange-rate table is named dbo.Exchange (matching the original import).
    - Zip_Code is NVARCHAR(50) NULL (the SSMS wizard mis-detected it as smallint NOT NULL).
    - Prices use DECIMAL(10,2) here to avoid floating-point noise (original import used float).
*/

IF DB_ID(N'GlobalElectronics') IS NULL
BEGIN
    CREATE DATABASE GlobalElectronics;
END
GO

USE GlobalElectronics;
GO

-- Drop fact table first so re-running this script works cleanly
IF OBJECT_ID(N'dbo.Sales', N'U') IS NOT NULL DROP TABLE dbo.Sales;
IF OBJECT_ID(N'dbo.Exchange', N'U') IS NOT NULL DROP TABLE dbo.Exchange;
IF OBJECT_ID(N'dbo.Stores', N'U') IS NOT NULL DROP TABLE dbo.Stores;
IF OBJECT_ID(N'dbo.Products', N'U') IS NOT NULL DROP TABLE dbo.Products;
IF OBJECT_ID(N'dbo.Customers', N'U') IS NOT NULL DROP TABLE dbo.Customers;
GO

CREATE TABLE dbo.Customers (
    CustomerKey   INT           NOT NULL,
    Gender        NVARCHAR(20)  NULL,
    Name          NVARCHAR(150) NULL,
    City          NVARCHAR(100) NULL,
    State_Code    NVARCHAR(50)  NULL,
    State         NVARCHAR(100) NULL,
    Zip_Code      NVARCHAR(50)  NULL,
    Country       NVARCHAR(100) NULL,
    Continent     NVARCHAR(50)  NULL,
    Birthday      DATE          NULL
);

CREATE TABLE dbo.Products (
    ProductKey     INT            NOT NULL,
    Product_Name   NVARCHAR(200)  NULL,
    Brand          NVARCHAR(100)  NULL,
    Color          NVARCHAR(50)   NULL,
    Unit_Cost_USD  DECIMAL(10, 2) NULL,
    Unit_Price_USD DECIMAL(10, 2) NULL,
    SubcategoryKey INT            NULL,
    Subcategory    NVARCHAR(100)  NULL,
    CategoryKey    INT            NULL,
    Category       NVARCHAR(100)  NULL
);

CREATE TABLE dbo.Stores (
    StoreKey      INT           NOT NULL,
    Country       NVARCHAR(100) NULL,
    State         NVARCHAR(100) NULL,
    Square_Meters FLOAT         NULL,
    Open_Date     DATE          NULL
);

CREATE TABLE dbo.Exchange (
    [Date]   DATE          NOT NULL,
    Currency NVARCHAR(10)  NOT NULL,
    Exchange DECIMAL(18, 6) NULL
);

CREATE TABLE dbo.Sales (
    Order_Number          INT          NOT NULL,
    Line_Item             INT          NOT NULL,
    Order_Date            DATE         NOT NULL,
    Delivery_Date         DATE         NULL,
    CustomerKey           INT          NOT NULL,
    StoreKey              INT          NOT NULL,
    ProductKey            INT          NOT NULL,
    Quantity              INT          NOT NULL,
    Currency_Code         NVARCHAR(10) NOT NULL,
    Delivery_Missing_Flag BIT          NOT NULL
);
GO
