"""Conservative data quality handling: retain source observations by default."""
import pandas as pd

def normalize_types(transactions):
    df = transactions.copy()
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
    for col in ["Quantity", "Unit_Price", "Discount_Pct", "Shipping_Cost"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df

def exact_duplicate_mask(df):
    return df.duplicated(keep="first")
