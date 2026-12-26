# Gada Electronics International — Global Sales Performance Dashboard

![Python](https://img.shields.io/badge/Python-Pandas-3776AB?logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-SSMS-CC2927?logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX-F2C811?logo=powerbi&logoColor=black)
![Excel](https://img.shields.io/badge/Excel-Exploration-217346?logo=microsoftexcel&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue.svg)

End-to-end data analytics project turning 6 raw retail CSV files into a cleaned star-schema SQL Server database and an interactive 2-page Power BI dashboard. The project answers: *How is the business performing, where does revenue come from, and who buys what?*

---

## Dashboard Preview

### Page 1 — Performance Overview (In-Store View)
![Page 1 In-Store View](docs/images/dashboard_page1_instore.png)

### Page 1 — Performance Overview (Online View)
![Page 1 Online View](docs/images/dashboard_page1_online.png)

### Page 2 — Customer and Product Insights
![Page 2 Customer and Product Insights](docs/images/dashboard_page2_customer_product.png)

---

## Business Problem

The raw data consisted of 6 flat CSV files with no documentation on how they related. The goals were to:
1. Understand how each file links together (keys and granularity).
2. Fix data-quality issues (text prices with `$` and commas, text dates, inconsistent casing, nulls).
3. Build a reliable relational model with enforced primary and foreign keys.
4. Present findings in an interactive dashboard built for business decision-making.

---

## Dataset Overview

| File | Rows | Columns | Encoding | Role |
|---|---:|---:|---|---|
| `Sales.csv` | 62,884 | 9 | UTF-8 | **Fact table:** order line items (`Order Number` + `Line Item`) |
| `Customers.csv` | 15,266 | 10 | `cp1252` | Dimension: demographics, location, birthday |
| `Products.csv` | 2,517 | 10 | UTF-8 | Dimension: product, brand, color, USD cost/price, category |
| `Stores.csv` | 67 | 5 | UTF-8 | Dimension: store location, square meters, open date (`StoreKey = 0` = Online) |
| `Exchange_Rates.csv` | 11,215 | 3 | UTF-8 | Daily exchange rates per currency vs USD |
| `Data_Dictionary.csv` | 37 | 3 | UTF-8 | Metadata only (not loaded into SQL Server) |

See [docs/data_dictionary.md](docs/data_dictionary.md) for all 37 field descriptions.

### Star Schema

```mermaid
erDiagram
    CUSTOMERS ||--o{ SALES : places
    PRODUCTS  ||--o{ SALES : "is sold in"
    STORES    ||--o{ SALES : processes
    EXCHANGE  ||--o{ SALES : "rate on Order_Date + Currency_Code"

    CUSTOMERS {
        int CustomerKey PK
        nvarchar Gender
        nvarchar City
        nvarchar Country
        date Birthday
    }
    PRODUCTS {
        int ProductKey PK
        nvarchar Product_Name
        nvarchar Brand
        decimal Unit_Cost_USD
        decimal Unit_Price_USD
        nvarchar Category
    }
    STORES {
        int StoreKey PK
        nvarchar Country
        nvarchar State
        float Square_Meters
        date Open_Date
    }
    EXCHANGE {
        date Date PK
        nvarchar Currency PK
        decimal Exchange
    }
    SALES {
        int Order_Number PK
        int Line_Item PK
        date Order_Date
        date Delivery_Date
        int CustomerKey FK
        int StoreKey FK
        int ProductKey FK
        int Quantity
        nvarchar Currency_Code
        bit Delivery_Missing_Flag
    }
```

- Zero duplicate primary keys in `Sales` and `Exchange`.
- Zero orphan foreign keys from `Sales` to `Customers`, `Products`, or `Stores`.
- Verified directly against `Sales.csv`: `Delivery Date` is present for **all 13,165 Online rows** (`StoreKey = 0`) and null for **all 49,719 In-Store rows** (`StoreKey != 0`).

---

## Analytics Pipeline

1. **Explore (Excel + Pandas):** Profiled shapes, encodings, nulls, duplicates, and foreign-key integrity.
2. **Clean (Pandas — [`python/01_clean_data.py`](python/01_clean_data.py)):**
   - Stripped `$`, thousands commas, and spaces from `Unit Cost USD` and `Unit Price USD` and cast to float.
   - Normalized ALL CAPS `City` names with `.str.title()`.
   - Handled missing `State Code` values (filled with `"Unknown"` — noted as Napoli, Italy in project notes).
   - Parsed `M/D/YYYY` text dates into proper dates across 4 tables.
   - Filled the Online store's null `Square Meters` with `0`.
   - Kept `Delivery Date` nulls and added `Delivery Missing Flag` (`1` = missing, `0` = present).
3. **Model (SQL Server + SSMS — [`sql/`](sql/)):**
   - Created `GlobalElectronics` with explicit data types (e.g., `Zip_Code` as `NVARCHAR(50)` instead of SSMS's mis-detected `smallint NOT NULL`).
   - Added primary keys and foreign keys (`FK_Sales_Customers`, `FK_Sales_Products`, `FK_Sales_Stores`, `FK_Sales_Exchange`).
4. **Analyze (SQL — [`sql/04_validation_queries.sql`](sql/04_validation_queries.sql), [`sql/05_analysis_queries.sql`](sql/05_analysis_queries.sql)):**
   - Validated referential integrity and channel-level delivery dates; added 7 business analysis queries covering country, channel, category, top customers, yearly trend, brand, and store performance.
5. **Visualize (Power BI + DAX — [`powerbi/`](powerbi/)):**
   - Connected directly to `GlobalElectronics` on SQL Server (`SQLEXPRESS`).
   - Built 2 interactive pages with 6 slicers (including both **Customer's Country** and **Store's Country** to reveal cross-border shopping), **InStore / Online** bookmark toggles, a **Clear all slicers** button, and page navigation.

See [docs/pipeline_overview.md](docs/pipeline_overview.md) and [docs/lessons_learned.md](docs/lessons_learned.md) for more detail.

---

## Key Findings (As Originally Built)

> **Important Revenue Caveat:** The headline figures below were produced by the dashboard's original `Revenue_USD` measure, which **divides** `Quantity × Unit_Price_USD` by `Exchange[Exchange]`. Because `Products[Unit_Price_USD]` is **already in USD**, dividing by the exchange rate likely **understates non-USD sales** (CAD, GBP, EUR, AUD). Fixing this formula will change revenue totals and may shift country/channel rankings. The recommended corrected DAX and SQL formulas are provided in [`powerbi/dax_measures.md`](powerbi/dax_measures.md) and [`sql/05_analysis_queries.sql`](sql/05_analysis_queries.sql).

### Headline Metrics (Original Dashboard)
- **Total Revenue:** ~$57.53M | **Orders:** 26,326 | **Customers:** 11,887 | **Avg Order Value:** ~$2,185 | **Quantity:** 197,757
- **Top Category:** Computers (~$19.93M) | **Top Brand:** Adventure Works | **Top Country:** United States (~$23.76M) | **Avg Customer Age:** 58

### Revenue by Store Country (Original SQL Query)
United States (~$23.76M), Online (~$11.67M), United Kingdom (~$7.49M), Germany (~$4.82M), Canada (~$2.75M), Italy (~$2.33M), Netherlands (~$1.81M), Australia (~$1.51M), France (~$1.40M).

### Revenue by Product Category (Page 2)
Computers (~$19.93M), Home Appliances (~$11.12M), Cameras and Camcorders (~$6.69M), Cell Phones (~$6.39M), TV and Video (~$6.15M), Audio (~$3.27M), Music/Movies/Audio Books (~$3.23M), Games and Toys (~$0.75M).

### Takeaways
1. **Concentration:** Under the original formula, the US accounts for ~41% of total revenue, Online is the second-largest channel (~20%), and France is the smallest market.
2. **Core driver:** Computers lead both revenue and profit.
3. **Demographics:** Gender split is nearly even (~49.2% Male / ~50.8% Female), and the **60+** age group is the largest spending segment.
4. **Seasonality:** Consistent dip in **Q2 / April** and peak in **Q4** across both channels.

---

## How to Reproduce

1. **Install Python dependencies and clean the raw data:**
   ```bash
   pip install -r requirements.txt
   python python/01_clean_data.py
   ```
   *(Make sure the 6 raw CSV files are placed in `data/raw/` first — see [`data/raw/README.md`](data/raw/README.md).)*

2. **Create and populate the SQL Server database (`GlobalElectronics`):**
   - Run `sql/01_create_database_and_tables.sql` in SSMS.
   - Import the 5 files from `data/clean/` into the matching tables (note: the exchange table is named `dbo.Exchange`).
   - Run `sql/02_primary_keys.sql`, `sql/03_foreign_keys.sql`, `sql/04_validation_queries.sql`, and `sql/05_analysis_queries.sql` in order.

3. **Open the Power BI dashboard:**
   - Open `powerbi/GadaElectronics.pbix` in Power BI Desktop.
   - Go to **Transform data → Data source settings → Change Source** and point the SQL Server instance from `SQLEXPRESS` to your own server.
   - Click **Refresh**.

---

## Repository Structure

```text
gada-electronics-sales-analytics/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── data/
│   ├── raw/                        # Original CSVs + source/license README
│   └── clean/                      # Output of python/01_clean_data.py
├── python/
│   ├── 01_clean_data.py            # Reproducible cleaning script
│   └── cleaning_stuff.ipynb        # Initial exploratory notebook
├── sql/
│   ├── 01_create_database_and_tables.sql
│   ├── 02_primary_keys.sql
│   ├── 03_foreign_keys.sql
│   ├── 04_validation_queries.sql
│   └── 05_analysis_queries.sql
├── powerbi/
│   ├── GadaElectronics.pbix        # 2-page interactive dashboard
│   ├── dax_measures.md             # DAX formulas (recommended + original)
│   └── model_notes.md              # Relationships, bookmarks, slicer design
└── docs/
    ├── images/                     # Dashboard screenshots
    ├── build_deck.py               # Slide-deck generator script
    ├── data_dictionary.md          # Field descriptions
    ├── pipeline_overview.md        # End-to-end architecture diagram
    └── lessons_learned.md          # Key beginner takeaways
```

---

## Known Limitations & Next Steps

- [ ] **Apply the `Revenue_USD` fix** in Power BI and re-publish updated figures/screenshots.
- [ ] Run **loss-making product analysis** (product-level margin, not just category totals).
- [ ] Analyze **currency impact** properly using the separate `Revenue_Local_Currency` measure.
- [ ] Perform **delivery-time analysis** on Online orders (`StoreKey = 0`, where `Delivery Date` is populated).
- [ ] Add **RFM customer segmentation** and deeper store-efficiency (`Revenue_Per_SqM`) analysis.
- [ ] Use a **fixed reference date** instead of `TODAY()` for `Customers[Age]` so ages remain reproducible.
- [ ] Standardize table column headers and number formatting (remove mixed Indian/international digit grouping).

---

## Author

- **Name:** Sai Gadwe
- **LinkedIn:** [linkedin.com/in/saigadwe](https://www.linkedin.com/in/saigadwe/)
- **Email:** [saigadwe369@gmail.com](mailto:saigadwe369@gmail.com)
- **License:** [MIT](LICENSE)
