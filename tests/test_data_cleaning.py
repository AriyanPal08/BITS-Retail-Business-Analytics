import unittest
import pandas as pd
from src.data_cleaning import normalize_types,exact_duplicate_mask

class CleaningTests(unittest.TestCase):
    def test_dates_and_numbers_parse(self):
        df=normalize_types(pd.DataFrame({'Order_Date':['2026-01-03'],'Quantity':['2'],'Unit_Price':['12.5'],'Discount_Pct':['.1'],'Shipping_Cost':['5']}))
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(df.Order_Date)); self.assertEqual(df.Quantity.iloc[0],2)
    def test_exact_copy_detected(self):
        df=pd.DataFrame({'Order_ID':['A','A'],'Quantity':[1,1]})
        self.assertEqual(int(exact_duplicate_mask(df).sum()),1)
