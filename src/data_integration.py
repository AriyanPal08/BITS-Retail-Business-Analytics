"""Append annual transactions and enrich using validated many-to-one joins."""
import pandas as pd

def append_annual(datasets):
    schemas = {year: tuple(df.columns.drop("Source_Year")) for year, df in datasets.items()}
    if len(set(schemas.values())) != 1:
        raise ValueError(f"Annual schemas do not match: {schemas}")
    return pd.concat([datasets[y] for y in sorted(datasets)], ignore_index=True), schemas

def integrate_masters(transactions, products, customers):
    for name, df, key in [("products", products, "Product_ID"), ("customers", customers, "Customer_ID")]:
        if df[key].duplicated().any():
            raise ValueError(f"Duplicate {name} key(s): {df.loc[df[key].duplicated(False), key].tolist()}")
    result = transactions.merge(products, on="Product_ID", how="left", validate="many_to_one", indicator="Product_Match")
    result = result.merge(customers, on="Customer_ID", how="left", validate="many_to_one", indicator="Customer_Match")
    result["Product_Matched"] = result.pop("Product_Match").eq("both")
    result["Customer_Matched"] = result.pop("Customer_Match").eq("both")
    return result
