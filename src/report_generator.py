"""Create the seven-page report from the prepared dataset and source audit."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.graphics.shapes import Drawing, String, Rect, Line, Circle
from src.analytics import summarize

ROOT=Path(__file__).resolve().parents[1]
NAVY=colors.HexColor('#17324D'); TEAL=colors.HexColor('#118A8A'); GOLD=colors.HexColor('#D89B37')
RED=colors.HexColor('#C75450'); BLUE=colors.HexColor('#4C78A8'); PALE=colors.HexColor('#F2F6FA')
TEXT=colors.HexColor('#263746'); MUTED=colors.HexColor('#506171'); GRID=colors.HexColor('#D9E2EA')

def fmt_lakh(x, digits=1): return f'{x/100000:,.{digits}f}'

def axis(d, x0, y0, x1, y1, ticks, formatter, horizontal=True, baseline=None):
    d.add(Line(x0,y0,x0,y1,strokeColor=MUTED,strokeWidth=.6));d.add(Line(x0,y0,x1,y0,strokeColor=MUTED,strokeWidth=.6))
    for val, y in ticks:
        d.add(Line(x0,y,x1,y,strokeColor=GRID,strokeWidth=.4))
        d.add(String(x0-5,y-2.5,formatter(val),textAnchor='end',fontName='Helvetica',fontSize=6.5,fillColor=MUTED))
    if baseline is not None:
        d.add(Line(x0,baseline,x1,baseline,strokeColor=RED,strokeWidth=.8))

def vertical_bars(labels, values, title, *, width=490, height=150, unit='INR lakh', colors_=None, formatter=None):
    d=Drawing(width,height);left=48;right=12;bottom=30;top=25;x1=width-right;y1=height-top
    v=np.asarray(values,dtype=float);lo=min(0,float(v.min())) if len(v) else 0;hi=max(0,float(v.max())) if len(v) else 1
    pad=max((hi-lo)*.12,.08);lo-=pad if lo<0 else 0;hi+=pad
    if hi<=lo:hi=lo+1
    ymap=lambda z:bottom+(z-lo)/(hi-lo)*(y1-bottom);zero=ymap(0)
    d.add(String(left,height-12,title,fontName='Helvetica-Bold',fontSize=9,fillColor=NAVY))
    for i in range(5):
        val=lo+(hi-lo)*i/4;y=ymap(val);d.add(Line(left,y,x1,y,strokeColor=GRID,strokeWidth=.4));d.add(String(left-5,y-2.5,(formatter or (lambda n:f'{n:,.0f}'))(val),textAnchor='end',fontName='Helvetica',fontSize=6.5,fillColor=MUTED))
    d.add(Line(left,zero,x1,zero,strokeColor=MUTED,strokeWidth=.8))
    cell=(x1-left)/max(len(labels),1);bw=min(35,cell*.58);palette=colors_ or [TEAL]*len(labels)
    for i,(label,val) in enumerate(zip(labels,v)):
        x=left+cell*(i+.5);y=ymap(val);d.add(Rect(x-bw/2,min(y,zero),bw,abs(y-zero),fillColor=palette[i%len(palette)],strokeColor=None))
        lab=(formatter or (lambda n:f'{n:,.1f}'))(float(val))
        text_y=(y+4 if val>=0 else y-10)
        d.add(String(x,text_y,lab,textAnchor='middle',fontName='Helvetica-Bold',fontSize=6.5,fillColor=TEXT))
        d.add(String(x,bottom-11,label,textAnchor='middle',fontName='Helvetica',fontSize=6.5,fillColor=MUTED))
    d.add(String(width-4,height-12,unit,textAnchor='end',fontName='Helvetica',fontSize=6.5,fillColor=MUTED))
    return d

def monthly_line(monthly,width=490,height=145):
    d=Drawing(width,height);left=44;right=12;bottom=30;top=24;x1=width-right;y1=height-top
    colors_by_year={2024:NAVY,2025:TEAL,2026:GOLD}; maxv=float(monthly.Net_Sales.max()/100000) if len(monthly) else 1;maxv=max(maxv,1)*1.08
    d.add(String(left,height-12,'Monthly net sales by source year',fontName='Helvetica-Bold',fontSize=9,fillColor=NAVY))
    for i in range(5):
        v=maxv*i/4;y=bottom+(y1-bottom)*i/4;d.add(Line(left,y,x1,y,strokeColor=GRID,strokeWidth=.4));d.add(String(left-5,y-2.5,f'{v:.0f} L',textAnchor='end',fontName='Helvetica',fontSize=6.5,fillColor=MUTED))
    xx=lambda m:left+(m-1)*(x1-left)/11; yy=lambda val:bottom+(val/ maxv)*(y1-bottom)
    labels=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    for i,name in enumerate(labels,1):d.add(String(xx(i),bottom-11,name,textAnchor='middle',fontName='Helvetica',fontSize=6.2,fillColor=MUTED))
    for year,color in colors_by_year.items():
        g=monthly[monthly.Source_Year.eq(year)].sort_values('Order_Month')
        pts=[(xx(int(r.Order_Month)),yy(float(r.Net_Sales)/100000)) for _,r in g.iterrows()]
        for (xa,ya),(xb,yb) in zip(pts,pts[1:]):d.add(Line(xa,ya,xb,yb,strokeColor=color,strokeWidth=1.5))
        for x,y in pts:d.add(Circle(x,y,2.3,fillColor=color,strokeColor=color))
        d.add(String(x1-70,height-12-10*(year-2024),f'{year}'+(' to Dec 3' if year==2026 else ''),fontName='Helvetica',fontSize=6.5,fillColor=color))
    return d

def heatmap(monthly,width=490,height=166):
    d=Drawing(width,height);left=92;right=7;bottom=20;top=28;years=sorted(monthly.Source_Year.unique())
    cols=12;rows=max(len(years),1);cw=(width-left-right)/cols;rh=(height-top-bottom)/rows
    pivot=monthly.pivot(index='Source_Year',columns='Order_Month',values='Net_Sales').reindex(index=years,columns=range(1,13)).fillna(0)/100000
    vals=pivot.values.flatten();vmin=0;vmax=max(float(vals.max()),1)
    months=['J','F','M','A','M','J','J','A','S','O','N','D']
    d.add(String(left,height-12,'Net sales by month and year (INR lakh)',fontName='Helvetica-Bold',fontSize=9,fillColor=NAVY))
    for j,m in enumerate(months):d.add(String(left+(j+.5)*cw,height-top+3,m,textAnchor='middle',fontName='Helvetica',fontSize=6.5,fillColor=MUTED))
    for ri,year in enumerate(years):
        y=height-top-(ri+1)*rh
        yl=f'{int(year)}'+(' *' if int(year)==2026 else '')
        d.add(String(left-7,y+rh/2-2,yl,textAnchor='end',fontName='Helvetica',fontSize=7,fillColor=NAVY))
        for j,val in enumerate(pivot.loc[year].values):
            t=min(max(float(val)/vmax,0),1);color=colors.Color(.94-.70*t,.97-.37*t,.97-.37*t)
            x=left+j*cw;d.add(Rect(x,y,cw-1,rh-1,fillColor=color,strokeColor=colors.white,strokeWidth=.3))
            d.add(String(x+cw/2,y+rh/2-2,f'{val:.1f}',textAnchor='middle',fontName='Helvetica',fontSize=5.6,fillColor=NAVY))
    d.add(String(left,height-top-rows*rh-10,'* 2026 December includes dates only through 3 Dec; no future-dated rows.',fontName='Helvetica',fontSize=6.5,fillColor=MUTED))
    return d

def scatter_drawing(xv,yv,labels,title,x_title,y_title,width=490,height=200,x_format=None,y_format=None,zero_y=True,limit_points=5000):
    d=Drawing(width,height);left=52;right=30;bottom=38;top=26;x1=width-right;y1=height-top
    x=np.asarray(xv,dtype=float);y=np.asarray(yv,dtype=float);xmin=float(np.nanmin(x));xmax=float(np.nanmax(x));ymin=float(np.nanmin(y));ymax=float(np.nanmax(y))
    if xmin==xmax:xmax=xmin+1
    if ymin==ymax:ymax=ymin+1
    xp=max((xmax-xmin)*.06,.02);yp=max((ymax-ymin)*.08,.02);xmin-=xp;xmax+=xp;ymin=min(ymin-yp,0 if zero_y else ymin-yp);ymax+=yp
    mx=lambda v:left+(v-xmin)/(xmax-xmin)*(x1-left);my=lambda v:bottom+(v-ymin)/(ymax-ymin)*(y1-bottom)
    d.add(String(left,height-12,title,fontName='Helvetica-Bold',fontSize=9,fillColor=NAVY))
    for i in range(5):
        val=xmin+(xmax-xmin)*i/4;xx=mx(val);d.add(Line(xx,bottom,xx,y1,strokeColor=GRID,strokeWidth=.4));d.add(String(xx,bottom-11,(x_format or (lambda z:f'{z:.0f}'))(val),textAnchor='middle',fontName='Helvetica',fontSize=6.2,fillColor=MUTED))
        val=ymin+(ymax-ymin)*i/4;yy=my(val);d.add(Line(left,yy,x1,yy,strokeColor=GRID,strokeWidth=.4));d.add(String(left-5,yy-2,(y_format or (lambda z:f'{z:.0f}'))(val),textAnchor='end',fontName='Helvetica',fontSize=6.2,fillColor=MUTED))
    if zero_y and ymin<0<ymax:d.add(Line(left,my(0),x1,my(0),strokeColor=RED,strokeWidth=.8))
    n=len(x);step=max(1,n//limit_points)
    if labels is None: labels=[None]*n
    for i in range(0,n,step):
        d.add(Circle(mx(x[i]),my(y[i]),2.1,fillColor=colors.Color(.07,.54,.54,alpha=.38),strokeColor=None))
    if n<=100:
        for i,label in enumerate(labels):d.add(String(mx(x[i])+4,my(y[i])+3,str(label),fontName='Helvetica',fontSize=6.2,fillColor=NAVY))
    d.add(String((left+x1)/2,6,x_title,textAnchor='middle',fontName='Helvetica',fontSize=7,fillColor=MUTED))
    d.add(String(left,height-22,y_title,fontName='Helvetica',fontSize=6.4,fillColor=MUTED))
    return d

def horizontal_grouped(rows,width=490,height=280):
    d=Drawing(width,height);left=143;right=57;bottom=24;top=34;x1=width-right
    maxv=max(float(max(s,p)) for _,s,p in rows)/100000 if rows else 1;maxv=max(maxv,1)*1.12
    rowh=(height-top-bottom)/max(len(rows),1)
    d.add(String(left,height-12,'Subcategory sales and estimated contribution (INR lakh)',fontName='Helvetica-Bold',fontSize=9,fillColor=NAVY))
    for i in range(5):
        v=maxv*i/4;x=left+(x1-left)*i/4;d.add(Line(x,bottom,x,height-top,strokeColor=GRID,strokeWidth=.4));d.add(String(x,bottom-10,f'{v:.0f}',textAnchor='middle',fontName='Helvetica',fontSize=6.2,fillColor=MUTED))
    for i,(label,sales,profit) in enumerate(rows):
        y=height-top-(i+1)*rowh+rowh*.5;d.add(String(left-5,y-2.5,label,textAnchor='end',fontName='Helvetica',fontSize=6.2,fillColor=TEXT))
        for offset,value,color in [(-3,float(sales)/100000,TEAL),(3,float(profit)/100000,GOLD)]:
            w=max(0,value/maxv*(x1-left));d.add(Rect(left,y+offset,w,4.2,fillColor=color,strokeColor=None))
            if w>28:d.add(String(left+w+2,y+offset-.5,f'{value:.1f}',fontName='Helvetica',fontSize=5.7,fillColor=MUTED))
    d.add(Rect(width-122,height-17,7,6,fillColor=TEAL,strokeColor=None));d.add(String(width-112,height-16,'Net sales',fontName='Helvetica',fontSize=6.3,fillColor=MUTED))
    d.add(Rect(width-65,height-17,7,6,fillColor=GOLD,strokeColor=None));d.add(String(width-55,height-16,'Contribution',fontName='Helvetica',fontSize=6.3,fillColor=MUTED))
    return d

def styles():
    s=getSampleStyleSheet();s.add(ParagraphStyle(name='TitleX',parent=s['Title'],fontName='Helvetica-Bold',fontSize=22,leading=26,textColor=NAVY,spaceAfter=6));s.add(ParagraphStyle(name='H1X',parent=s['Heading1'],fontName='Helvetica-Bold',fontSize=15,leading=18,textColor=NAVY,spaceAfter=5));s.add(ParagraphStyle(name='H2X',parent=s['Heading2'],fontName='Helvetica-Bold',fontSize=10.5,leading=13,textColor=TEAL,spaceBefore=4,spaceAfter=4));s.add(ParagraphStyle(name='BodyX',parent=s['BodyText'],fontName='Helvetica',fontSize=8.1,leading=10.4,textColor=TEXT,spaceAfter=4));s.add(ParagraphStyle(name='SmallX',parent=s['BodyText'],fontName='Helvetica',fontSize=6.8,leading=8.5,textColor=MUTED,spaceAfter=3));s.add(ParagraphStyle(name='CalloutX',parent=s['BodyText'],fontName='Helvetica-Bold',fontSize=8.5,leading=11,textColor=NAVY,backColor=PALE,borderColor=TEAL,borderWidth=.5,borderPadding=6,spaceBefore=4,spaceAfter=5));return s

def build_report(output=None):
    output=Path(output or ROOT/'reports/ARIYAN PAL ROLL NO 2025EB1100270.pdf');output.parent.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(ROOT/'data/processed/Retail_Cleaned_Dataset.csv',parse_dates=['Order_Date'])
    audit=json.loads((ROOT/'reports/source_profile.json').read_text(encoding='utf-8'))['future_date_audit']
    s=summarize(df);a=s['annual'];same=s['same_period'];m=s['monthly'];r=s['region'].sort_values('Net_Sales',ascending=False);c=s['category'].sort_values('Net_Sales',ascending=False);sub=s['subcategory'].sort_values('Net_Sales',ascending=False);b=s['discount_bands'];future=s['future_summary'];corr=s['correlations']
    st=styles();pagew=A4[0]-36*mm
    doc=SimpleDocTemplate(str(output),pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=18*mm,bottomMargin=17*mm,title='BITS Retail Business Intelligence and Data Storytelling')
    def tbl(data,widths=None,font=7,header=True):
        t=Table(data,colWidths=widths,repeatRows=1 if header else 0,hAlign='LEFT')
        cmd=[('FONTNAME',(0,0),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),font),('TEXTCOLOR',(0,0),(-1,-1),TEXT),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.25,GRID),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]
        if header:cmd += [('BACKGROUND',(0,0),(-1,0),NAVY),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')]
        if len(data)>2:cmd += [('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE])]
        t.setStyle(TableStyle(cmd));return t
    def p(text,style='BodyX'):return Paragraph(text,st[style])
    def cap(n,title,note):return [p(f'<b>Figure {n}. {title}</b>','SmallX'),p(note,'SmallX')]
    def money_m(n):return f'INR {n/1e6:,.2f}m'
    story=[]

    # Page 1: executive summary
    story += [p('From raw data to<br/>business decisions','TitleX'),p('Retail business intelligence | BITS Pilani Digital','H2X'),p('Analysis scope: 2024-2026 supplied transaction files | Historical cutoff: 3 December 2026 | Currency: INR','SmallX')]
    y24=a.loc[a.Source_Year.eq(2024)].iloc[0];y25=a.loc[a.Source_Year.eq(2025)].iloc[0];y26=a.loc[a.Source_Year.eq(2026)].iloc[0]
    s25=same.loc[same.Source_Year.eq(2025)].iloc[0];s26=same.loc[same.Source_Year.eq(2026)].iloc[0]
    story += [p('Executive summary','H1X'),p(f"The 2024 source-file net sales total was {money_m(y24.Net_Sales)} and 2025 was {money_m(y25.Net_Sales)}, a {y25.Sales_Growth_Pct:.1f}% increase. Historical 2026 sales through 3 December were {money_m(y26.Net_Sales)}; against the same January 1-December 3 period in 2025, sales changed {s26.Like_for_Like_Sales_Growth_Pct:+.1f}%. The 2026 historical margin through the cutoff was {y26.Estimated_Margin_Pct:.1f}%. The partial 2026 period is not presented as a full-year actual.")]
    rows=[['Period','Transactions','Net sales','Estimated contribution','Margin / growth'],['2024 source-file rows',f'{int(y24.Transactions):,}',money_m(y24.Net_Sales),money_m(y24.Estimated_Contribution_Profit),f'{y24.Estimated_Margin_Pct:.1f}% margin'],['2025 source-file rows',f'{int(y25.Transactions):,}',money_m(y25.Net_Sales),money_m(y25.Estimated_Contribution_Profit),f'{y25.Sales_Growth_Pct:.1f}% YoY'],['2026 through 3 Dec',f'{int(y26.Transactions):,}',money_m(y26.Net_Sales),money_m(y26.Estimated_Contribution_Profit),f'{y26.Estimated_Margin_Pct:.1f}% margin'],['2026 vs 2025 same period',f'{int(s26.Transactions):,}',money_m(s26.Net_Sales),money_m(s26.Estimated_Contribution_Profit),f'{s26.Like_for_Like_Sales_Growth_Pct:+.1f}% YoY']]
    story += [tbl(rows,[112,64,85,100,85]),Spacer(1,6),p('Three connected insights','H2X')]
    tech=c[c.Category.eq('Technology')].iloc[0];disc=b[b.Discount_Band.eq('>20%')].iloc[0];lowreg=r.sort_values('Margin_Pct').iloc[0]
    story += [p(f"1. Sales rose 49.0% between 2024 and 2025; the like-for-like Jan-Dec 3 comparison shows 2026 sales growth of {s26.Like_for_Like_Sales_Growth_Pct:.1f}% versus 2025. This supports a positive observed comparison, not a full-year projection."),p(f"2. Technology represented {100*tech.Net_Sales/c.Net_Sales.sum():.1f}% of historical net sales at {tech.Margin_Pct:.1f}% estimated margin; compare this concentration with category margins before changing mix."),p(f"3. The >20% discount band generated {int(disc.Transactions)} historical transactions and INR {disc.Estimated_Contribution_Profit:,.0f} estimated contribution ({disc.Margin_Pct:.1f}% margin). {lowreg.Region} had the lowest regional estimated margin at {lowreg.Margin_Pct:.1f}%. These are review signals, not causal explanations."),p('Priority actions: test approval guardrails above 20% discount, and investigate the lowest-margin regional economics before changing offers.','CalloutX'),p(f"Future-date disclosure: the original 2026 workbook contains {audit['raw_future_rows']} rows after the review cutoff; after exact-copy removal, {audit['distinct_retained_future_rows']} distinct rows remain. They are excluded from historical findings and reported separately; their provenance is undetermined.",'SmallX'),PageBreak()]

    # Page 2: official questions, preparation, and complete future-date audit
    story += [p('Official questions, preparation and source-date audit','H1X'),p('The report addresses exactly five management questions: (1) sales change and seasonality; (2) regional sales and profitability; (3) category and subcategory contribution; (4) discount relationships with sales and profitability; and (5) two priority actions. Comparisons use net sales and estimated contribution measures.','BodyX'),p('Source integration and validation','H2X')]
    src=[['Input','Rows supplied','Preparation / coverage'],['2024 transactions','362','Appended; 360 retained after exact-copy removal; 1 Jan-28 Dec'],['2025 transactions','442','Appended; 440 retained; 1 Jan-28 Dec'],['2026 transactions','512','Appended; 510 retained; 3 Jan-28 Dec in source'],['Product master','15','Unique Product_ID; 15 categories/subcategories mapped or retained'],['Customer master','220','Unique Customer_ID; segment enrichment']]
    story += [tbl(src,[104,70,272]),Spacer(1,4),p('All three annual schemas matched. Six exact duplicate copies were removed across the source files, leaving 1,310 rows. Product and customer joins were left joins validated many-to-one; all retained rows matched. Three product category label variants were standardized and original labels remain in Source_Category. All financial measures reconcile; no missing values, invalid dates, nonpositive quantities/prices/costs, out-of-range discounts or negative shipping values were detected. IQR flags were reviewed and retained.','BodyX'),p('Future-dated 2026 transactions relative to 3 December 2026','H2X')]
    dates=', '.join(x['date'] for x in audit['dates'])
    story += [p(f"The original BITS_Retail_2026.xlsx contains {audit['raw_future_rows']} transaction rows with dates later than the review cutoff, across these {len(audit['dates'])} dates: {dates}. One of those 41 source rows is an exact duplicate copy; 40 distinct future-dated rows remain in the integrated dataset. The original workbook was checked directly, so this is not a date created by the merge or export."),p(f"Workbook properties record creator '{audit['source_metadata']['creator']}' and creation/modification date {audit['source_metadata']['created']}. The Student Guide describes the data as 2024-2026 but does not say whether future-dated records are synthetic, planned or a future extract. The evidence cannot distinguish those explanations. The records are retained, flagged, and excluded from historical/as-of-cutoff summaries by default; they must not be described as observed performance."),p('Financial definitions','H2X'),p('Gross sales = quantity x unit price. Discount amount = gross sales x discount fraction. Net sales = gross sales less discount. Product cost = quantity x master unit cost. Estimated contribution profit = net sales less product cost less transaction-level shipping. Estimated contribution margin = contribution profit divided by net sales. This contribution estimate excludes other costs and is not audited net profit.','BodyX'),PageBreak()]

    # Page 3: Q1
    full=['2024 source file','2025 source file','2026 through Dec 3']
    story += [p('Q1 | How have sales changed from 2024 to 2026? Are there notable trends or seasonal patterns?','H1X'),vertical_bars(full,[y24.Net_Sales/100000,y25.Net_Sales/100000,y26.Net_Sales/100000],'Annual comparison: 2026 is through the review cutoff',height=133,formatter=lambda x:f'{x:,.0f}'),*cap(1,'Sales comparison by analysis period','INR lakh. 2024 and 2025 are supplied source-file totals; 2026 contains only rows dated on or before 3 Dec 2026.'),monthly_line(m),*cap(2,'Monthly net sales by year','INR lakh. 2026 monthly observations are filtered to 3 Dec; the final December point is a three-day partial month.'),heatmap(m),*cap(3,'Month-by-year seasonality heatmap','Cell values are INR lakh. The 2026 December cell covers 1-3 Dec only; future-dated rows are excluded.'),p(f"The 2025 source-file total was up {y25.Sales_Growth_Pct:.1f}% against 2024. In the like-for-like Jan-Dec 3 comparison, 2026 was up {s26.Like_for_Like_Sales_Growth_Pct:.1f}% from 2025. The strongest month differs across years ({int(m[m.Source_Year.eq(2024)].sort_values('Net_Sales',ascending=False).iloc[0].Order_Month)} in 2024; {int(m[m.Source_Year.eq(2025)].sort_values('Net_Sales',ascending=False).iloc[0].Order_Month)} in 2025; {int(m[m.Source_Year.eq(2026)].sort_values('Net_Sales',ascending=False).iloc[0].Order_Month)} in 2026). Three years do not show a stable seasonal peak. The heatmap makes the incomplete December 2026 period explicit."),PageBreak()]

    # Page 4: Q2
    reg_labels=list(r.Region);reg_sales=list(r.Net_Sales/100000);reg_profit=list(r.Estimated_Contribution_Profit/100000)
    story += [p('Q2 | Which regions generate the highest and lowest sales and profit? Does higher sales always mean higher profitability?','H1X'),scatter_drawing(reg_sales,reg_profit,reg_labels,'Regional sales versus estimated contribution profit','Net sales (INR lakh)','Estimated contribution (INR lakh)',height=215,x_format=lambda x:f'{x:.0f}',y_format=lambda y:f'{y:.0f}'),*cap(4,'Regional sales-profit relationship','Each labeled point is a region. Contribution profit uses net sales less product cost and transaction shipping.'),vertical_bars(list(r.sort_values('Margin_Pct').Region),list(r.sort_values('Margin_Pct').Margin_Pct),'Estimated contribution margin by region (percent)',height=150,unit='percent',formatter=lambda x:f'{x:.1f}%'),*cap(5,'Regional contribution margins','Ratios are transaction weighted and descriptive; this measure excludes other operating expenses.'),Spacer(1,3)]
    regtable=[['Region','Net sales','Est. contribution','Margin','Sales rank','Profit rank']]
    for _,x in r.iterrows():regtable.append([x.Region,money_m(x.Net_Sales),money_m(x.Estimated_Contribution_Profit),f'{x.Margin_Pct:.1f}%',str(int(r.Net_Sales.rank(ascending=False,method='min').loc[x.name])),str(int(r.Estimated_Contribution_Profit.rank(ascending=False,method='min').loc[x.name]))])
    story += [tbl(regtable,[72,82,95,54,53,53]),p(f"{r.iloc[0].Region} leads both sales ({money_m(r.iloc[0].Net_Sales)}) and estimated contribution profit ({money_m(r.iloc[0].Estimated_Contribution_Profit)}), but profitability rankings do not reduce to sales alone: {lowreg.Region} has the lowest margin ({lowreg.Margin_Pct:.1f}%), while {r.sort_values('Margin_Pct',ascending=False).iloc[0].Region} has the highest ({r.Margin_Pct.max():.1f}%). Product mix, discount and shipping differences may explain part of the gap; these files do not establish a cause."),PageBreak()]

    # Page 5: Q3
    shares=100*c.Net_Sales/c.Net_Sales.sum(); cats=list(c.Category)
    story += [p('Q3 | Which product categories and subcategories contribute most and least to sales and profit?','H1X'),vertical_bars(cats,list(shares),'Category share of historical net sales',height=125,unit='percent',formatter=lambda x:f'{x:.0f}%'),*cap(6,'Category sales concentration','Share is computed from historical/as-of-cutoff rows, not from the future-dated 2026 records.'),p('Category contribution and margin','H2X')]
    catrows=[['Category','Net sales','Est. contribution','Margin','Sales share']]
    for _,x in c.iterrows():catrows.append([x.Category,money_m(x.Net_Sales),money_m(x.Estimated_Contribution_Profit),f'{x.Margin_Pct:.1f}%',f'{100*x.Net_Sales/c.Net_Sales.sum():.1f}%'])
    story += [tbl(catrows,[96,91,110,65,67]),Spacer(1,5)]
    subrows=[(f'{x.Category} | {x.Subcategory}',x.Net_Sales,x.Estimated_Contribution_Profit) for _,x in sub.iterrows()]
    story += [horizontal_grouped(subrows,height=275),*cap(7,'Subcategory sales and estimated contribution','All subcategories are shown on a shared INR-lakh scale; bar labels show each subcategory value.'),p(f"Technology accounts for {100*tech.Net_Sales/c.Net_Sales.sum():.1f}% of historical sales, with an estimated margin of {tech.Margin_Pct:.1f}%. Furniture and Office Supplies margins are {c[c.Category.eq('Furniture')].Margin_Pct.iloc[0]:.1f}% and {c[c.Category.eq('Office Supplies')].Margin_Pct.iloc[0]:.1f}%. Technology concentration and lower margin make subcategory mix worth testing, but the data does not determine why margins differ."),PageBreak()]

    # Page 6: Q4
    fmin=float(df.loc[df.Date_Status_at_Review.ne('Future-dated after review date'),'Estimated_Contribution_Margin'].min()*100);fmax=float(df.loc[df.Date_Status_at_Review.ne('Future-dated after review date'),'Estimated_Contribution_Margin'].max()*100)
    order=['0%','>0-10%','>10-20%','>20%'];b=b.set_index('Discount_Band').reindex(order).reset_index().fillna(0)
    story += [p('Q4 | What relationship, if any, is visible between discounts, sales and profitability?','H1X'),scatter_drawing(df.loc[df.Date_Status_at_Review.ne('Future-dated after review date'),'Discount_Pct']*100,df.loc[df.Date_Status_at_Review.ne('Future-dated after review date'),'Estimated_Contribution_Margin']*100,None,'Transaction discount versus estimated contribution margin','Discount (%)','Estimated contribution margin (%)',height=205,x_format=lambda x:f'{x:.0f}%',y_format=lambda y:f'{y:.0f}%',zero_y=True),*cap(8,'Transaction-level discount and margin scatter','All historical rows are plotted; the vertical scale spans actual negative and positive margins (observed range '+f'{fmin:.1f}% to {fmax:.1f}%).'),vertical_bars(order,list(b.Estimated_Contribution_Profit/100000),'Estimated contribution by discount band; zero baseline shown',height=153,formatter=lambda x:f'{x:.2f}'),*cap(9,'Discount-band estimated contribution','Bars use INR lakh and include negative values. The band above 20% has negative total remains below zero; exact INR totals and margins are tabulated.'),Paragraph('Discount-band summary',st['H2X'])]
    bandrows=[['Discount','Transactions','Net sales','Est. contribution','Margin']]
    for _,x in b.iterrows():bandrows.append([x.Discount_Band,f'{int(x.Transactions):,}',money_m(x.Net_Sales),f'INR {x.Estimated_Contribution_Profit:,.0f}',f'{x.Margin_Pct:.1f}%'])
    story += [tbl(bandrows,[70,75,91,120,64]),p(f"Pearson discount-margin correlation is {corr['pearson_Discount_Pct_vs_Estimated_Contribution_Margin']:.2f}; Spearman is {corr['spearman_Discount_Pct_vs_Estimated_Contribution_Margin']:.2f}. Discount-net sales Pearson correlation is {corr['pearson_Discount_Pct_vs_Net_Sales']:.2f}. These are unadjusted associations, not significance tests or causal effects. Product mix, region, period, quantity and promotion selection can confound the comparison. The discount-band chart uses a shared scale and zero baseline, so the negative band is small relative to total positive contribution but not clipped or converted to zero."),PageBreak()]

    # Page 7: narrative and exactly two recommendations
    story += [p('Connected insights and two priority actions','H1X'),p('Evidence to implication','H2X'),p(f"<b>Insight 1 | Scale with a partial-year boundary.</b> 2025 source-file sales were {y25.Sales_Growth_Pct:.1f}% above 2024; 2026 sales through 3 Dec were {s26.Like_for_Like_Sales_Growth_Pct:.1f}% above the same 2025 cutoff period. The observed growth is encouraging, but it is not a full-year 2026 result or forecast."),p(f"<b>Insight 2 | High category concentration carries a margin trade-off.</b> Technology contributes {100*tech.Net_Sales/c.Net_Sales.sum():.1f}% of historical sales at {tech.Margin_Pct:.1f}% estimated margin, below Furniture and Office Supplies. This makes subcategory-level testing more useful than a broad shift away from the largest category."),p(f"<b>Insight 3 | Margin signals warrant controlled investigation.</b> The >20% discount band has {int(disc.Transactions)} rows and {disc.Margin_Pct:.1f}% estimated margin; the lowest-margin region is {lowreg.Region} at {lowreg.Margin_Pct:.1f}%. Neither difference identifies its cause."),p('Priority recommendations','H2X')]
    story += [p(f"<b>1. Pilot approval guardrails for discounts above 20%.</b> <b>Evidence:</b> {int(disc.Transactions)} historical transactions generated {money_m(disc.Net_Sales)} net sales and INR {disc.Estimated_Contribution_Profit:,.0f} estimated contribution ({disc.Margin_Pct:.1f}% margin); compare with the 0% band at {b[b.Discount_Band.eq('0%')].Margin_Pct.iloc[0]:.1f}%. <b>Action:</b> require a reason code and review above 20%, then run a time-bounded comparison among similar products, regions and periods. <b>Benefit:</b> assess contribution protection alongside conversion and sales. <b>Risk:</b> observational band size and omitted costs limit inference. <b>Investigate first:</b> baseline product margins, promotion eligibility, conversion and repeat purchases. <b>KPI:</b> estimated contribution margin and contribution per eligible order, with net sales and conversion guardrails."),p(f"<b>2. Diagnose {lowreg.Region} regional economics before changing offers.</b> <b>Evidence:</b> {money_m(lowreg.Net_Sales)} net sales, {money_m(lowreg.Estimated_Contribution_Profit)} estimated contribution and {lowreg.Margin_Pct:.1f}% margin, the lowest regional margin in the historical rows. <b>Action:</b> decompose category mix, discounts, shipping and order size, then pilot one supported intervention. <b>Benefit:</b> focus investigation where the observed margin is lowest while preserving profitable sales. <b>Risk:</b> regional transaction/product mix differs and cost scope is incomplete. <b>Investigate first:</b> whether the gap remains within comparable products, customer segments and shipping lanes. <b>KPI:</b> regional estimated contribution margin and contribution per transaction with sales/mix versus a pre-pilot baseline."),p('Assumptions and access','H2X'),p('All historical report visuals exclude the 40 future-dated 2026 rows retained in the cleaned dataset. Enable the dashboard explicit future-row option to inspect them as supplied, not as historical actuals. Contribution measures exclude overhead, taxes, returns and other operating costs. Dashboard launch: streamlit run dashboard/app.py after installing requirements.txt. No hosted URL is claimed.','SmallX')]

    def decorate(canvas,doc):
        canvas.saveState();canvas.setStrokeColor(TEAL);canvas.setLineWidth(.7);canvas.line(18*mm,A4[1]-11*mm,A4[0]-18*mm,A4[1]-11*mm);canvas.setFont('Helvetica-Bold',7);canvas.setFillColor(NAVY);canvas.drawString(18*mm,A4[1]-8*mm,'BITS PILANI DIGITAL | RETAIL BUSINESS INTELLIGENCE');canvas.setStrokeColor(GRID);canvas.line(18*mm,12*mm,A4[0]-18*mm,12*mm);canvas.setFont('Helvetica',7);canvas.setFillColor(MUTED);canvas.drawString(18*mm,8*mm,'Data Visualization and Storytelling | Assignment 1');canvas.drawRightString(A4[0]-18*mm,8*mm,str(doc.page));canvas.restoreState()
    doc.build(story,onFirstPage=decorate,onLaterPages=decorate)
    return output

if __name__=='__main__':print(build_report())
