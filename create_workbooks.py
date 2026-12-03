"""Author the two Excel deliverables with XlsxWriter.

Artifact Tool XLSX export was attempted first but its runtime failed during
initialization (network fetch failure), so XlsxWriter is the available fallback.
"""
from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parent
df=pd.read_csv(ROOT/'data/processed/Retail_Cleaned_Dataset.csv',parse_dates=['Order_Date'])
log=pd.read_csv(ROOT/'data/audit/Data_Cleaning_Log.csv')
audit=json.loads((ROOT/'reports/source_profile.json').read_text(encoding='utf-8'))['future_date_audit']

def styles(wb):
    return {
      'title':wb.add_format({'bold':True,'font_size':16,'font_color':'white','bg_color':'#17324D','valign':'vcenter'}),
      'head':wb.add_format({'bold':True,'font_color':'white','bg_color':'#245472','text_wrap':True,'valign':'vcenter','border':0}),
      'money':wb.add_format({'num_format':'₹#,##0.00;[Red](₹#,##0.00)'}),
      'pct':wb.add_format({'num_format':'0.0%;[Red](0.0%)'}),
      'date':wb.add_format({'num_format':'dd-mmm-yyyy'}),
      'text':wb.add_format({'text_wrap':True,'valign':'top'}),
      'section':wb.add_format({'bold':True,'font_color':'#17324D','font_size':12,'bottom':1,'bottom_color':'#118A8A'}),
      'label':wb.add_format({'bold':True,'font_color':'#17324D'}),
    }

def export_dataset(path):
    wb=pd.ExcelWriter(path,engine='xlsxwriter',datetime_format='dd-mmm-yyyy',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':False}})
    df.to_excel(wb,sheet_name='Cleaned Transactions',index=False,startrow=1)
    book=wb.book; s=wb.sheets['Cleaned Transactions']; st=styles(book)
    s.merge_range(0,0,0,len(df.columns)-1,'BITS Retail · Integrated transaction dataset',st['title'])
    s.freeze_panes(2,0); s.autofilter(1,0,len(df),len(df.columns)-1); s.set_row(0,26); s.set_row(1,30)
    for j,col in enumerate(df.columns):
        s.write(1,j,col,st['head'])
        width=min(max(len(col)+2,14),34)
        if col in ('Product_Name','Category','Subcategory','Customer_Segment','Source_Category'): width=22
        if col in ('Order_ID','Customer_ID','Product_ID'): width=18
        s.set_column(j,j,width)
    for col in ['Gross_Sales','Discount_Amount','Net_Sales','Product_Cost','Estimated_Contribution_Profit','Unit_Price','Shipping_Cost','Unit_Cost']:
        idx=df.columns.get_loc(col);s.set_column(idx,idx,18,st['money'])
    s.set_column(df.columns.get_loc('Discount_Pct'),df.columns.get_loc('Discount_Pct'),14,st['pct'])
    s.set_column(df.columns.get_loc('Estimated_Contribution_Margin'),df.columns.get_loc('Estimated_Contribution_Margin'),20,st['pct'])
    s.set_column(df.columns.get_loc('Order_Date'),df.columns.get_loc('Order_Date'),16,st['date'])
    read=book.add_worksheet('Read Me'); read.hide_gridlines(2); read.set_column('A:A',30); read.set_column('B:B',105)
    read.merge_range('A1:B1','Dataset notes and measure definitions',st['title'])
    notes=[('Scope','Integrated retail transaction observations from the supplied 2024, 2025 and 2026 files.'),('Rows retained',f'{len(df):,} transaction rows after removing six exact duplicate copies.'),('Currency','INR, per Student Guide.'),('Gross_Sales','Quantity × Unit_Price (price before discount).'),('Discount_Amount','Gross_Sales × Discount_Pct; discount is a fraction, e.g., 0.10 = 10%.'),('Net_Sales','Gross_Sales − Discount_Amount.'),('Product_Cost','Quantity × Unit_Cost from Product_Master.'),('Estimated_Contribution_Profit','Net_Sales − Product_Cost − Shipping_Cost. Shipping_Cost is for the full transaction.'),('Estimated_Contribution_Margin','Estimated_Contribution_Profit ÷ Net_Sales; undefined where Net_Sales is zero.'),('Interpretation','Contribution estimate excludes other operating expenses and taxes; it is not audited net profit.'),('Data quality','Six exact duplicate transaction copies removed. Three master category labels standardized using product identity; original label preserved as Source_Category.'),('Future-date review',f"Review cutoff {audit['review_cutoff']}: {audit['raw_future_rows']} raw 2026 rows occur after the cutoff; two exact copies are removed overall, leaving {audit['distinct_retained_future_rows']} future-dated rows. These remain flagged and are excluded from historical summaries by default."),('Future-date provenance',audit['provenance_assessment']),('Join validation','Product and customer enrichment used left joins validated many-to-one; all retained rows matched.'),('Date coverage','The source file has future-dated 2026 transactions through Dec 28. Date coverage is not evidence of historical observation or complete daily coverage.'),('Source files','BITS_Retail_2024.xlsx, BITS_Retail_2025.xlsx, BITS_Retail_2026.xlsx, BITS_Retail_Master.xlsx, BITS_Retail_Student_Guide.xlsx.')]
    for r,(a,b) in enumerate(notes,2):read.write(r,0,a,st['label']);read.write(r,1,b,st['text']);read.set_row(r,34)
    audit_sheet=book.add_worksheet('Future Date Audit');audit_sheet.hide_gridlines(2);audit_sheet.set_column('A:A',22);audit_sheet.set_column('B:D',22)
    audit_sheet.merge_range('A1:D1','2026 source dates after review cutoff',st['title'])
    audit_sheet.write('A3','Review cutoff',st['label']);audit_sheet.write('B3',audit['review_cutoff'])
    audit_sheet.write('A4','Raw source rows after cutoff',st['label']);audit_sheet.write_number('B4',audit['raw_future_rows'])
    audit_sheet.write('A5','Exact duplicate copies among future rows',st['label']);audit_sheet.write_number('B5',audit['exact_duplicate_copies_among_future_rows'])
    audit_sheet.write('A6','Retained unique future rows',st['label']);audit_sheet.write_number('B6',audit['distinct_retained_future_rows'])
    future=df[df.Date_Status_at_Review.eq('Future-dated after review date')]
    audit_sheet.write('A7','Retained future net sales (INR)',st['label']);audit_sheet.write_number('B7',float(future.Net_Sales.sum()),st['money'])
    audit_sheet.write('C7','Retained future estimated contribution (INR)',st['label']);audit_sheet.write_number('D7',float(future.Estimated_Contribution_Profit.sum()),st['money'])
    audit_sheet.write_row('A9',['Date','Raw source rows','Retained unique rows','Retained net sales (INR)'],st['head'])
    detail=pd.DataFrame(audit['dates'])
    retained=future.groupby(future.Order_Date.dt.strftime('%Y-%m-%d')).agg(retained_rows=('Order_ID','size'),net_sales=('Net_Sales','sum')).reset_index(names='date')
    detail=detail.merge(retained,left_on='date',right_on='date',how='left').fillna({'retained_rows':0,'net_sales':0})
    for i,r in enumerate(detail.itertuples(index=False),9):
        audit_sheet.write(i,0,r.date);audit_sheet.write_number(i,1,int(r.source_rows));audit_sheet.write_number(i,2,int(r.retained_rows));audit_sheet.write_number(i,3,float(r.net_sales),st['money'])
    audit_sheet.set_column('A:A',18);audit_sheet.set_column('B:C',22);audit_sheet.set_column('D:D',28)
    audit_sheet.merge_range(32,0,34,3,audit['provenance_assessment'],st['text'])
    wb.close()

def export_log(path):
    wb=pd.ExcelWriter(path,engine='xlsxwriter',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':False}})
    log.to_excel(wb,sheet_name='Cleaning Log',index=False,startrow=1)
    book=wb.book;s=wb.sheets['Cleaning Log'];st=styles(book)
    s.merge_range(0,0,0,len(log.columns)-1,'BITS Retail · Data preparation audit log',st['title'])
    s.freeze_panes(2,0);s.autofilter(1,0,len(log),len(log.columns)-1);s.set_row(0,26);s.set_row(1,32)
    for j,col in enumerate(log.columns):
        s.write(1,j,col,st['head']);s.set_column(j,j,min(max(len(col)+2,16),48))
    for j,col in enumerate(log.columns):
        if col in ['Issue_Description','Original_Condition','Action_Taken','Justification','Validation_Method','Validation_Result']:
            s.set_column(j,j,44,st['text'])
    for r in range(2,len(log)+2):s.set_row(r,62)
    wb.close()

write_status=[]
for out in [ROOT/'Retail_Cleaned_Dataset.xlsx',ROOT/'data/processed/Retail_Cleaned_Dataset.xlsx']:
    out.parent.mkdir(parents=True,exist_ok=True)
    try:
        export_dataset(out);write_status.append(f'WROTE {out.relative_to(ROOT)}')
    except PermissionError:
        # A reviewer may have the redundant processed workbook open in Excel.
        # Keep that open file intact; the root workbook above is the canonical
        # refreshed deliverable and the CSV remains reproducibly refreshed.
        write_status.append(f'LOCKED, PRESERVED EXISTING FILE {out.relative_to(ROOT)}')
for out in [ROOT/'Data_Cleaning_Log.xlsx',ROOT/'reports/Data_Cleaning_Log.xlsx']:
    try:
        export_log(out);write_status.append(f'WROTE {out.relative_to(ROOT)}')
    except PermissionError:
        write_status.append(f'LOCKED, PRESERVED EXISTING FILE {out.relative_to(ROOT)}')
print(f'Dataset rows={len(df):,}; cleaning entries={len(log)}')
print('\n'.join(write_status))
