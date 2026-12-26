/*
    Gada Electronics International — Primary Keys
    Run after loading the 5 *_clean.csv files into GlobalElectronics.
*/

USE GlobalElectronics;
GO

IF OBJECT_ID(N'dbo.PK_Customers', N'PK') IS NULL
    ALTER TABLE dbo.Customers
        ADD CONSTRAINT PK_Customers PRIMARY KEY (CustomerKey);

IF OBJECT_ID(N'dbo.PK_Products', N'PK') IS NULL
    ALTER TABLE dbo.Products
        ADD CONSTRAINT PK_Products PRIMARY KEY (ProductKey);

IF OBJECT_ID(N'dbo.PK_Stores', N'PK') IS NULL
    ALTER TABLE dbo.Stores
        ADD CONSTRAINT PK_Stores PRIMARY KEY (StoreKey);

IF OBJECT_ID(N'dbo.PK_Exchange', N'PK') IS NULL
    ALTER TABLE dbo.Exchange
        ADD CONSTRAINT PK_Exchange PRIMARY KEY ([Date], Currency);

IF OBJECT_ID(N'dbo.PK_Sales', N'PK') IS NULL
    ALTER TABLE dbo.Sales
        ADD CONSTRAINT PK_Sales PRIMARY KEY (Order_Number, Line_Item);
GO
