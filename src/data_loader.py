"""Read authoritative workbook sources without modifying them."""
import pandas as pd

def load_annual(path, year):
    with pd.ExcelFile(path) as book:
        if len(book.sheet_names) != 1:
            raise ValueError(f"Expected one transaction sheet in {path}; found {book.sheet_names}")
        sheet_name = book.sheet_names[0]
    df = pd.read_excel(path, sheet_name=sheet_name)
    df["Source_Year"] = year
    return df

def load_masters(path):
    product = pd.read_excel(path, sheet_name="Product_Master")
    customer = pd.read_excel(path, sheet_name="Customer_Master")
    return product, customer
