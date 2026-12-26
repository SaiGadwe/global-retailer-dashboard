/*
    Gada Electronics International — Business Analysis Queries
    ---------------------------------------------------------
    IMPORTANT REVENUE CAVEAT:
    Products.Unit_Price_USD is already denominated in USD.
    The original dashboard & first SQL query divided by Exchange.Exchange
    (understating non-USD sales). The queries below use the RECOMMENDED
    direct USD formula: Quantity * Unit_Price_USD.
    The original divided formula is noted in query #1 for transparency.
*/

USE GlobalElectronics;
GO

-- 1. Revenue by store country (including Online)
SELECT
    st.Country AS Store_Country,
    COUNT(DISTINCT s.Order_Number) AS Orders,
    SUM(s.Quantity) AS Units_Sold,
    ROUND(SUM(s.Quantity * p.Unit_Price_USD), 2) AS Revenue_USD_Recommended,
    -- Original formula kept for comparison only (likely understates non-USD sales):
    ROUND(SUM(s.Quantity * p.Unit_Price_USD / e.Exchange), 2) AS Revenue_USD_AsOriginallyBuilt
FROM dbo.Sales s
INNER JOIN dbo.Stores st   ON s.StoreKey = st.StoreKey
INNER JOIN dbo.Products p  ON s.ProductKey = p.ProductKey
INNER JOIN dbo.Exchange e  ON s.Order_Date = e.[Date] AND s.Currency_Code = e.Currency
GROUP BY st.Country
ORDER BY Revenue_USD_Recommended DESC;

-- 2. Online vs Physical Stores
SELECT
    CASE WHEN st.Country = 'Online' THEN 'Online' ELSE 'In-Store' END AS Channel,
    COUNT(DISTINCT s.Order_Number) AS Orders,
    COUNT(DISTINCT s.CustomerKey) AS Customers,
    SUM(s.Quantity) AS Units_Sold,
    ROUND(SUM(s.Quantity * p.Unit_Price_USD), 2) AS Revenue_USD,
    ROUND(SUM(s.Quantity * p.Unit_Price_USD) / NULLIF(COUNT(DISTINCT s.Order_Number), 0), 2) AS Avg_Order_Value_USD
FROM dbo.Sales s
INNER JOIN dbo.Stores st  ON s.StoreKey = st.StoreKey
INNER JOIN dbo.Products p ON s.ProductKey = p.ProductKey
GROUP BY CASE WHEN st.Country = 'Online' THEN 'Online' ELSE 'In-Store' END;

-- 3. Revenue and Profit by Product Category
SELECT
    p.Category,
    COUNT(DISTINCT s.Order_Number) AS Orders,
    SUM(s.Quantity) AS Units_Sold,
    ROUND(SUM(s.Quantity * p.Unit_Price_USD), 2) AS Revenue_USD,
    ROUND(SUM(s.Quantity * (p.Unit_Price_USD - p.Unit_Cost_USD)), 2) AS Profit_USD
FROM dbo.Sales s
INNER JOIN dbo.Products p ON s.ProductKey = p.ProductKey
GROUP BY p.Category
ORDER BY Revenue_USD DESC;

-- 4. Top 10 Customers by Revenue
SELECT TOP 10
    c.CustomerKey,
    c.Name,
    c.Country,
    COUNT(DISTINCT s.Order_Number) AS Orders,
    ROUND(SUM(s.Quantity * p.Unit_Price_USD), 2) AS Revenue_USD
FROM dbo.Sales s
INNER JOIN dbo.Customers c ON s.CustomerKey = c.CustomerKey
INNER JOIN dbo.Products p  ON s.ProductKey = p.ProductKey
GROUP BY c.CustomerKey, c.Name, c.Country
ORDER BY Revenue_USD DESC;

-- 5. Revenue Trend by Year
SELECT
    YEAR(s.Order_Date) AS Order_Year,
    COUNT(DISTINCT s.Order_Number) AS Orders,
    ROUND(SUM(s.Quantity * p.Unit_Price_USD), 2) AS Revenue_USD
FROM dbo.Sales s
INNER JOIN dbo.Products p ON s.ProductKey = p.ProductKey
GROUP BY YEAR(s.Order_Date)
ORDER BY Order_Year;

-- 6. Revenue and Profit by Brand
SELECT
    p.Brand,
    SUM(s.Quantity) AS Units_Sold,
    ROUND(SUM(s.Quantity * p.Unit_Price_USD), 2) AS Revenue_USD,
    ROUND(SUM(s.Quantity * (p.Unit_Price_USD - p.Unit_Cost_USD)), 2) AS Profit_USD
FROM dbo.Sales s
INNER JOIN dbo.Products p ON s.ProductKey = p.ProductKey
GROUP BY p.Brand
ORDER BY Revenue_USD DESC;

-- 7. Store Performance (physical stores only)
SELECT
    st.StoreKey,
    st.Country,
    st.State,
    st.Square_Meters,
    COUNT(DISTINCT s.Order_Number) AS Orders,
    ROUND(SUM(s.Quantity * p.Unit_Price_USD), 2) AS Revenue_USD,
    ROUND(SUM(s.Quantity * p.Unit_Price_USD) / NULLIF(st.Square_Meters, 0), 2) AS Revenue_Per_SqM
FROM dbo.Sales s
INNER JOIN dbo.Stores st  ON s.StoreKey = st.StoreKey
INNER JOIN dbo.Products p ON s.ProductKey = p.ProductKey
WHERE st.StoreKey <> 0
GROUP BY st.StoreKey, st.Country, st.State, st.Square_Meters
ORDER BY Revenue_USD DESC;
GO
