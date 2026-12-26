# Power BI Model & Report Notes

## Data Source Connection
- **Mode:** Live connection (Import/DirectQuery to local SQL Server `SQLEXPRESS`, database `GlobalElectronics`).
- **Portability note:** When opening `powerbi/GadaElectronics.pbix` on another machine, go to **Transform data → Data source settings → Change Source** and replace the server name with your own SQL Server instance.

---

## Relationships (Star Schema)

| From (Many) | Column | To (One) | Column | Status |
|---|---|---|---|---|
| `Sales` | `CustomerKey` | `Customers` | `CustomerKey` | Active (1:*) |
| `Sales` | `ProductKey` | `Products` | `ProductKey` | Active (1:*) |
| `Sales` | `StoreKey` | `Stores` | `StoreKey` | Active (1:*) |
| `Sales` | `Order_Date` + `Currency_Code` | `Exchange` | `Date` + `Currency` | **Not related** (handled in DAX) |

### Why `Exchange` is not connected
Power BI only supports single-column relationships. Relating `Sales[Currency_Code]` to `Exchange[Currency]` alone would create a **many-to-many** relationship because `Exchange` has one row per date per currency. That relationship was intentionally **deleted**, and any exchange-rate lookup is performed in DAX using both `Date` and `Currency`.

---

## Report Structure (2 Pages)

Both pages share:
- Brand header banner (**GADA ELECTRONICS INTERNATIONAL**) and lightning-bolt circuit logo.
- 6 slicers: **Month, Quarter, Year, Customer's Country, Store's Country, Category**.
  - Keeping *both* country slicers shows cross-border shopping (e.g., German customers buying Online).
- **Clear all slicers** button (bookmark resetting all filters).
- Page navigation arrow button.

### Page 1: Performance Overview (`InStore` / `Online` toggle)
- **How the toggle works:** Two overlapping sets of visuals managed with the **Selection Pane** and **Bookmarks** (with both *Data* and *Display* captured). Clicking **InStore** shows store-country performance (with the `"Online"` row filtered out); clicking **Online** switches to category performance for online orders.
- **Why not a Revenue/Quantity toggle?** Switching between Revenue and Quantity would repeat the same story twice. Toggling between **In-Store** and **Online** tells a genuinely different story per click.
- **Visuals:** 4 channel-specific KPI cards (Revenue, Orders, Avg Order Value, Customers), summary table, Revenue & Profit clustered bar by Category, and monthly / quarterly / yearly trend charts.

### Page 2: Customer and Product Insights
- **Visuals:** 4 KPI cards (Avg Customer Age, Top Category, Top Brand, Top Country), Category summary table, Revenue by Gender (donut), Revenue by Age Group (bar), and Revenue by Year / Month / Quarter.
