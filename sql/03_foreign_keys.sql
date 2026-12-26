/*
    Gada Electronics International — Foreign Keys
    Run after 02_primary_keys.sql.

    Important lesson: for composite foreign keys (FK_Sales_Exchange),
    column order MUST match the referenced primary key order ([Date], Currency).
*/

USE GlobalElectronics;
GO

IF OBJECT_ID(N'dbo.FK_Sales_Customers', N'F') IS NOT NULL
    ALTER TABLE dbo.Sales DROP CONSTRAINT FK_Sales_Customers;
ALTER TABLE dbo.Sales
    ADD CONSTRAINT FK_Sales_Customers
    FOREIGN KEY (CustomerKey) REFERENCES dbo.Customers (CustomerKey);

IF OBJECT_ID(N'dbo.FK_Sales_Products', N'F') IS NOT NULL
    ALTER TABLE dbo.Sales DROP CONSTRAINT FK_Sales_Products;
ALTER TABLE dbo.Sales
    ADD CONSTRAINT FK_Sales_Products
    FOREIGN KEY (ProductKey) REFERENCES dbo.Products (ProductKey);

IF OBJECT_ID(N'dbo.FK_Sales_Stores', N'F') IS NOT NULL
    ALTER TABLE dbo.Sales DROP CONSTRAINT FK_Sales_Stores;
ALTER TABLE dbo.Sales
    ADD CONSTRAINT FK_Sales_Stores
    FOREIGN KEY (StoreKey) REFERENCES dbo.Stores (StoreKey);

IF OBJECT_ID(N'dbo.FK_Sales_Exchange', N'F') IS NOT NULL
    ALTER TABLE dbo.Sales DROP CONSTRAINT FK_Sales_Exchange;
ALTER TABLE dbo.Sales
    ADD CONSTRAINT FK_Sales_Exchange
    FOREIGN KEY (Order_Date, Currency_Code) REFERENCES dbo.Exchange ([Date], Currency);
GO
