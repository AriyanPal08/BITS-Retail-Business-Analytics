import unittest
import pandas as pd
from src.validation import validate

class ValidationTests(unittest.TestCase):
    def test_reconciled_result(self):
        t=pd.DataFrame({'Order_ID':['A']}); p=pd.DataFrame({'Product_ID':['P']}); c=pd.DataFrame({'Customer_ID':['C']})
        i=pd.DataFrame({'Order_ID':['A'],'Product_Matched':[True],'Customer_Matched':[True],'Gross_Sales':[100.0],'Discount_Amount':[10.0],'Net_Sales':[90.0],'Product_Cost':[40.0],'Shipping_Cost':[5.0],'Estimated_Contribution_Profit':[45.0],'Order_Date':pd.to_datetime(['2025-01-01']),'Date_Status_at_Review':['On or before review date']})
        self.assertTrue(all(validate(t,p,c,i).values()))
