"""Interactive dashboard answering the five official management questions."""
from pathlib import Path
import sys
import json
from html import escape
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
hero_copy, hero_art = st.columns([1.15, .85])
with hero_copy:
    st.markdown('''
    <section class="hero-copy-block">
      <div class="hero-kicker"><span class="live-dot"></span> BITS PILANI DIGITAL &nbsp; / &nbsp; RETAIL INTELLIGENCE</div>
      <h1 class="hero-title">See the story<br><em>behind the numbers.</em></h1>
      <p class="hero-copy">A closer read of sales, contribution, regional performance, product mix and discount signals across the 2024–2026 source files.</p>
      <div class="hero-byline"><span class="byline-rule"></span> CREATED BY &nbsp; <b>Ariyan Pal</b> &nbsp;·&nbsp; 2025EB1100270</div>
    </section>
    ''', unsafe_allow_html=True)
with hero_art:
    st.markdown('''
    <div class="network-stage" role="img" aria-label="Decorative network of retail signals connecting customers, products and regions">
      <div class="network-orbit orbit-one"></div><div class="network-orbit orbit-two"></div>
      <svg class="retail-network" viewBox="0 0 520 380" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <defs>
          <radialGradient id="coreGlow"><stop stop-color="#e8b56b" stop-opacity=".38"/><stop offset="1" stop-color="#e8b56b" stop-opacity="0"/></radialGradient>
          <linearGradient id="wire" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#62d6c3" stop-opacity=".08"/><stop offset=".55" stop-color="#71d8cb" stop-opacity=".65"/><stop offset="1" stop-color="#f0a17d" stop-opacity=".3"/></linearGradient>
        </defs>
        <circle cx="264" cy="185" r="150" fill="url(#coreGlow)"/>
        <g class="network-connections" fill="none" stroke="url(#wire)" stroke-width="1.2">
          <path d="M75 102 Q170 18 260 180 T451 83"/><path d="M57 232 Q174 109 260 180 T456 278"/>
          <path d="M118 328 Q158 230 260 180 T392 37"/><path d="M74 102 Q200 249 375 329"/>
          <path d="M57 232 Q270 302 451 83"/><path d="M118 328 Q276 87 456 278"/>
          <path d="M75 102 Q260 145 451 83"/><path d="M57 232 Q275 157 392 37"/>
        </g>
        <g class="orbital-lines" fill="none" stroke-opacity=".23" stroke-width=".8" stroke-dasharray="2 8">
          <ellipse cx="260" cy="184" rx="186" ry="83" transform="rotate(-24 260 184)"/><ellipse cx="260" cy="184" rx="156" ry="119" transform="rotate(39 260 184)"/>
        </g>
        <g class="outer-nodes" fill-opacity=".85">
          <circle cx="75" cy="102" r="4"/><circle cx="57" cy="232" r="3.5"/><circle cx="118" cy="328" r="3"/>
          <circle cx="451" cy="83" r="4"/><circle cx="456" cy="278" r="3.5"/><circle cx="392" cy="37" r="3"/><circle cx="375" cy="329" r="3"/>
        </g>
        <g class="core-nodes"><circle cx="260" cy="180" r="7"/><circle cx="191" cy="105" r="3"/><circle cx="332" cy="250" r="3"/><circle cx="302" cy="95" r="2.5"/></g>
        <g fill="var(--ri-text)" font-family="'Space Grotesk',sans-serif" font-size="10" letter-spacing="2.2">
          <text x="24" y="88">CUSTOMERS</text><text x="8" y="255">REGIONS</text><text x="89" y="357">ORDERS</text>
          <text x="413" y="63">PRODUCTS</text><text x="417" y="302">SIGNALS</text><text x="364" y="20">MIX</text>
        </g>
      </svg>
      <div class="network-caption"><span class="caption-pulse"></span> RETAIL SIGNALS <i>·</i> 2024—26</div>
    </div>
    ''', unsafe_allow_html=True)
st.caption('Historical performance is evaluated as of 3 Dec 2026 · Currency: INR')

with st.sidebar:
    st.header('Filters')
    years=st.multiselect('Year',sorted(df.Source_Year.unique()),default=sorted(df.Source_Year.unique()),key='filter_years')
    regions=st.multiselect('Region',sorted(df.Region.dropna().unique()),default=sorted(df.Region.dropna().unique()),key='filter_regions')
    categories=st.multiselect('Category',sorted(df.Category.dropna().unique()),default=sorted(df.Category.dropna().unique()),key='filter_categories')
    subcategory_options=sorted(df.loc[df.Category.isin(categories),'Subcategory'].dropna().unique()) if categories else []
    subcategories=st.multiselect('Subcategory',subcategory_options,default=subcategory_options,key='filter_subcategories')
    segments=st.multiselect('Customer segment',sorted(df.Customer_Segment.dropna().unique()),default=sorted(df.Customer_Segment.dropna().unique()),key='filter_segments')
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
metric_cards = [
    ('sales', 'NET SALES', f'₹{sales:,.0f}', 'FILTERED TOTAL'),
    ('profit', 'EST. CONTRIBUTION PROFIT', f'₹{contribution:,.0f}', 'AFTER PRODUCT COST & SHIPPING'),
    ('margin', 'EST. CONTRIBUTION MARGIN', f'{margin:.1%}' if pd.notna(margin) else 'n/a', 'CONTRIBUTION / NET SALES'),
    ('orders', 'TRANSACTIONS IN VIEW', f'{len(f):,}', 'FILTERED ROW COUNT'),
]
cards_html = ''.join(f'<article class="metric-card metric-{kind}"><div class="metric-topline"><span class="metric-label">{label}</span><span class="metric-mark"></span></div><div class="metric-value">{value}</div><div class="metric-context">{context}</div><div class="metric-signal"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></article>' for kind,label,value,context in metric_cards)
st.markdown(f'<section class="metric-grid">{cards_html}</section>', unsafe_allow_html=True)
st.caption(f'All cards and charts use the same filtered transaction rows. Scope: {scope}.')

s=summarize(f,include_future=include_future)
question_labels = ["Q1 | Sales trend","Q2 | Region","Q3 | Product","Q4 | Discounts","Q5 | Decisions"]
previous_question = st.session_state.get('_prior_question', st.session_state.get('active_question', question_labels[0]))
active_question = st.radio('Questions', question_labels, horizontal=True, label_visibility='collapsed', key='active_question')
old_index = question_labels.index(previous_question) if previous_question in question_labels else 0
new_index = question_labels.index(active_question)
direction = 'next' if new_index > old_index else ('previous' if new_index < old_index else 'neutral')
st.session_state['_prior_question'] = active_question
with st.container(key=f"question-stage-{direction}-{new_index}"):
    if active_question == question_labels[0]:
        st.subheader('How have sales changed from 2024 to 2026? Are there notable trends or seasonal patterns?')
        st.caption('Monthly view first; the annual comparison and seasonality view follow.')
        st.plotly_chart(monthly_sales(f),width='stretch',key='q1-monthly-primary')
        st.plotly_chart(annual_sales(f),width='stretch',key='q1-annual-support')
        st.plotly_chart(seasonality_heatmap(f),width='stretch',key='q1-heatmap-support')
        st.markdown('**Reading the comparison.** 2024 and 2025 show full source-file totals; 2026 is year-to-date through 3 December by default, not a full-year actual. The December heatmap cell reflects dates through the review cutoff unless future-dated rows are included.')
        left,right=st.columns(2)
        left.markdown('**Year totals and coverage**')
        left.dataframe(s['annual'].style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Sales_Growth_Pct':'{:.1f}%','Estimated_Margin_Pct':'{:.1f}%'}),width='stretch',hide_index=True)
        right.markdown('**Like-for-like sales through 3 December**')
        right.dataframe(s['same_period'].style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Like_for_Like_Sales_Growth_Pct':'{:.1f}%','Estimated_Margin_Pct':'{:.1f}%'}),width='stretch',hide_index=True)
        st.caption('Charts are in INR lakh. 2026 values stop at 3 Dec by default; enable the sidebar toggle to include the separately flagged future-dated records in the monthly view.')

    elif active_question == question_labels[1]:
        st.subheader('Which regions generate the highest and lowest sales and profit? Does higher sales always mean higher profitability?')
        st.plotly_chart(regional_scatter(f),width='stretch',key='q2-regional-primary')
        st.plotly_chart(regional_margin(f),width='stretch',key='q2-margin-support')
        r=s['region'].sort_values('Net_Sales',ascending=False).copy()
        r['Margin_Pct']=100*r.Margin_Pct
        r['Sales_Rank']=r.Net_Sales.rank(ascending=False,method='min').astype(int)
        r['Profit_Rank']=r.Estimated_Contribution_Profit.rank(ascending=False,method='min').astype(int)
        st.dataframe(r[['Region','Net_Sales','Estimated_Contribution_Profit','Margin_Pct','Transactions','Sales_Rank','Profit_Rank']].style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Margin_Pct':'{:.1f}%'}),width='stretch',hide_index=True)
        if len(r):
            highest_sales=r.iloc[0]; highest_profit=r.loc[r.Estimated_Contribution_Profit.idxmax()]
            st.info(f"Sales and profit top ranks {'align' if highest_sales.Region==highest_profit.Region else 'do not align'}: highest sales is {highest_sales.Region}; highest estimated contribution profit is {highest_profit.Region}. Margin rankings differ from sales rankings and should be read with product mix and volume in mind.")

    elif active_question == question_labels[2]:
        st.subheader('Which product categories and subcategories contribute most and least to sales and profit?')
        st.plotly_chart(category_contribution(f),width='stretch',key='q3-category-primary')
        st.plotly_chart(subcategory_contribution(f),width='stretch',key='q3-subcategory-support')
        c=s['category'].copy();c['Sales_Share_Pct']=100*c.Net_Sales/c.Net_Sales.sum();c['Profit_Share_Pct']=100*c.Estimated_Contribution_Profit/c.Estimated_Contribution_Profit.sum()
        st.markdown('**Category concentration and margin**')
        st.dataframe(c.style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Margin_Pct':'{:.1f}%','Sales_Share_Pct':'{:.1f}%','Profit_Share_Pct':'{:.1f}%'}),width='stretch',hide_index=True)
        st.caption('Subcategory bars share a common INR-lakh scale and show sales and estimated contribution together. Hover for exact values. Category sales share and contribution margin are tabulated to expose concentration and margin differences.')

    elif active_question == question_labels[3]:
        st.subheader('What relationship, if any, is visible between discounts, sales and profitability?')
        st.plotly_chart(discount_scatter(f),width='stretch',key='q4-discount-primary')
        st.plotly_chart(discount_band_profit(f),width='stretch',key='q4-bands-support')
        band=s['discount_bands'].copy();band['Margin_Pct']=100*band.Margin_Pct
        st.dataframe(band.style.format({'Net_Sales':'₹{:,.0f}','Estimated_Contribution_Profit':'₹{:,.0f}','Margin_Pct':'{:.1f}%','Mean_Discount_Pct':'{:.1%}'}),width='stretch',hide_index=True)
        corr=f[['Discount_Pct','Net_Sales','Estimated_Contribution_Profit','Estimated_Contribution_Margin']].corr(method='pearson')
        st.write('Transaction-level Pearson correlations (descriptive, filtered rows)')
        st.dataframe(corr.round(3),width='stretch')
        st.caption('Scatter axes use the full observed margin range, including losses below zero. The discount-band profit chart includes a zero baseline and retains negative bands. Associations are not causal estimates; product, region, period, quantity and promotion selection may confound them.')

    elif active_question == question_labels[4]:
        st.subheader('Based on your analysis, which two actions should management prioritize, and why?')
        a=s['annual']; same=s['same_period']; cats=s['category']; regions_summary=s['region']; bands=s['discount_bands']
        findings=[]
        if 2024 in set(a.Source_Year) and 2025 in set(a.Source_Year):
            g=float(a.loc[a.Source_Year.eq(2025),'Sales_Growth_Pct'].iloc[0])
            same26=same.loc[same.Source_Year.eq(2026),'Like_for_Like_Sales_Growth_Pct']
            period_note=(f'2026 through Dec 3 was {float(same26.iloc[0]):+.1f}% versus the same 2025 period.' if len(same26) else 'The 2026 like-for-like period is outside these filters.')
            findings.append(('01 / PERIOD','Growth needs a fair comparison',f'2025 sales changed {g:+.1f}% from 2024. {period_note} This is observed growth, not a full-year forecast.'))
        else:
            findings.append(('01 / PERIOD','Compare like periods', 'The current year filter does not include both 2024 and 2025, so this view does not calculate their annual growth comparison.'))
        if len(cats):
            top=cats.sort_values('Net_Sales',ascending=False).iloc[0]; top_share=100*top.Net_Sales/cats.Net_Sales.sum(); best=cats.sort_values('Margin_Pct',ascending=False).iloc[0]
            findings.append(('02 / PRODUCT MIX','Scale and margin tell different stories',f'{top.Category} contributes {top_share:.1f}% of filtered sales at {top.Margin_Pct:.1f}% estimated margin. {best.Category} has the highest category margin ({best.Margin_Pct:.1f}%). Protect the sales base while investigating mix.'))
        high=bands.loc[bands.Discount_Band.eq('>20%')]
        high=high.iloc[0] if len(high) else None
        if high is not None:
            findings.append(('03 / CONTRIBUTION','Two signals deserve a closer look',f'The >20% band has {int(high.Transactions):,} transactions and INR {high.Estimated_Contribution_Profit:,.0f} estimated contribution ({high.Margin_Pct:.1f}% margin). {regions_summary.sort_values("Margin_Pct").iloc[0].Region} has the lowest regional margin ({regions_summary.Margin_Pct.min():.1f}%). These are review signals, not causes.'))
        else:
            findings.append(('03 / CONTRIBUTION','Check the filtered sample',f'The selected rows have no >20% discount transactions. {regions_summary.sort_values("Margin_Pct").iloc[0].Region} has the lowest regional margin ({regions_summary.Margin_Pct.min():.1f}%). No discount-band conclusion is drawn for this subset.'))
        st.markdown('<div class="decision-kicker">THE READOUT &nbsp; / &nbsp; 03 CONNECTED FINDINGS</div>',unsafe_allow_html=True)
        finding_cols=st.columns(len(findings))
        for i,(col,(number,title,copy)) in enumerate(zip(finding_cols,findings)):
            col.markdown(f'<article class="finding-card finding-card-{i}"><div class="finding-index">{escape(number)}</div><div class="finding-title">{escape(title)}</div><p class="finding-copy">{escape(copy)}</p></article>',unsafe_allow_html=True)
        st.markdown('<div class="decision-kicker action-kicker-main">THE NEXT MOVES &nbsp; / &nbsp; 02 PRIORITY ACTIONS</div>',unsafe_allow_html=True)
        if high is not None:
            rec1=f'In the selected rows this band contains {int(high.Transactions):,} transactions, INR {high.Net_Sales:,.0f} net sales and INR {high.Estimated_Contribution_Profit:,.0f} estimated contribution ({high.Margin_Pct:.1f}% margin).'
        else:
            rec1='No >20% discount observations remain under the current filters; validate the full-data signal before applying the guardrail.'
        low=regions_summary.sort_values('Margin_Pct').iloc[0]
        action_cols=st.columns(2)
        action_cols[0].markdown(f'''<article class="action-card action-card-0"><div class="action-kicker">01 &nbsp; / &nbsp; TEST A GUARDRAIL</div><div class="action-title">Pilot approval above 20% discount</div><div class="action-evidence">{escape(rec1)}</div><p class="action-copy">Compare similar products, regions and periods before expanding. Check promotion eligibility, baseline product margin, conversion and repeat purchases.</p><p class="action-meta"><b>Track:</b> contribution margin and contribution per order, with sales and conversion guardrails.</p></article>''',unsafe_allow_html=True)
        action_cols[1].markdown(f'''<article class="action-card action-card-1"><div class="action-kicker">02 &nbsp; / &nbsp; FIND THE DRIVER</div><div class="action-title">Diagnose {escape(str(low.Region))} before changing offers</div><div class="action-evidence">{low.Margin_Pct:.1f}% estimated margin across INR {low.Net_Sales:,.0f} sales and {int(low.Transactions):,} transactions.</div><p class="action-copy">Break down category, discount, shipping and order size; then test whether the gap remains among comparable products, segments and shipping lanes.</p><p class="action-meta"><b>Track:</b> regional contribution margin and contribution per transaction, alongside sales mix.</p></article>''',unsafe_allow_html=True)
        st.caption('Both actions are proposed tests, not causal conclusions. Contribution profit is an estimate from supplied product cost and transaction shipping expense; it excludes other operating costs and taxes.')
        with st.expander('Future-dated source records and provenance'):
            if audit:
                st.write(f"The original 2026 workbook contains {audit.get('raw_future_rows','?')} rows after {audit.get('review_cutoff','2026-12-03')}; {audit.get('exact_duplicate_copies_among_future_rows','?')} exact repeated copy was removed with the other exact duplicates, leaving {audit.get('distinct_retained_future_rows','?')} unique future-dated rows in the cleaned dataset. Source workbook metadata creator: {audit.get('source_metadata',{}).get('creator','not available')}; created: {audit.get('source_metadata',{}).get('created','not available')}.")
                st.write(audit.get('provenance_assessment','Provenance is not established by the supplied guide.'))
                st.dataframe(pd.DataFrame(audit.get('dates',[])),width='stretch',hide_index=True)
            else:
                st.info('Future-date audit details are not available in the local package.')
        with st.expander('Measure definitions and validation'):
            st.markdown('Gross sales = Quantity × Unit_Price. Discount amount = gross sales × Discount_Pct. Net sales = gross sales − discount amount. Product cost = Quantity × Unit_Cost. Estimated contribution profit = net sales − product cost − transaction-level Shipping_Cost. Margin = estimated contribution profit ÷ net sales.')
            st.write(f'Filtered rows: {len(f):,}; all matched product/customer keys; row-level formulas reconcile. Future-dated 2026 records remain in the file with Date_Status_at_Review and are excluded by default.')

st.download_button('Download filtered rows',f.to_csv(index=False).encode('utf-8'),'Retail_Cleaned_Dataset_filtered.csv','text/csv')
st.markdown('<div class="dashboard-footer">Created by Ariyan Pal · 2025EB1100270 · BITS Pilani Digital</div>', unsafe_allow_html=True)
