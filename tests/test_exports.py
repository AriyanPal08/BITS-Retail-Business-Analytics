import unittest
from pathlib import Path
import pandas as pd
import openpyxl
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
class ExportTests(unittest.TestCase):
    def test_cleaned_csv_has_expected_rows_and_columns(self):
        d=pd.read_csv(ROOT/'data/processed/Retail_Cleaned_Dataset.csv')
        self.assertEqual(len(d),1310)
        self.assertTrue(d.Order_ID.is_unique)
        self.assertTrue(d.Product_Matched.all());self.assertTrue(d.Customer_Matched.all())
    def test_cleaning_log_workbook_has_eight_observed_entries(self):
        w=openpyxl.load_workbook(ROOT/'reports/Data_Cleaning_Log.xlsx',read_only=True,data_only=True)
        self.assertEqual(w['Cleaning Log'].max_row-2,8)
    def test_report_has_requested_name_and_seven_pages(self):
        path=ROOT/'reports/ARIYAN PAL ROLL NO 2025EB1100270.pdf'
        self.assertTrue(path.is_file());self.assertEqual(len(PdfReader(str(path)).pages),7)
