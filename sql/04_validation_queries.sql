/*
    Gada Electronics International — Data & Model Validation Queries
*/

USE GlobalElectronics;
GO

-- 1. Row counts across all 5 tables
SELECT 'Customers' AS TableName, COUNT(*) AS Row_Count FROM dbo.Customers
UNION ALL
SELECT 'Products',  COUNT(*) FROM dbo.Products
UNION ALL
SELECT 'Stores',    COUNT(*) FROM dbo.Stores
UNION ALL
SELECT 'Exchange',  COUNT(*) FROM dbo.Exchange
UNION ALL
SELECT 'Sales',     COUNT(*) FROM dbo.Sales;

-- 2. Duplicate primary key checks (expected: 0 rows returned for each)
SELECT Order_Number, Line_Item, COUNT(*) AS Cnt
FROM dbo.Sales
GROUP BY Order_Number, Line_Item
HAVING COUNT(*) > 1;

SELECT [Date], Currency, COUNT(*) AS Cnt
FROM dbo.Exchange
GROUP BY [Date], Currency
HAVING COUNT(*) > 1;

-- 3. Orphan foreign key checks (expected: 0 for all four)
SELECT 'Orphan Customers' AS CheckName, COUNT(*) AS OrphanCount
FROM dbo.Sales s
LEFT JOIN dbo.Customers c ON s.CustomerKey = c.CustomerKey
WHERE c.CustomerKey IS NULL
UNION ALL
SELECT 'Orphan Products', COUNT(*)
FROM dbo.Sales s
LEFT JOIN dbo.Products p ON s.ProductKey = p.ProductKey
WHERE p.ProductKey IS NULL
UNION ALL
SELECT 'Orphan Stores', COUNT(*)
FROM dbo.Sales s
LEFT JOIN dbo.Stores st ON s.StoreKey = st.StoreKey
WHERE st.StoreKey IS NULL
UNION ALL
SELECT 'Orphan Exchange', COUNT(*)
FROM dbo.Sales s
LEFT JOIN dbo.Exchange e ON s.Order_Date = e.[Date] AND s.Currency_Code = e.Currency
WHERE e.[Date] IS NULL;

-- 4. Delivery Date presence: Online (StoreKey = 0) vs In-Store (StoreKey <> 0)
SELECT
    CASE WHEN StoreKey = 0 THEN 'Online' ELSE 'In-Store' END AS Channel,
    COUNT(*) AS Total_Rows,
    SUM(CASE WHEN Delivery_Date IS NOT NULL THEN 1 ELSE 0 END) AS Delivery_Present,
    SUM(CASE WHEN Delivery_Date IS NULL THEN 1 ELSE 0 END) AS Delivery_Missing
FROM dbo.Sales
GROUP BY CASE WHEN StoreKey = 0 THEN 'Online' ELSE 'In-Store' END;

-- 5. Star-schema JOIN smoke test (sample 10 rows)
SELECT TOP 10
    s.Order_Number,
    s.Order_Date,
    c.Country        AS Customer_Country,
    st.Country       AS Store_Country,
    p.Category,
    p.Product_Name,
    s.Quantity,
    p.Unit_Price_USD,
    s.Currency_Code,
    e.Exchange
FROM dbo.Sales s
INNER JOIN dbo.Customers c  ON s.CustomerKey = c.CustomerKey
INNER JOIN dbo.Products p   ON s.ProductKey = p.ProductKey
INNER JOIN dbo.Stores st    ON s.StoreKey = st.StoreKey
INNER JOIN dbo.Exchange e   ON s.Order_Date = e.[Date] AND s.Currency_Code = e.Currency
ORDER BY s.Order_Date, s.Order_Number, s.Line_Item;
GO
