"""
Gada Electronics International — Data Cleaning Script
-----------------------------------------------------
Reads the 5 raw CSV files from data/raw/, applies one focused cleaning
function per data-quality issue, prints verification checks, and writes
*_clean.csv files to data/clean/. Raw files are never modified.

Usage:
    python python/01_clean_data.py
"""

from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
CLEAN_DIR = ROOT_DIR / "data" / "clean"


def parse_usd_price(series: pd.Series) -> pd.Series:
    """Fix #1: Strip '$', thousands commas, and spaces; cast to float."""
    cleaned = (
        series.astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    return cleaned.astype(float)


def parse_mdy_date(series: pd.Series) -> pd.Series:
    """Fix #4: Parse dates stored as M/D/YYYY text into datetime."""
    return pd.to_datetime(series, format="%m/%d/%Y", errors="coerce")


def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Unit Cost USD"] = parse_usd_price(df["Unit Cost USD"])
    df["Unit Price USD"] = parse_usd_price(df["Unit Price USD"])
    print(f"[Products] shape={df.shape}, nulls={df.isna().sum().sum()}")
    return df


def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Fix #2: Normalize ALL CAPS city names
    df["City"] = df["City"].astype(str).str.title()
    # Fix #3: Fill null State Code values (noted as Napoli, Italy) with "Unknown"
    null_states = df["State Code"].isna().sum()
    df["State Code"] = df["State Code"].fillna("Unknown")
    # Fix #4: Parse Birthday dates
    df["Birthday"] = parse_mdy_date(df["Birthday"])
    print(
        f"[Customers] shape={df.shape}, filled State Code nulls={null_states}, "
        f"remaining nulls={df.isna().sum().sum()}"
    )
    return df


def clean_stores(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Fix #5: Fill null Square Meters (Online store, StoreKey = 0) with 0
    null_sqm = df["Square Meters"].isna().sum()
    df["Square Meters"] = df["Square Meters"].fillna(0)
    # Fix #4: Parse Open Date
    df["Open Date"] = parse_mdy_date(df["Open Date"])
    print(
        f"[Stores] shape={df.shape}, filled Square Meters nulls={null_sqm}, "
        f"remaining nulls={df.isna().sum().sum()}"
    )
    return df


def clean_exchange_rates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Fix #4: Parse Date
    df["Date"] = parse_mdy_date(df["Date"])
    dupes = df.duplicated(subset=["Date", "Currency"]).sum()
    print(f"[Exchange_Rates] shape={df.shape}, PK duplicates={dupes}, nulls={df.isna().sum().sum()}")
    return df


def clean_sales(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Fix #4: Parse Order Date and Delivery Date
    df["Order Date"] = parse_mdy_date(df["Order Date"])
    df["Delivery Date"] = parse_mdy_date(df["Delivery Date"])
    # Fix #6: Keep Delivery Date nulls; add flag (1 = missing, 0 = present)
    df["Delivery Missing Flag"] = df["Delivery Date"].isna().astype(int)

    dupes = df.duplicated(subset=["Order Number", "Line Item"]).sum()
    missing_delivery = int(df["Delivery Missing Flag"].sum())
    online_rows = int((df["StoreKey"] == 0).sum())
    print(
        f"[Sales] shape={df.shape}, PK duplicates={dupes}, "
        f"missing Delivery Date={missing_delivery}, online rows (StoreKey=0)={online_rows}"
    )
    return df


def check_referential_integrity(
    sales: pd.DataFrame,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    stores: pd.DataFrame,
) -> None:
    orphan_customers = (~sales["CustomerKey"].isin(customers["CustomerKey"])).sum()
    orphan_products = (~sales["ProductKey"].isin(products["ProductKey"])).sum()
    orphan_stores = (~sales["StoreKey"].isin(stores["StoreKey"])).sum()
    print(
        "[Integrity] "
        f"orphan CustomerKey={orphan_customers}, "
        f"orphan ProductKey={orphan_products}, "
        f"orphan StoreKey={orphan_stores}"
    )


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)

    # Customers.csv uses cp1252 encoding; all other CSVs use UTF-8
    products = clean_products(pd.read_csv(RAW_DIR / "Products.csv", encoding="utf-8"))
    customers = clean_customers(pd.read_csv(RAW_DIR / "Customers.csv", encoding="cp1252"))
    stores = clean_stores(pd.read_csv(RAW_DIR / "Stores.csv", encoding="utf-8"))
    exchange = clean_exchange_rates(pd.read_csv(RAW_DIR / "Exchange_Rates.csv", encoding="utf-8"))
    sales = clean_sales(pd.read_csv(RAW_DIR / "Sales.csv", encoding="utf-8"))

    check_referential_integrity(sales, customers, products, stores)

    # Check Delivery Date presence by channel (Online vs In-Store)
    delivery_check = sales.groupby(sales["StoreKey"] == 0)["Delivery Date"].agg(
        total="size",
        present="count",
        missing=lambda s: int(s.isna().sum()),
    )
    delivery_check.index = ["In-Store (StoreKey != 0)", "Online (StoreKey = 0)"]
    print("\n[Delivery Date Check by Channel]")
    print(delivery_check)

    # Write cleaned CSVs (ISO YYYY-MM-DD dates)
    products.to_csv(CLEAN_DIR / "Products_clean.csv", index=False, encoding="utf-8")
    customers.to_csv(CLEAN_DIR / "Customers_clean.csv", index=False, encoding="cp1252")
    stores.to_csv(CLEAN_DIR / "Stores_clean.csv", index=False, encoding="utf-8")
    exchange.to_csv(CLEAN_DIR / "Exchange_Rates_clean.csv", index=False, encoding="utf-8")
    sales.to_csv(CLEAN_DIR / "Sales_clean.csv", index=False, encoding="utf-8")

    print(f"\nDone. Clean CSVs written to: {CLEAN_DIR}")


if __name__ == "__main__":
    main()
