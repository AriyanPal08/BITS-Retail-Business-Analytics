"""Business question summaries and reproducible descriptive statistics."""
import pandas as pd
import numpy as np
from src.config import REVIEW_CUTOFF

def historical_rows(df):
    if 'Date_Status_at_Review' in df.columns:
        return df.loc[df.Date_Status_at_Review.ne('Future-dated after review date')].copy()
    return df.loc[pd.to_datetime(df.Order_Date).le(pd.Timestamp(REVIEW_CUTOFF))].copy()

def summarize(df, include_future=False):
    d = df.copy()
    if not include_future:
        d = historical_rows(d)
    annual = d.groupby('Source_Year').agg(Transactions=('Order_ID','size'),Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum')).reset_index()
    annual['Sales_Growth_Pct'] = annual.Net_Sales.pct_change()*100
    annual['Estimated_Margin_Pct'] = annual.Estimated_Contribution_Profit/annual.Net_Sales*100
    # A partial 2026 year is not growth-comparable with full-year 2025. Keep
    # full-year growth for 2025, then provide a separate same-cutoff comparison.
    annual.loc[annual.Source_Year.eq(2026), 'Sales_Growth_Pct'] = np.nan
    cutoff = pd.Timestamp(REVIEW_CUTOFF)
    same_period = df.loc[pd.to_datetime(df.Order_Date).dt.strftime('%m-%d').le(cutoff.strftime('%m-%d'))].copy()
    same_period_summary = same_period.groupby('Source_Year').agg(Transactions=('Order_ID','size'),Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum')).reset_index()
    same_period_summary['Estimated_Margin_Pct'] = same_period_summary.Estimated_Contribution_Profit/same_period_summary.Net_Sales*100
    same_period_summary['Like_for_Like_Sales_Growth_Pct'] = same_period_summary.Net_Sales.pct_change()*100
    monthly = d.groupby(['Source_Year','Order_Month']).agg(Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum'),Transactions=('Order_ID','size')).reset_index()
    region = d.groupby('Region').agg(Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum'),Transactions=('Order_ID','size')).reset_index()
    region['Margin_Pct'] = region.Estimated_Contribution_Profit/region.Net_Sales*100
    cat = d.groupby('Category').agg(Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum'),Transactions=('Order_ID','size')).reset_index()
    cat['Margin_Pct'] = cat.Estimated_Contribution_Profit/cat.Net_Sales*100
    subcat = d.groupby(['Category','Subcategory']).agg(Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum'),Transactions=('Order_ID','size')).reset_index()
    subcat['Margin_Pct'] = subcat.Estimated_Contribution_Profit/subcat.Net_Sales*100
    bands = d.groupby('Discount_Band',observed=True).agg(Transactions=('Order_ID','size'),Net_Sales=('Net_Sales','sum'),Mean_Discount_Pct=('Discount_Pct','mean'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum')).reset_index()
    bands['Margin_Pct'] = bands.Estimated_Contribution_Profit/bands.Net_Sales*100
    correlations = {}
    for x,y in [('Discount_Pct','Estimated_Contribution_Profit'),('Discount_Pct','Estimated_Contribution_Margin'),('Discount_Pct','Net_Sales')]:
        correlations[f'pearson_{x}_vs_{y}'] = float(d[[x,y]].corr(method='pearson').iloc[0,1])
        correlations[f'spearman_{x}_vs_{y}'] = float(d[[x,y]].corr(method='spearman').iloc[0,1])
    future = df.loc[df.Date_Status_at_Review.eq('Future-dated after review date')].copy() if 'Date_Status_at_Review' in df.columns else pd.DataFrame()
    future_dates = future.groupby(future.Order_Date.dt.strftime('%Y-%m-%d')).agg(Transactions=('Order_ID','size'),Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum')).reset_index(names='Order_Date') if len(future) else pd.DataFrame(columns=['Order_Date','Transactions','Net_Sales','Estimated_Contribution_Profit'])
    return {'annual':annual,'same_period':same_period_summary,'monthly':monthly,'region':region,'category':cat,'subcategory':subcat,'discount_bands':bands,'correlations':correlations,'future_summary':future,'future_dates':future_dates}

def numeric_profile(df):
    rows=[]
    for c in df.select_dtypes(include='number').columns:
        s=df[c].dropna()
        q1=s.quantile(.25); q3=s.quantile(.75); iqr=q3-q1
        rows.append({'column':c,'count':len(s),'min':s.min(),'q1':q1,'median':s.median(),'mean':s.mean(),'q3':q3,'max':s.max(),'iqr_outliers':int(((s<q1-1.5*iqr)|(s>q3+1.5*iqr)).sum())})
    return pd.DataFrame(rows)
