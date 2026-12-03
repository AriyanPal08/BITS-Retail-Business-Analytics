"""Shared dashboard filter logic, kept independent of the Streamlit UI."""
import pandas as pd
from src.analytics import historical_rows

def filter_transactions(df, years=None, regions=None, categories=None, subcategories=None,
                        customer_segments=None, include_future=False):
    out = df.copy() if include_future else historical_rows(df)
    for column, values in [('Source_Year', years), ('Region', regions), ('Category', categories),
                           ('Subcategory', subcategories), ('Customer_Segment', customer_segments)]:
        if values is not None:
            out = out.loc[out[column].isin(values)]
    return out.copy()
