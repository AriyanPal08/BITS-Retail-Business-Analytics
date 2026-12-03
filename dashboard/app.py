"""Interactive dashboard answering the five official management questions."""
from pathlib import Path
import sys
import json
import pandas as pd
import streamlit as st

# Streamlit Cloud executes this file from the dashboard directory. Add the
# repository root explicitly so the shared src package is importable there.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from styles import CSS
from components import (annual_sales, monthly_sales, seasonality_heatmap,
                        regional_scatter, regional_margin, category_contribution,
                        subcategory_contribution, discount_scatter, discount_band_profit)
from src.dashboard_data import filter_transactions
from src.analytics import summarize

DATA=ROOT/'Retail_Cleaned_Dataset.csv'
if not DATA.exists(): DATA=ROOT/'data'/'processed'/'Retail_Cleaned_Dataset.csv'
AUDIT=ROOT/'future_date_audit.json'
if not AUDIT.exists(): AUDIT=ROOT/'data'/'audit'/'future_date_audit.json'
if not AUDIT.exists(): AUDIT=ROOT/'reports'/'source_profile.json'

st.set_page_config(page_title='BITS Retail Business Intelligence',page_icon='📊',layout='wide')
st.markdown(CSS,unsafe_allow_html=True)

@st.cache_data
def load_data(path):
    d=pd.read_csv(path,parse_dates=['Order_Date'])
    d['Source_Year']=d.Source_Year.astype(int)
    return d

@st.cache_data
def load_audit(path):
    obj=json.loads(Path(path).read_text(encoding='utf-8'))
    return obj.get('future_date_audit',obj)

df=load_data(str(DATA)); audit=load_audit(str(AUDIT)) if AUDIT.exists() else {}
st.markdown('''
<section class="hero-shell">
  <div>
    <div class="hero-kicker">BITS Pilani Digital · Retail intelligence</div>
    <div class="hero-title"><span>See the story</span><br><em>behind the numbers.</em></div>
    <p class="hero-copy">A filterable view of sales, contribution, regional performance, product mix and discount signals across the 2024–2026 source files.</p>
  </div>
  <div class="hero-chip">Created by Ariyan Pal · 2025EB1100270</div>
</section>
''', unsafe_allow_html=True)
st.caption('Historical performance is evaluated as of 3 Dec 2026 · Currency: INR')

with st.sidebar:
    st.header('Filters')
    years=st.multiselect('Year',sorted(df.Source_Year.unique()),default=sorted(df.Source_Year.unique()))
    regions=st.multiselect('Region',sorted(df.Region.dropna().unique()),default=sorted(df.Region.dropna().unique()))
    categories=st.multiselect('Category',sorted(df.Category.dropna().unique()),default=sorted(df.Category.dropna().unique()))
    subcategory_options=sorted(df.loc[df.Category.isin(categories),'Subcategory'].dropna().unique()) if categories else []
    subcategories=st.multiselect('Subcategory',subcategory_options,default=subcategory_options)
    segments=st.multiselect('Customer segment',sorted(df.Customer_Segment.dropna().unique()),default=sorted(df.Customer_Segment.dropna().unique()))
    include_future=st.toggle('Include future-dated 2026 rows',value=False,help='These dates are present in the source workbook but fall after the 3 Dec 2026 review cutoff. Their provenance is not established.')

all_selected=filter_transactions(df,years,regions,categories,subcategories,segments,include_future=True)
f=filter_transactions(df,years,regions,categories,subcategories,segments,include_future=include_future)
if f.empty:
    st.warning('No rows match these filters. Select at least one year, region, category, subcategory and customer segment.')
    st.stop()

scope=('All selected supplied rows, including future-dated rows' if include_future else 'Historical/as-of-cutoff rows; future-dated rows excluded')
future_in_selection=all_selected.Date_Status_at_Review.eq('Future-dated after review date')
excluded_future=int(future_in_selection.sum()) if not include_future else 0
if include_future:
    st.warning('Future-dated rows are included in these views. They are shown as supplied data, not represented as observed historical performance.')
else:
    st.info(f'{scope}. {excluded_future} selected future-dated transactions are retained in the dataset and shown separately where relevant.')

sales=float(f.Net_Sales.sum()); contribution=float(f.Estimated_Contribution_Profit.sum())
margin=contribution/sales if sales else float('nan')
k=st.columns(4)
k[0].metric('Net sales',f'₹{sales:,.0f}')
k[1].metric('Estimated contribution profit',f'₹{contribution:,.0f}')
k[2].metric('Estimated contribution margin',f'{margin:.1%}' if pd.notna(margin) else 'n/a')
k[3].metric('Transactions in view',f'{len(f):,}')
st.caption(f'All cards and charts use the same filtered transaction rows. Scope: {scope}.')

s=summarize(f,include_future=include_future)
q1,q2,q3,q4,q5=st.tabs(['Q1 | Sales trend','Q2 | Region','Q3 | Product','Q4 | Discounts','Q5 | Decisions'])

with q1:
    st.subheader('How have sales changed from 2024 to 2026? Are there notable trends or seasonal patterns?')
    st.markdown('**Annual comparison** uses 2024 and 2025 source-file totals and 2026 through the review cutoff by default. The 2026 value is year-to-date, not a full-year actual. **Monthly patterns** show the within-year shape; the 2026 December cell covers only dates through 3 December unless the future-row toggle is on.')
    st.plotly_chart(annual_sales(f),use_container_width=True)
    st.plotly_chart(monthly_sales(f),use_container_width=True)
    st.plotly_chart(seasonality_heatmap(f),use_container_width=True)
    left,right=st.columns(2)
    left.markdown('**Year totals and coverage**')
    left.dataframe(s['annual'].style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Sales_Growth_Pct':'{:.1f}%','Estimated_Margin_Pct':'{:.1f}%'}),use_container_width=True,hide_index=True)
    right.markdown('**Like-for-like sales through 3 December**')
    right.dataframe(s['same_period'].style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Like_for_Like_Sales_Growth_Pct':'{:.1f}%','Estimated_Margin_Pct':'{:.1f}%'}),use_container_width=True,hide_index=True)
    st.caption('The heatmap and line chart are in INR lakh. 2026 values stop at 3 Dec by default. The future-dated 2026 records are available separately in the next tab and can be overlaid by enabling the sidebar toggle.')

with q2:
    st.subheader('Which regions generate the highest and lowest sales and profit? Does higher sales always mean higher profitability?')
    st.plotly_chart(regional_scatter(f),use_container_width=True)
    st.plotly_chart(regional_margin(f),use_container_width=True)
    r=s['region'].sort_values('Net_Sales',ascending=False).copy()
    r['Margin_Pct']=100*r.Margin_Pct
    r['Sales_Rank']=r.Net_Sales.rank(ascending=False,method='min').astype(int)
    r['Profit_Rank']=r.Estimated_Contribution_Profit.rank(ascending=False,method='min').astype(int)
    st.dataframe(r[['Region','Net_Sales','Estimated_Contribution_Profit','Margin_Pct','Transactions','Sales_Rank','Profit_Rank']].style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Margin_Pct':'{:.1f}%'}),use_container_width=True,hide_index=True)
    if len(r):
        highest_sales=r.iloc[0]; highest_profit=r.loc[r.Estimated_Contribution_Profit.idxmax()]
        st.info(f"Sales and profit top ranks {'align' if highest_sales.Region==highest_profit.Region else 'do not align'}: highest sales is {highest_sales.Region}; highest estimated contribution profit is {highest_profit.Region}. Margin rankings differ from sales rankings and should be read with product mix and volume in mind.")

with q3:
    st.subheader('Which product categories and subcategories contribute most and least to sales and profit?')
    st.plotly_chart(category_contribution(f),use_container_width=True)
    st.plotly_chart(subcategory_contribution(f),use_container_width=True)
    c=s['category'].copy();c['Sales_Share_Pct']=100*c.Net_Sales/c.Net_Sales.sum();c['Profit_Share_Pct']=100*c.Estimated_Contribution_Profit/c.Estimated_Contribution_Profit.sum()
    st.markdown('**Category concentration and margin**')
    st.dataframe(c.style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Margin_Pct':'{:.1f}%','Sales_Share_Pct':'{:.1f}%','Profit_Share_Pct':'{:.1f}%'}),use_container_width=True,hide_index=True)
    st.caption('Subcategory bars share a common INR-lakh scale and show sales and estimated contribution together. Hover for exact values. Category sales share and contribution margin are tabulated to expose concentration and margin differences.')

with q4:
    st.subheader('What relationship, if any, is visible between discounts, sales and profitability?')
    st.plotly_chart(discount_scatter(f),use_container_width=True)
    st.plotly_chart(discount_band_profit(f),use_container_width=True)
    band=s['discount_bands'].copy();band['Margin_Pct']=100*band.Margin_Pct
    st.dataframe(band.style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Margin_Pct':'{:.1f}%','Mean_Discount_Pct':'{:.1%}'}),use_container_width=True,hide_index=True)
    corr=f[['Discount_Pct','Net_Sales','Estimated_Contribution_Profit','Estimated_Contribution_Margin']].corr(method='pearson')
    st.write('Transaction-level Pearson correlations (descriptive, filtered rows)')
    st.dataframe(corr.round(3),use_container_width=True)
    st.caption('Scatter axes use the full observed margin range, including losses below zero. The discount-band profit chart includes a zero baseline and retains negative bands. Associations are not causal estimates; product, region, period, quantity and promotion selection may confound them.')

with q5:
    st.subheader('Based on your analysis, which two actions should management prioritize, and why?')
    st.markdown('### Three connected findings')
    a=s['annual']; same=s['same_period']; cats=s['category']; regions_summary=s['region']; bands=s['discount_bands']
    if 2024 in set(a.Source_Year) and 2025 in set(a.Source_Year):
        g=float(a.loc[a.Source_Year.eq(2025),'Sales_Growth_Pct'].iloc[0])
        st.markdown(f'1. **Sales scale and period caution.** The 2025 source-file total changed {g:+.1f}% from 2024. 2026 is partial at the review cutoff; its like-for-like sales change versus Jan 1-Dec 3, 2025 is {float(same.loc[same.Source_Year.eq(2026),"Like_for_Like_Sales_Growth_Pct"].iloc[0]):+.1f}%. This supports reporting observed growth, not forecasting a full 2026 year.')
    if len(cats):
        top=cats.sort_values('Net_Sales',ascending=False).iloc[0]; top_share=100*top.Net_Sales/cats.Net_Sales.sum(); best=cats.sort_values('Margin_Pct',ascending=False).iloc[0]
        st.markdown(f'2. **Portfolio concentration and margin trade-off.** {top.Category} contributes {top_share:.1f}% of filtered net sales at {top.Margin_Pct:.1f}% estimated margin; {best.Category} has the highest category margin ({best.Margin_Pct:.1f}%). Preserve the large revenue base while testing mix and margin opportunities.')
    high=bands.loc[bands.Discount_Band.eq('>20%')]
    high=high.iloc[0] if len(high) else None
    if high is not None:
        st.markdown(f'3. **Discount and regional review signals.** The >20% band has {int(high.Transactions):,} filtered transactions and INR {high.Estimated_Contribution_Profit:,.0f} estimated contribution ({high.Margin_Pct:.1f}% margin). The region with the lowest observed margin is {regions_summary.sort_values("Margin_Pct").iloc[0].Region} ({regions_summary.Margin_Pct.min():.1f}%). These signals prioritize investigation; they do not identify causes.')
    else:
        st.markdown(f'3. **Discount and regional review signals.** The selected rows contain no >20% discount transactions. The lowest-margin region is {regions_summary.sort_values("Margin_Pct").iloc[0].Region} ({regions_summary.Margin_Pct.min():.1f}%). No discount-band conclusion is drawn for this filtered subset.')
    st.markdown('### Two priority actions')
    if high is not None:
        rec1=f'In the selected rows this band contains {int(high.Transactions):,} transactions, INR {high.Net_Sales:,.0f} net sales and INR {high.Estimated_Contribution_Profit:,.0f} estimated contribution ({high.Margin_Pct:.1f}% margin).'
    else:
        rec1='No >20% discount observations remain under the current filters; validate the full-data signal before applying the guardrail.'
    st.markdown(f'1. **Pilot approval guardrails above 20% discount.** {rec1} Test against comparable products, regions and periods before expansion. Benefit: limit discounts that may erode contribution while measuring conversion and sales trade-offs. First investigate promotion eligibility, product baseline margin and repeat purchases. **KPI:** estimated contribution margin and contribution per order, with net-sales and conversion guardrails.')
    low=regions_summary.sort_values('Margin_Pct').iloc[0]
    st.markdown(f'2. **Diagnose {low.Region} regional economics before changing offers.** Its filtered estimated margin is {low.Margin_Pct:.1f}% on INR {low.Net_Sales:,.0f} sales and {int(low.Transactions):,} transactions. Decompose category, discount, shipping and order-size mix, then pilot one evidence-supported change. Benefit: target effort to the lowest-margin region. First test whether the gap persists among comparable products, customer segments and shipping lanes. **KPI:** regional estimated contribution margin and contribution per transaction, with sales and mix against a pre-pilot baseline.')
    st.caption('Both actions are proposed tests, not causal conclusions. Contribution profit is an estimate from supplied product cost and transaction shipping expense; it excludes other operating costs and taxes.')
    with st.expander('Future-dated source records and provenance'):
        if audit:
            st.write(f"The original 2026 workbook contains {audit.get('raw_future_rows','?')} rows after {audit.get('review_cutoff','2026-12-03')}; {audit.get('exact_duplicate_copies_among_future_rows','?')} exact repeated copy was removed with the other exact duplicates, leaving {audit.get('distinct_retained_future_rows','?')} unique future-dated rows in the cleaned dataset. Source workbook metadata creator: {audit.get('source_metadata',{}).get('creator','not available')}; created: {audit.get('source_metadata',{}).get('created','not available')}.")
            st.write(audit.get('provenance_assessment','Provenance is not established by the supplied guide.'))
            st.dataframe(pd.DataFrame(audit.get('dates',[])),use_container_width=True,hide_index=True)
        else:
            st.info('Future-date audit details are not available in the local package.')
    with st.expander('Measure definitions and validation'):
        st.markdown('Gross sales = Quantity × Unit_Price. Discount amount = gross sales × Discount_Pct. Net sales = gross sales − discount amount. Product cost = Quantity × Unit_Cost. Estimated contribution profit = net sales − product cost − transaction-level Shipping_Cost. Margin = estimated contribution profit ÷ net sales.')
        st.write(f'Filtered rows: {len(f):,}; all matched product/customer keys; row-level formulas reconcile. Future-dated 2026 records remain in the file with Date_Status_at_Review and are excluded by default.')

st.download_button('Download filtered rows',f.to_csv(index=False).encode('utf-8'),'Retail_Cleaned_Dataset_filtered.csv','text/csv')
st.markdown('<div class="dashboard-footer">Created by Ariyan Pal · 2025EB1100270 · BITS Pilani Digital</div>', unsafe_allow_html=True)
