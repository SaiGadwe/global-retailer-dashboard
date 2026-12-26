# DAX Measures & Calculated Columns

All DAX formulas used in the Power BI dashboard (`powerbi/GadaElectronics.pbix`).

> **Important caveat (`Revenue_USD`):** The original dashboard divides `Quantity × Unit_Price_USD` by `Exchange[Exchange]`. Because `Products[Unit_Price_USD]` is **already in USD**, dividing by the exchange rate likely understates non-USD sales. Both the **recommended fix** and the **as-originally-built** version are documented below.

---

## Calculated Columns (on `Customers`)

```dax
-- Note: TODAY() makes ages drift over time. For reproducible analysis,
-- replace TODAY() with a fixed reference date, e.g. DATE(2021, 12, 31).
Age = DATEDIFF(Customers[Birthday], TODAY(), YEAR)

Age_Group =
SWITCH(TRUE(),
    Customers[Age] < 30, "Under 30",
    Customers[Age] < 40, "30-39",
    Customers[Age] < 50, "40-49",
    Customers[Age] < 60, "50-59",
    "60+"
)
```

---

## Core Measures

```dax
Total_Orders = DISTINCTCOUNT(Sales[Order_Number])

Total_Customers = DISTINCTCOUNT(Sales[CustomerKey])

Total_Quantity = SUM(Sales[Quantity])

Avg_Order_Value = DIVIDE([Revenue_USD], [Total_Orders], 0)

Avg_Customer_Age = AVERAGEX(Customers, Customers[Age])

Profit =
SUMX(
    Sales,
    Sales[Quantity] *
    (RELATED(Products[Unit_Price_USD]) - RELATED(Products[Unit_Cost_USD]))
)
```

---

## Revenue (`Revenue_USD`)

### Recommended (fixed — `Unit_Price_USD` is already USD)

```dax
Revenue_USD =
SUMX(
    Sales,
    Sales[Quantity] * RELATED(Products[Unit_Price_USD])
)
```

If you also want local-currency revenue, create a separate clearly labeled measure:

```dax
Revenue_Local_Currency =
SUMX(
    Sales,
    Sales[Quantity] * RELATED(Products[Unit_Price_USD]) *
    CALCULATE(
        MAX(Exchange[Exchange]),
        FILTER(
            Exchange,
            Exchange[Date] = Sales[Order_Date] &&
            Exchange[Currency] = Sales[Currency_Code]
        )
    )
)
```

### As Originally Built (produced the screenshots in this repo)

```dax
Revenue_USD =
SUMX(
    Sales,
    Sales[Quantity] * RELATED(Products[Unit_Price_USD]) /
    CALCULATE(
        MAX(Exchange[Exchange]),
        FILTER(
            Exchange,
            Exchange[Date] = Sales[Order_Date] &&
            Exchange[Currency] = Sales[Currency_Code]
        )
    )
)
```

---

## Channel Measures (`KEEPFILTERS`)

Using `KEEPFILTERS` fixes a bug where every country row displayed identical totals because `CALCULATE` otherwise overwrote the visual's existing filter context on `Stores[Country]`.

```dax
Revenue_InStore   = CALCULATE([Revenue_USD],     KEEPFILTERS(Stores[Country] <> "Online"))
Revenue_Online    = CALCULATE([Revenue_USD],     KEEPFILTERS(Stores[Country] =  "Online"))

Orders_InStore    = CALCULATE([Total_Orders],    KEEPFILTERS(Stores[Country] <> "Online"))
Orders_Online     = CALCULATE([Total_Orders],    KEEPFILTERS(Stores[Country] =  "Online"))

Customers_InStore = CALCULATE([Total_Customers], KEEPFILTERS(Stores[Country] <> "Online"))
Customers_Online  = CALCULATE([Total_Customers], KEEPFILTERS(Stores[Country] =  "Online"))

Quantity_InStore  = CALCULATE([Total_Quantity],  KEEPFILTERS(Stores[Country] <> "Online"))
Quantity_Online   = CALCULATE([Total_Quantity],  KEEPFILTERS(Stores[Country] =  "Online"))

Avg_Order_InStore = DIVIDE([Revenue_InStore], [Orders_InStore], 0)
Avg_Order_Online  = DIVIDE([Revenue_Online],  [Orders_Online],  0)
```

---

## Top-N KPI Card Measures

```dax
Top_Category = FIRSTNONBLANK(TOPN(1, VALUES(Products[Category]), [Revenue_USD], DESC), 1)
Top_Brand    = FIRSTNONBLANK(TOPN(1, VALUES(Products[Brand]),    [Revenue_USD], DESC), 1)
Top_Country  = FIRSTNONBLANK(TOPN(1, VALUES(Stores[Country]),    [Revenue_USD], DESC), 1)
```
