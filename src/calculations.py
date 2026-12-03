"""Business measures based on the Student Guide definitions."""
import numpy as np
import pandas as pd
from src.config import REVIEW_CUTOFF

def add_measures(df):
    out = df.copy()
    out["Gross_Sales"] = out["Quantity"] * out["Unit_Price"]
    out["Discount_Amount"] = out["Gross_Sales"] * out["Discount_Pct"]
    out["Net_Sales"] = out["Gross_Sales"] - out["Discount_Amount"]
    out["Product_Cost"] = out["Quantity"] * out["Unit_Cost"]
    out["Estimated_Contribution_Profit"] = out["Net_Sales"] - out["Product_Cost"] - out["Shipping_Cost"]
    out["Estimated_Contribution_Margin"] = np.where(out["Net_Sales"].ne(0), out["Estimated_Contribution_Profit"] / out["Net_Sales"], np.nan)
    out["Order_Month"] = out["Order_Date"].dt.month
    out["Year_Month"] = out["Order_Date"].dt.to_period("M").astype(str)
    out["Date_Status_at_Review"] = np.where(out["Order_Date"].gt(pd.Timestamp(REVIEW_CUTOFF)), "Future-dated after review date", "On or before review date")
    out["Discount_Band"] = np.select(
        [out["Discount_Pct"].eq(0), out["Discount_Pct"].le(.10), out["Discount_Pct"].le(.20), out["Discount_Pct"].gt(.20)],
        ["0%", ">0-10%", ">10-20%", ">20%"], default="Unavailable")
    return out
