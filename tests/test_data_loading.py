import unittest
from pathlib import Path
from src.data_loader import load_annual, load_masters
from src.config import ROOT

class LoadingTests(unittest.TestCase):
    def test_annual_schemas_match(self):
        cols=[tuple(load_annual(ROOT/'data'/'raw'/f'BITS_Retail_{y}.xlsx',y).columns.drop('Source_Year')) for y in (2024,2025,2026)]
        self.assertEqual(cols[0],cols[1]); self.assertEqual(cols[1],cols[2])
    def test_master_sheets_load(self):
        p,c=load_masters(ROOT/'data'/'raw'/'BITS_Retail_Master.xlsx')
        self.assertIn('Product_ID',p); self.assertIn('Customer_ID',c)
