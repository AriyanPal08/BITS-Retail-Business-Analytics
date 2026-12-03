import json, unittest
from pathlib import Path
import pandas as pd
from src.dashboard_data import filter_transactions
ROOT=Path(__file__).resolve().parents[1]
class TemporalDashboardTests(unittest.TestCase):
 def test_source_future_audit_and_retention(self):
  profile=json.loads((ROOT/'data/audit/future_date_audit.json').read_text(encoding='utf-8'))
  self.assertEqual(profile['raw_future_rows'],41);self.assertEqual(profile['exact_duplicate_copies_among_future_rows'],1);self.assertEqual(profile['distinct_retained_future_rows'],40);self.assertEqual(len(profile['dates']),21)
  d=pd.read_csv(ROOT/'data/processed/Retail_Cleaned_Dataset.csv')
  self.assertEqual(int(d.Date_Status_at_Review.eq('Future-dated after review date').sum()),40)
 def test_filters_and_historical_default(self):
  d=pd.read_csv(ROOT/'data/processed/Retail_Cleaned_Dataset.csv')
  f=filter_transactions(d,years=[2026],regions=['West'],categories=['Technology'],subcategories=['Phones'],customer_segments=['Consumer'])
  self.assertTrue((f.Source_Year==2026).all());self.assertTrue((f.Region=='West').all());self.assertTrue((f.Category=='Technology').all());self.assertTrue((f.Subcategory=='Phones').all());self.assertTrue((f.Customer_Segment=='Consumer').all());self.assertTrue(f.Date_Status_at_Review.ne('Future-dated after review date').all())
  allrows=filter_transactions(d,years=[2026],include_future=True)
  self.assertEqual(int(allrows.Date_Status_at_Review.eq('Future-dated after review date').sum()),40)
