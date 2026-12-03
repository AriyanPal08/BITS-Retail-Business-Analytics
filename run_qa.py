"""Final deliverable integrity checks and reproducible QA summary."""
from pathlib import Path
import importlib.util, json, py_compile, subprocess, sys
import pandas as pd
import openpyxl
from pypdf import PdfReader

root=Path(__file__).resolve().parent
csv=pd.read_csv(root/'data/processed/Retail_Cleaned_Dataset.csv')
logw=openpyxl.load_workbook(root/'reports/Data_Cleaning_Log.xlsx',read_only=True,data_only=True)
profile=json.loads((root/'reports/source_profile.json').read_text(encoding='utf-8'))
audit=json.loads((root/'data/audit/future_date_audit.json').read_text(encoding='utf-8'))
checks={}
checks['cleaned_csv_rows_1310']=len(csv)==1310
checks['future_rows_retained_and_flagged']=int(csv.Date_Status_at_Review.eq('Future-dated after review date').sum())==40
checks['future_source_audit_reconciles']=audit['raw_future_rows']==41 and audit['distinct_retained_future_rows']==40
checks['cleaning_log_has_eight_observed_entries']=logw['Cleaning Log'].max_row-2==8
checks['order_ids_unique']=csv.Order_ID.is_unique
checks['products_matched_all']=bool(csv.Product_Matched.all())
checks['customers_matched_all']=bool(csv.Customer_Matched.all())
checks['no_missing_values']=bool(csv.isna().sum().sum()==0)
checks['sales_formula_reconciles']=bool(((csv.Gross_Sales-csv.Discount_Amount-csv.Net_Sales).abs()<1e-8).all())
checks['contribution_formula_reconciles']=bool(((csv.Net_Sales-csv.Product_Cost-csv.Shipping_Cost-csv.Estimated_Contribution_Profit).abs()<1e-8).all())
pdf=PdfReader(str(root/'reports/ARIYAN PAL ROLL NO 2025EB1100270.pdf'))
checks['report_is_seven_pages']=len(pdf.pages)==7
nb_names=['Data_Preparation.ipynb','Exploratory_Analysis.ipynb','Business_Storytelling.ipynb']
nb_details={}
for name in nb_names:
    nb=json.loads((root/'notebooks'/name).read_text(encoding='utf-8'))
    code=[c for c in nb['cells'] if c['cell_type']=='code']
    nb_details[name]={'code_cells':len(code),'all_executed':bool(code) and all(c['execution_count'] is not None for c in code)}
checks['all_notebook_code_cells_executed']=all(x['all_executed'] for x in nb_details.values())
syntax_files=['dashboard/app.py','dashboard/components.py','dashboard/styles.py']
for f in syntax_files:py_compile.compile(str(root/f),doraise=True)
checks['dashboard_source_syntax_compiles']=True
checks['streamlit_installed']=bool(importlib.util.find_spec('streamlit'))
checks['plotly_installed']=bool(importlib.util.find_spec('plotly'))
test=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=root,text=True,capture_output=True)
checks['unit_tests_passed']=test.returncode==0
core_files=['dashboard/app.py','dashboard/components.py','dashboard/styles.py','src/analytics.py','src/dashboard_data.py','data/processed/Retail_Cleaned_Dataset.csv','data/audit/future_date_audit.json','notebooks/Data_Preparation.ipynb','notebooks/Exploratory_Analysis.ipynb','notebooks/Business_Storytelling.ipynb','reports/ARIYAN PAL ROLL NO 2025EB1100270.pdf','reports/Data_Cleaning_Log.xlsx','reports/source_profile.json','README.md','.gitignore','LICENSE']
checks['structured_core_files_exist']=all((root/f).is_file() for f in core_files)
result={'checks':checks,'passed':sum(bool(v) for k,v in checks.items() if k not in ('streamlit_installed','plotly_installed')),'total_checks':len(checks)-2,'failed_checks':[k for k,v in checks.items() if k not in ('streamlit_installed','plotly_installed') and not v],'test_output':test.stdout+'\n'+test.stderr,'source_rows':{str(y):profile['annual_sources'][f'BITS_Retail_{y}.xlsx']['rows'] for y in (2024,2025,2026)},'input_rows':profile['combined_before_cleaning'],'duplicate_copies_removed':profile['exact_duplicates_removed'],'output_rows':len(csv),'notebooks':nb_details,'report_pages':len(pdf.pages),'dashboard_runtime_available':checks['streamlit_installed'] and checks['plotly_installed']}
(root/'data/audit/qa_summary.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='test_output'},indent=2,ensure_ascii=False))
if result['failed_checks']:raise SystemExit(1)
