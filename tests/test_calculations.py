import unittest
import pandas as pd
from src.calculations import add_measures

class CalculationTests(unittest.TestCase):
    def test_financial_measures_reconcile(self):
        d=pd.DataFrame({'Quantity':[2],'Unit_Price':[100.0],'Discount_Pct':[.1],'Unit_Cost':[60.0],'Shipping_Cost':[8.0],'Order_Date':pd.to_datetime(['2025-01-15'])})
        x=add_measures(d).iloc[0]
        self.assertAlmostEqual(x.Gross_Sales,200); self.assertAlmostEqual(x.Discount_Amount,20); self.assertAlmostEqual(x.Net_Sales,180); self.assertAlmostEqual(x.Estimated_Contribution_Profit,52)
    def test_zero_denominator_is_missing(self):
        d=pd.DataFrame({'Quantity':[1],'Unit_Price':[0.0],'Discount_Pct':[0.0],'Unit_Cost':[0.0],'Shipping_Cost':[0.0],'Order_Date':pd.to_datetime(['2025-01-15'])})
        self.assertTrue(pd.isna(add_measures(d).Estimated_Contribution_Margin.iloc[0]))
