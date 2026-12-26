# Raw Dataset

Place the 6 original CSV files for the **Global Electronics Retailer** dataset in this folder before running `python/01_clean_data.py`:

| File | Rows | Columns | Encoding | Description |
|---|---:|---:|---|---|
| `Sales.csv` | 62,884 | 9 | UTF-8 | Fact table: order line items |
| `Customers.csv` | 15,266 | 10 | `cp1252` | Customer demographics and location |
| `Products.csv` | 2,517 | 10 | UTF-8 | Product catalog with USD cost and price |
| `Stores.csv` | 67 | 5 | UTF-8 | Physical stores plus `StoreKey = 0` (Online) |
| `Exchange_Rates.csv` | 11,215 | 3 | UTF-8 | Daily exchange rates vs USD |
| `Data_Dictionary.csv` | 37 | 3 | UTF-8 | Field descriptions (metadata only, not loaded into SQL Server) |

> **License note:** Before making this repository public, check the license/terms of the original dataset source. If redistribution is restricted, keep these CSVs out of Git by uncommenting the `data/raw/*.csv` and `data/clean/*.csv` lines in `.gitignore` and add a download link here instead.

The cleaning script never modifies any file in `data/raw/`; it writes cleaned copies to `data/clean/`.
