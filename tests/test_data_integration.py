import unittest
import pandas as pd
from src.data_integration import append_annual,integrate_masters

class IntegrationTests(unittest.TestCase):
    def test_append_and_many_to_one_enrichment(self):
        a=pd.DataFrame({'Order_ID':['A'],'Product_ID':['P'],'Customer_ID':['C'],'Source_Year':[2024]})
        b=pd.DataFrame({'Order_ID':['B'],'Product_ID':['P'],'Customer_ID':['C'],'Source_Year':[2025]})
        stacked,_=append_annual({2024:a,2025:b})
        result=integrate_masters(stacked,pd.DataFrame({'Product_ID':['P'],'Category':['Technology']}),pd.DataFrame({'Customer_ID':['C'],'Customer_Segment':['Consumer']}))
        self.assertEqual(len(result),2);self.assertTrue(result.Product_Matched.all());self.assertTrue(result.Customer_Matched.all())
    def test_duplicate_master_keys_rejected(self):
        t=pd.DataFrame({'Order_ID':['A'],'Product_ID':['P'],'Customer_ID':['C']})
        with self.assertRaises(ValueError):integrate_masters(t,pd.DataFrame({'Product_ID':['P','P']}),pd.DataFrame({'Customer_ID':['C']}))
