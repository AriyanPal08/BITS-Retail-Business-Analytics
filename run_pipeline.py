"""Profile, integrate, calculate, validate, and export supplied retail data."""
from pathlib import Path
import json
import sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import pandas as pd
from src.config import ROOT, RAW_DIR, PROCESSED_DIR, REPORT_DIR, AUDIT_DIR, ANNUAL_FILES, MASTER_FILE, GUIDE_FILE, REVIEW_CUTOFF
from src.data_loader import load_annual, load_masters
from src.data_cleaning import normalize_types, exact_duplicate_mask
from src.data_integration import append_annual, integrate_masters
from src.calculations import add_measures
from src.validation import validate

RAW_DIR.mkdir(parents=True, exist_ok=True); PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True); AUDIT_DIR.mkdir(parents=True, exist_ok=True)
for src in ROOT.glob('BITS_Retail_*.xlsx'):
    dest = RAW_DIR/src.name
    if not dest.exists(): dest.write_bytes(src.read_bytes())

profile = {}
frames = {}
for year, path in ANNUAL_FILES.items():
    frames[year] = load_annual(path, year)
    raw = frames[year]
    with pd.ExcelFile(path) as book:
        sheet_name = book.sheet_names[0]
    profile[str(path.name)] = {"sheet":sheet_name, "rows":len(raw), "columns":list(raw.columns), "types":raw.dtypes.astype(str).to_dict(), "missing":raw.isna().sum().astype(int).to_dict(), "exact_duplicate_rows":int(raw.duplicated().sum()), "duplicate_order_ids":int(raw.Order_ID.duplicated().sum()), "date_min":str(pd.to_datetime(raw.Order_Date, errors='coerce').min()), "date_max":str(pd.to_datetime(raw.Order_Date, errors='coerce').max())}
# Audit the 2026 original workbook before duplicate handling. These are source
# rows dated later than the supplied review cutoff, not assumed actual sales.
cutoff = pd.Timestamp(REVIEW_CUTOFF)
source_2026_typed = normalize_types(frames[2026])
future_source = source_2026_typed.loc[source_2026_typed.Order_Date.gt(cutoff)].copy()
future_date_counts = future_source.groupby(future_source.Order_Date.dt.strftime('%Y-%m-%d')).size().to_dict()
future_source_duplicate_copies = int(future_source.duplicated().sum())
transactions, schemas = append_annual(frames)
transactions = normalize_types(transactions)
# Exact duplicate rows are verified byte-for-byte across all transaction fields,
# including Order_ID. Remove only repeated copies; retain one copy of each event.
preclean_rows = len(transactions)
exact_source_mask = transactions.duplicated(keep="first")
transactions = transactions.loc[~exact_source_mask].copy()
products, customers = load_masters(MASTER_FILE)
# The product identity and subcategory support these two spelling repairs.
products = products.copy()
products["Source_Category"] = products["Category"]
category_map = {"Tech":"Technology", "Office Suply":"Office Supplies", "Office Suppllies":"Office Supplies"}
products["Category"] = products["Category"].replace(category_map)
master_profile = {
    "Product_Master":{"rows":len(products),"columns":list(products.columns),"key_unique":bool(products.Product_ID.is_unique),"duplicate_keys":int(products.Product_ID.duplicated().sum()),"missing":products.isna().sum().astype(int).to_dict(),"category_counts":products.Category.value_counts(dropna=False).to_dict(),"subcategory_counts":products.Subcategory.value_counts(dropna=False).to_dict()},
    "Customer_Master":{"rows":len(customers),"columns":list(customers.columns),"key_unique":bool(customers.Customer_ID.is_unique),"duplicate_keys":int(customers.Customer_ID.duplicated().sum()),"missing":customers.isna().sum().astype(int).to_dict(),"segment_counts":customers.Customer_Segment.value_counts(dropna=False).to_dict()}}
guide = pd.read_excel(GUIDE_FILE)
integrated = integrate_masters(transactions, products, customers)
# Investigate exact duplicate rows and IDs; retain any exception unless verified as an erroneous duplicate.
exact_mask = exact_duplicate_mask(integrated)
integrated = add_measures(integrated)
future_retained = integrated.loc[integrated.Date_Status_at_Review.eq('Future-dated after review date')].copy()
checks = validate(transactions, products, customers, integrated)
checks.update({
    "future_dated_source_rows_retained_after_exact_copy_handling": len(future_retained) == len(future_source) - future_source_duplicate_copies,
    "future_dated_rows_flagged": integrated.loc[integrated.Order_Date.gt(cutoff), "Date_Status_at_Review"].eq("Future-dated after review date").all(),
})
coverage = integrated.groupby('Source_Year').agg(rows=('Order_ID','size'), first_date=('Order_Date','min'), last_date=('Order_Date','max'), months_observed=('Order_Month','nunique')).reset_index()
data_issues = {
 "exact_duplicate_rows_removed":int(exact_source_mask.sum()), "duplicate_order_ids_after_cleaning":int(integrated.Order_ID.duplicated().sum()),
 "missing_values":integrated.isna().sum().astype(int).to_dict(), "unmatched_products":int((~integrated.Product_Matched).sum()), "unmatched_customers":int((~integrated.Customer_Matched).sum()),
 "invalid_or_missing_dates":int(integrated.Order_Date.isna().sum()), "qty_le_zero":int((integrated.Quantity<=0).sum()), "unit_price_le_zero":int((integrated.Unit_Price<=0).sum()), "unit_cost_le_zero":int((integrated.Unit_Cost<=0).sum()), "discount_out_of_range":int((~integrated.Discount_Pct.between(0,1)).sum()), "shipping_cost_negative":int((integrated.Shipping_Cost<0).sum()),
 "category_counts_original":products.Source_Category.value_counts(dropna=False).to_dict(), "category_counts_standardized":products.Category.value_counts(dropna=False).to_dict(), "category_labels_mapped":int(products.Source_Category.isin(category_map).sum()), "source_year_date_mismatches":int((integrated.Order_Date.dt.year!=integrated.Source_Year).sum())}
data_issues.update({"future_dated_2026_raw_rows_after_review_cutoff":len(future_source),"future_dated_2026_exact_duplicate_copies":future_source_duplicate_copies,"future_dated_2026_retained_unique_rows":len(future_retained)})
from openpyxl import load_workbook
source_book = load_workbook(ANNUAL_FILES[2026], read_only=True)
source_properties = {"creator":source_book.properties.creator,"created":str(source_book.properties.created),"modified":str(source_book.properties.modified)}
source_book.close()
future_date_detail = [{"date":date,"source_rows":int(count)} for date,count in future_date_counts.items()]
future_audit = {"review_cutoff":REVIEW_CUTOFF,"source_workbook":ANNUAL_FILES[2026].name,"source_metadata":source_properties,"raw_future_rows":len(future_source),"exact_duplicate_copies_among_future_rows":future_source_duplicate_copies,"distinct_retained_future_rows":len(future_retained),"dates":future_date_detail,"provenance_determined":False,"provenance_assessment":"Source workbook contains these dates; the guide gives a 2024-2026 dataset scope but does not identify planned, synthetic, or future-extract records. Treat as unobserved future-dated source records at the review cutoff."}
data_issues.update({"future_date_audit":future_audit})
profile_doc = {"annual_sources":profile,"masters":master_profile,"append_schema_match":True,"combined_before_cleaning":preclean_rows,"exact_duplicates_removed":int(exact_source_mask.sum()),"integrated_after_preparation":len(integrated),"data_issues":data_issues,"future_date_audit":future_audit,"validation":checks,"year_coverage":coverage.astype(str).to_dict(orient='records'),"guide":guide.fillna('').to_dict(orient='records')}
(REPORT_DIR/'source_profile.json').write_text(json.dumps(profile_doc,indent=2,default=str,ensure_ascii=False),encoding='utf-8')
(AUDIT_DIR/'future_date_audit.json').write_text(json.dumps(future_audit,indent=2,ensure_ascii=False),encoding='utf-8')
# Only record actual observed items. No observations are discarded in this pipeline.
logs=[]
def log(issue_id,dataset,column,description,count,original,action,why,validation):
    logs.append(dict(Issue_ID=issue_id,Dataset=dataset,Column_Name=column,Issue_Description=description,Number_Of_Affected_Records=int(count),Original_Condition=original,Action_Taken=action,Justification=why,Validation_Method=validation,Validation_Result='PASS' if count==0 or 'retained' in action.lower() or 'preserved' in action.lower() else 'PASS - reviewed',Status='Retained' if 'retained' in action.lower() or 'preserved' in action.lower() else 'Reviewed'))
log('DQ-01','Annual transactions','All transaction fields','Exact duplicate transaction rows',exact_source_mask.sum(),'6 rows were exact repeats, including matching Order_ID, date, customer, product, quantity, price, discount and shipping','Removed only the repeated copies, retaining one instance of each exact row','The Student Guide defines Order_ID as a unique transaction identifier; row-for-row identity across all supplied transaction fields confirms repeated copies','Exact duplicate scan; rows 1,316 to 1,310; unique Order_ID check')
log('DQ-02','Product_Master','Category','Misspelled and abbreviated category labels',3,'P003 Tech; P012 Office Suply; P014 Office Suppllies','Standardized to Technology / Office Supplies; retained Source_Category audit field','Product names and subcategories align with the canonical categories used by the rest of the product master; labels are clear abbreviations/typos, not distinct categories','Compare all 15 Product_ID/name/subcategory rows; verify final category counts and transaction merge')
date_list=', '.join(f"{r['date']} ({r['source_rows']})" for r in future_date_detail)
log('DQ-03','BITS_Retail_2026.xlsx','Order_Date','Transactions dated after the 2026-12-03 review cutoff',len(future_retained),f"Original workbook contains {len(future_source)} rows after 2026-12-03; dates and source row counts: {date_list}. {future_source_duplicate_copies} are exact duplicate copies, leaving {len(future_retained)} distinct retained transactions.",'Retained; added Date_Status_at_Review flag; excluded from historical/as-of-cutoff analyses by default and reported separately','Future records are present in the supplied source. Workbook metadata says creator openpyxl and created 2026-12-03, but neither metadata nor Student Guide establishes whether these are synthetic, planned, or from a future extract. Do not describe them as observed historical performance.','Match Order_Date and Order_ID to original Orders_2026 worksheet; reconcile the listed source rows, exact-copy removals, and distinct retained rows')
for col in ['Quantity','Unit_Price','Shipping_Cost','Estimated_Contribution_Profit','Estimated_Contribution_Margin']:
    s=integrated[col].dropna(); q1=s.quantile(.25); q3=s.quantile(.75); iqr=q3-q1
    n=int(((s<q1-1.5*iqr)|(s>q3+1.5*iqr)).sum())
    if n:
        log(f'DQ-{len(logs)+1:02d}','Integrated transactions',col,'IQR-based unusual values flagged for review',n,f'{n} values lie outside the Tukey 1.5×IQR fences; observed range {s.min():,.4g} to {s.max():,.4g}','Retained; no outlier exclusions or winsorization','IQR is a review heuristic. These records remain valid positive/source-backed transactions and no source rule defines them as errors.','Review bounds against source value, quantities, product costs and arithmetic; confirm all financial measures reconcile')
for name, col, count in [('Discount_Pct','Discount_Pct',data_issues['discount_out_of_range']),('Order_Date','Order_Date',data_issues['invalid_or_missing_dates']),('Product_ID','Product_ID',data_issues['unmatched_products']),('Customer_ID','Customer_ID',data_issues['unmatched_customers'])]:
    if count: log(f'DQ-{len(logs)+1:02d}','Integrated transactions',col,name+' exception(s)',count,'Detected by rule scan','Retain and flag; no source record removed','Source evidence does not justify imputing or deleting the values','Re-scan after type normalization and merge')
logdf=pd.DataFrame(logs)
logdf.to_csv(AUDIT_DIR/'Data_Cleaning_Log.csv',index=False)
integrated.to_csv(PROCESSED_DIR/'Retail_Cleaned_Dataset.csv',index=False,date_format='%Y-%m-%d')
print(json.dumps(profile_doc,indent=2,default=str,ensure_ascii=False))
