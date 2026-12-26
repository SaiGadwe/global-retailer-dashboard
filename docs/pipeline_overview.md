# Pipeline Overview

End-to-end flow from 6 raw CSV files to an interactive 2-page Power BI dashboard:

```mermaid
flowchart LR
    A["1. Raw CSVs<br/>(6 files, Excel quick look)"] --> B["2. Python / Pandas<br/>(Explore & clean)"]
    B --> C["3. Clean CSVs<br/>(*_clean.csv)"]
    C --> D["4. SQL Server + SSMS<br/>(Star schema, PK/FK checks)"]
    D --> E["5. SQL Validation & Analysis<br/>(Integrity checks, aggregations)"]
    E --> F["6. Power BI + DAX<br/>(2-page interactive dashboard)"]
```

## Stage Summary

1. **Explore (Excel + Pandas):** Checked row counts, encodings (`Customers.csv` is `cp1252`), nulls, duplicate keys, orphan keys, and formatting quirks.
2. **Clean (Pandas — `python/01_clean_data.py`):**
   - Converted text prices (`"$1,060.22 "`) to floats by stripping `$`, commas, and spaces.
   - Title-cased ALL CAPS customer cities.
   - Handled missing `State Code` values (filled with `"Unknown"`).
   - Parsed `M/D/YYYY` text dates into proper dates.
   - Filled the Online store's null `Square Meters` with `0`.
   - Kept `Delivery Date` nulls and added `Delivery Missing Flag` (`1`/`0`).
3. **Model (SQL Server + SSMS — `sql/01`–`03`):**
   - Created `GlobalElectronics` database with explicit data types (e.g., `Zip_Code` as `NVARCHAR(50)`).
   - Enforced primary keys and foreign keys (`FK_Sales_Customers`, `FK_Sales_Products`, `FK_Sales_Stores`, `FK_Sales_Exchange`).
4. **Validate & Analyze (SQL — `sql/04`–`05`):**
   - Verified zero duplicate PKs, zero orphan FKs, and that `Delivery Date` is present for all 13,165 Online rows and null for all 49,719 In-Store rows.
   - Added 7 business analysis queries covering country, channel, category, customer, trend, brand, and store performance.
5. **Visualize (Power BI + DAX — `powerbi/`):**
   - Connected directly to `GlobalElectronics` on SQL Server.
   - Built a 2-page dashboard with 6 slicers, channel-switching bookmarks (**InStore / Online**), **Clear all slicers**, and page navigation.
