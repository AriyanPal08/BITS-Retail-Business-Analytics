"""Plotly charts for the five official management questions."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

NAVY='#5E93B5'; TEAL='#52A89C'; GOLD='#E1AA50'; RED='#D86F61'; BLUE='#668BC5'
MONTHS=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

def chart_palette():
    """Return the current semantic chart palette from Streamlit's active theme."""
    try:
        theme=st.context.theme
        base=getattr(theme,'type',None) if theme else None
        if not base and theme:
            try: base=theme.get('type') or theme.get('base')
            except AttributeError: pass
        if not base: base=st.get_option('theme.base') or 'light'
    except Exception:
        base=st.get_option('theme.base') or 'light'
    if base=='dark':
        return {'series_a':'#F5D58B','series_b':'#E78A48','sales':'#F0B84B','profit':'#E78A48','warning':'#E76F51','support':'#C94F55','neutral':'#ACA19C','ink':'#F5F0ED','grid':'rgba(255,240,225,.10)','scale':['#C94F55','#E78A48','#F0B84B','#F5D58B']}
    return {'series_a':'#638B73','series_b':'#EBA7BB','sales':'#77B99A','profit':'#CF7895','warning':'#CF7895','support':'#A8D5BA','neutral':'#4B5050','ink':'#272B29','grid':'rgba(50,65,55,.11)','scale':['#CF7895','#EBA7BB','#A8D5BA','#77B99A']}

def theme_chart(fig):
    colors=chart_palette()
    replacements={NAVY:colors['series_a'],BLUE:colors['support'],TEAL:colors['sales'],GOLD:colors['profit'],RED:colors['warning'],
                  NAVY.lower():colors['series_a'],BLUE.lower():colors['support'],TEAL.lower():colors['sales'],GOLD.lower():colors['profit'],RED.lower():colors['warning'],
                  '#E3E9EE':colors['grid'],'#93A0AA':colors['neutral'],'#7D8993':colors['neutral']}
    def recolor(value):
        if isinstance(value,str): return replacements.get(value,replacements.get(value.upper(),value))
        if isinstance(value,(list,tuple)): return [recolor(item) for item in value]
        return value
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font={'family':'Outfit, sans-serif','color':colors['ink']},
        title_font={'family':'Space Grotesk, sans-serif','size':18,'color':colors['ink']},
        legend_font={'color':colors['ink']}, hoverlabel={'font_family':'Outfit, sans-serif','bgcolor':'#211C1B' if colors['ink']=='#F5F0ED' else '#FFFFFF','font':{'color':colors['ink']}},
        colorway=[colors[k] for k in ('series_a','series_b','sales','profit','warning','support')],
    )
    fig.update_xaxes(color=colors['ink'],gridcolor=colors['grid'],zerolinecolor=colors['neutral'],title_font={'color':colors['ink']},tickfont={'color':colors['ink']})
    fig.update_yaxes(color=colors['ink'],gridcolor=colors['grid'],zerolinecolor=colors['neutral'],title_font={'color':colors['ink']},tickfont={'color':colors['ink']})
    if 'coloraxis' in fig.layout:
        fig.update_coloraxes(colorscale=[[i/(len(colors['scale'])-1),c] for i,c in enumerate(colors['scale'])],colorbar={'tickfont':{'color':colors['ink']},'title':{'font':{'color':colors['ink']}}})
    for trace in fig.data:
        if getattr(trace,'marker',None) is not None and trace.marker.color is not None and not isinstance(trace.marker.color,(int,float)):
            trace.marker.color=recolor(trace.marker.color)
        if getattr(trace,'line',None) is not None and trace.line.color is not None:
            trace.line.color=recolor(trace.line.color)
        if isinstance(trace,go.Heatmap):
            trace.textfont={'color':colors['ink'],'size':10}
            trace.colorscale=[[i/(len(colors['scale'])-1),c] for i,c in enumerate(colors['scale'])]
            trace.colorbar={'tickfont':{'color':colors['ink']},'title':{'font':{'color':colors['ink']}}}
    fig.update_annotations(font={'color':colors['ink']})
    for shape in fig.layout.shapes or []:
        if shape.line and shape.line.color: shape.line.color=recolor(shape.line.color)
    return fig

def money_axis(fig, axis='y'):
    fig.update_layout(hovermode='closest',font={'family':'Outfit, sans-serif'},paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',margin={'l':60,'r':20,'t':55,'b':45})
    fig.update_yaxes(gridcolor='#E3E9EE',zerolinecolor='#93A0AA',title_text='INR lakh',tickformat=',.0f',ticksuffix=' L')
    fig.update_xaxes(showgrid=False)
    return theme_chart(fig)

def annual_sales(df):
    x=df.groupby('Source_Year',as_index=False).agg(Net_Sales=('Net_Sales','sum'),Transactions=('Order_ID','size'))
    status='2026 supplied rows' if df.Date_Status_at_Review.eq('Future-dated after review date').any() else '2026 through 3 Dec'
    labels=[status if y==2026 else f'{y} source file' for y in x.Source_Year]
    palette={2024:NAVY,2025:TEAL,2026:GOLD}
    fig=go.Figure(go.Bar(x=labels,y=x.Net_Sales/100000,marker_color=[palette[int(y)] for y in x.Source_Year],text=[f'{v/100000:,.1f} L' for v in x.Net_Sales],textposition='outside',customdata=x[['Transactions']].values,hovertemplate='%{x}<br>Net sales: INR %{y:,.2f} lakh<br>Transactions: %{customdata[0]}<extra></extra>'))
    fig.update_layout(title='Annual file totals and 2026-to-date sales',yaxis_title='Net sales (INR lakh)',xaxis_title='',showlegend=False,margin={'l':65,'r':20,'t':55,'b':55})
    fig.update_yaxes(tickformat=',.0f',ticksuffix=' L',gridcolor='#E3E9EE',rangemode='tozero')
    return theme_chart(fig)

def monthly_sales(df):
    d=df.copy(); d['Month']=pd.to_datetime(d.Order_Date).dt.month
    fig=go.Figure()
    for year,color in [(2024,NAVY),(2025,TEAL),(2026,GOLD)]:
        g=d[(d.Source_Year.eq(year))&d.Date_Status_at_Review.ne('Future-dated after review date')].groupby('Month').Net_Sales.sum().reindex(range(1,13),fill_value=0)
        if d.Source_Year.eq(year).any(): fig.add_trace(go.Scatter(x=MONTHS,y=g.values/100000,name=f'{year}'+(' to 3 Dec' if year==2026 else ''),mode='lines+markers',line={'color':color,'width':2},hovertemplate='%{x}<br>INR %{y:,.2f} lakh<extra>%{fullData.name}</extra>'))
    future=d[d.Date_Status_at_Review.eq('Future-dated after review date')]
    if len(future):
        g=future.groupby(pd.to_datetime(future.Order_Date).dt.month).Net_Sales.sum()
        fig.add_trace(go.Scatter(x=[MONTHS[i-1] for i in g.index],y=g.values/100000,name='2026 future-dated rows',mode='markers',marker={'color':RED,'size':11,'symbol':'diamond'},hovertemplate='%{x}<br>INR %{y:,.2f} lakh<extra>Future-dated source rows</extra>'))
    fig.update_layout(title='Monthly net sales: source years vs 2026 future-dated rows',xaxis_title='Month',yaxis_title='Net sales (INR lakh)',legend_title='Period',margin={'l':65,'r':20,'t':55,'b':45})
    fig.update_yaxes(tickformat=',.0f',ticksuffix=' L',gridcolor='#E3E9EE',rangemode='tozero')
    return theme_chart(fig)

def seasonality_heatmap(df):
    d=df.copy();d['Month']=pd.to_datetime(d.Order_Date).dt.month
    rows=[];labels=[]
    for year in sorted(d.Source_Year.unique()):
        g=d[(d.Source_Year.eq(year))&d.Date_Status_at_Review.ne('Future-dated after review date')].groupby('Month').Net_Sales.sum().reindex(range(1,13),fill_value=0)
        rows.append((g/100000).tolist());labels.append(f'{year}'+(' through Dec 3' if year==2026 else ''))
    future=d[d.Date_Status_at_Review.eq('Future-dated after review date')]
    if len(future):
        g=future.groupby(pd.to_datetime(future.Order_Date).dt.month).Net_Sales.sum().reindex(range(1,13),fill_value=0)
        rows.append((g/100000).tolist());labels.append('2026 future-dated')
    fig=go.Figure(go.Heatmap(z=rows,x=MONTHS,y=labels,colorscale=[[0,'#F2F7F7'],[.55,'#79B8B4'],[1,TEAL]],colorbar={'title':'INR lakh'},hovertemplate='%{y}<br>%{x}: INR %{z:,.2f} lakh<extra></extra>',text=[[f'{v:.1f}' if v else '' for v in row] for row in rows],texttemplate='%{text}',textfont={'size':10,'color':NAVY},zmin=0))
    fig.update_layout(title='Monthly sales seasonality by year',xaxis_title='Month',yaxis_title='',margin={'l':130,'r':20,'t':55,'b':45})
    return theme_chart(fig)

def regional_scatter(df):
    x=df.groupby('Region',as_index=False).agg(Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum'),Transactions=('Order_ID','size'))
    x['Margin_Pct']=100*x.Estimated_Contribution_Profit/x.Net_Sales
    fig=px.scatter(x,x=x.Net_Sales/100000,y=x.Estimated_Contribution_Profit/100000,size=x.Transactions,color=x.Margin_Pct,text='Region',color_continuous_scale=[[0,RED],[.5,GOLD],[1,TEAL]],labels={'x':'Net sales (INR lakh)','y':'Estimated contribution profit (INR lakh)','color':'Margin (%)'},title='Regional net sales vs estimated contribution profit',custom_data=['Transactions','Margin_Pct'])
    fig.update_traces(textposition='top center',hovertemplate='%{text}<br>Sales INR %{x:,.2f} lakh<br>Contribution INR %{y:,.2f} lakh<br>Margin %{customdata[1]:.1f}%<br>Transactions %{customdata[0]}<extra></extra>')
    fig.update_layout(xaxis_title='Net sales (INR lakh)',yaxis_title='Estimated contribution profit (INR lakh)',margin={'l':65,'r':20,'t':55,'b':45})
    fig.update_yaxes(zeroline=True,zerolinecolor='#7D8993',gridcolor='#E3E9EE')
    return theme_chart(fig)

def regional_margin(df):
    x=df.groupby('Region',as_index=False).agg(Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum'))
    x['Margin_Pct']=100*x.Estimated_Contribution_Profit/x.Net_Sales
    x=x.sort_values('Margin_Pct')
    fig=go.Figure(go.Bar(x=x.Margin_Pct,y=x.Region,orientation='h',marker_color=[RED if v==x.Margin_Pct.min() else TEAL for v in x.Margin_Pct],text=[f'{v:.1f}%' for v in x.Margin_Pct],textposition='outside',customdata=x[['Net_Sales','Estimated_Contribution_Profit']].values,hovertemplate='%{y}<br>Estimated margin %{x:.1f}%<br>Sales INR %{customdata[0]:,.0f}<br>Contribution INR %{customdata[1]:,.0f}<extra></extra>'))
    fig.update_layout(title='Estimated contribution margin by region',xaxis_title='Estimated contribution margin (%)',yaxis_title='',margin={'l':75,'r':45,'t':55,'b':45})
    fig.update_xaxes(zeroline=True,gridcolor='#E3E9EE',ticksuffix='%')
    return theme_chart(fig)

def category_contribution(df):
    x=df.groupby('Category',as_index=False).agg(Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum'))
    x['Sales_Share_Pct']=100*x.Net_Sales/x.Net_Sales.sum();x['Margin_Pct']=100*x.Estimated_Contribution_Profit/x.Net_Sales
    fig=go.Figure()
    fig.add_trace(go.Bar(name='Net sales',x=x.Category,y=x.Net_Sales/100000,marker_color=TEAL,customdata=x[['Sales_Share_Pct','Margin_Pct']].values,hovertemplate='%{x}<br>Net sales INR %{y:,.2f} lakh<br>Sales share %{customdata[0]:.1f}%<br>Contribution margin %{customdata[1]:.1f}%<extra></extra>'))
    fig.add_trace(go.Bar(name='Est. contribution profit',x=x.Category,y=x.Estimated_Contribution_Profit/100000,marker_color=GOLD,hovertemplate='%{x}<br>Estimated contribution INR %{y:,.2f} lakh<extra></extra>'))
    fig.update_layout(title='Category sales and contribution',barmode='group',xaxis_title='Category',yaxis_title='INR lakh',legend_title='Measure',margin={'l':65,'r':20,'t':55,'b':55})
    fig.update_yaxes(tickformat=',.0f',ticksuffix=' L',gridcolor='#E3E9EE',rangemode='tozero')
    return theme_chart(fig)

def subcategory_contribution(df):
    x=df.groupby(['Category','Subcategory'],as_index=False).agg(Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum'))
    x=x.sort_values(['Category','Net_Sales'],ascending=[True,True]);x['Label']=x.Category+' | '+x.Subcategory
    fig=go.Figure()
    fig.add_trace(go.Bar(name='Net sales',y=x.Label,x=x.Net_Sales/100000,orientation='h',marker_color=TEAL,hovertemplate='%{y}<br>Net sales INR %{x:,.2f} lakh<extra></extra>'))
    fig.add_trace(go.Bar(name='Est. contribution profit',y=x.Label,x=x.Estimated_Contribution_Profit/100000,orientation='h',marker_color=GOLD,hovertemplate='%{y}<br>Estimated contribution INR %{x:,.2f} lakh<extra></extra>'))
    fig.update_layout(title='Subcategory sales and estimated contribution',barmode='group',xaxis_title='INR lakh',yaxis_title='',legend_title='Measure',height=max(430,24*len(x)+100),margin={'l':190,'r':20,'t':55,'b':45})
    fig.update_xaxes(tickformat=',.0f',ticksuffix=' L',gridcolor='#E3E9EE',rangemode='tozero')
    return theme_chart(fig)

def discount_scatter(df):
    x=df.copy();x['Discount_Percent']=100*x.Discount_Pct;x['Margin_Percent']=100*x.Estimated_Contribution_Margin
    colors=chart_palette()
    fig=px.scatter(x,x='Discount_Percent',y='Margin_Percent',color='Category',color_discrete_sequence=[colors['sales'],colors['profit'],colors['support'],colors['warning'],colors['series_a']],opacity=.48,labels={'Discount_Percent':'Discount (%)','Margin_Percent':'Estimated contribution margin (%)'},title='Discount versus estimated contribution margin',hover_data={'Order_ID':True,'Net_Sales':':,.0f','Estimated_Contribution_Profit':':,.0f','Discount_Percent':':.1f','Margin_Percent':':.1f'})
    fig.add_hline(y=0,line_color=RED,line_dash='dash',annotation_text='Zero contribution margin',annotation_position='bottom right')
    fig.update_layout(xaxis_title='Discount (%)',yaxis_title='Estimated contribution margin (%)',margin={'l':65,'r':25,'t':55,'b':45})
    # Force the scale to include every real observation, including negative margins.
    ymin=float(x.Margin_Percent.min());ymax=float(x.Margin_Percent.max())
    fig.update_yaxes(range=[min(0,ymin-2),max(0,ymax+2)],gridcolor='#E3E9EE',ticksuffix='%')
    fig.update_xaxes(range=[-1,100*x.Discount_Pct.max()+2],gridcolor='#E3E9EE',ticksuffix='%')
    return theme_chart(fig)

def discount_band_profit(df):
    order=['0%','>0-10%','>10-20%','>20%']
    x=df.groupby('Discount_Band',as_index=False).agg(Transactions=('Order_ID','size'),Net_Sales=('Net_Sales','sum'),Estimated_Contribution_Profit=('Estimated_Contribution_Profit','sum'))
    x=x.set_index('Discount_Band').reindex(order).reset_index().fillna(0)
    values=x.Estimated_Contribution_Profit/100000
    fig=go.Figure(go.Bar(x=x.Discount_Band,y=values,marker_color=[TEAL if v>=0 else RED for v in values],text=[f'{v:,.2f} L' for v in values],textposition='outside',customdata=x[['Transactions','Net_Sales']].values,hovertemplate='%{x}<br>Estimated contribution INR %{y:,.3f} lakh<br>Net sales INR %{customdata[1]:,.0f}<br>Transactions %{customdata[0]}<extra></extra>'))
    fig.update_layout(title='Total estimated contribution by discount band',xaxis_title='Discount band',yaxis_title='Estimated contribution (INR lakh)',margin={'l':75,'r':25,'t':55,'b':45},showlegend=False)
    low=min(float(values.min()),0);high=max(float(values.max()),0)
    fig.update_yaxes(range=[low*1.25 if low else -0.02,high*1.15 if high else 0.1],zeroline=True,zerolinecolor=NAVY,gridcolor='#E3E9EE',tickformat=',.1f',ticksuffix=' L')
    return theme_chart(fig)
