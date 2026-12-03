"""Plotly charts for the five official management questions."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from theme import get_theme_tokens

MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def chart_palette(theme_mode: str | None = None) -> dict:
    """Return the active chart palette for Midnight Ember (dark) or Spring Bloom (light)."""
    return get_theme_tokens(theme_mode)['chart']


def theme_chart(fig: go.Figure, theme_mode: str | None = None) -> go.Figure:
    """Apply unified typography, transparent surfaces, and accessible contrast to any Plotly figure."""
    t = get_theme_tokens(theme_mode)
    c = t['chart']
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'family': 'Bricolage Grotesque, sans-serif', 'size': 13, 'color': c['ink']},
        title={'font': {'family': 'Syne, sans-serif', 'size': 15, 'color': c['ink']}, 'x': 0.01, 'xanchor': 'left', 'automargin': True},
        legend={'font': {'color': c['ink'], 'size': 12}, 'title': {'font': {'color': c['ink'], 'size': 12}}, 'bgcolor': 'rgba(0,0,0,0)'},
        hoverlabel={
            'font_family': 'Bricolage Grotesque, sans-serif',
            'bgcolor': t['tooltip_bg'],
            'bordercolor': t['tooltip_border'],
            'font': {'color': c['ink'], 'size': 12},
        },
        colorway=c['discrete'],
    )
    fig.update_xaxes(
        color=c['ink'],
        gridcolor=c['grid'],
        zerolinecolor=c['neutral'],
        linecolor=c['grid'],
        title_font={'color': c['ink'], 'size': 12},
        tickfont={'color': c['ink'], 'size': 11},
    )
    fig.update_yaxes(
        color=c['ink'],
        gridcolor=c['grid'],
        zerolinecolor=c['neutral'],
        linecolor=c['grid'],
        title_font={'color': c['ink'], 'size': 12},
        tickfont={'color': c['ink'], 'size': 11},
    )
    if 'coloraxis' in fig.layout:
        scale = c['scale_div']
        fig.update_coloraxes(
            colorscale=[[i / (len(scale) - 1), col] for i, col in enumerate(scale)],
            colorbar={'tickfont': {'color': c['ink'], 'size': 11}, 'title': {'font': {'color': c['ink'], 'size': 12}}},
        )
    for trace in fig.data:
        if isinstance(trace, (go.Bar, go.Scatter)) and getattr(trace, 'text', None) is not None:
            trace.textfont = {'color': c['ink'], 'size': 11, 'family': 'Bricolage Grotesque, sans-serif'}
        if isinstance(trace, go.Heatmap):
            trace.textfont = {'color': c['ink'], 'size': 11, 'family': 'Bricolage Grotesque, sans-serif'}
            trace.colorbar = {'tickfont': {'color': c['ink'], 'size': 11}, 'title': {'font': {'color': c['ink'], 'size': 12}}}
    fig.update_annotations(font={'color': c['ink'], 'family': 'Syne, sans-serif', 'size': 13})
    return fig


def annual_sales(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    c = chart_palette(theme_mode)
    x = df.groupby('Source_Year', as_index=False).agg(Net_Sales=('Net_Sales', 'sum'), Transactions=('Order_ID', 'size'))
    status = '2026 supplied' if df.Date_Status_at_Review.eq('Future-dated after review date').any() else '2026 to 3 Dec'
    labels = [status if y == 2026 else f'{y} full year' for y in x.Source_Year]
    palette = {2024: c['series_a'], 2025: c['sales'], 2026: c['profit']}
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=x.Net_Sales / 100000,
            marker_color=[palette.get(int(y), c['sales']) for y in x.Source_Year],
            text=[f'{v / 100000:,.1f} L' for v in x.Net_Sales],
            textposition='outside',
            cliponaxis=False,
            customdata=x[['Transactions']].values,
            hovertemplate='%{x}<br>Net sales: INR %{y:,.2f} lakh<br>Transactions: %{customdata[0]}<extra></extra>',
        )
    )
    ymax = float((x.Net_Sales / 100000).max()) if len(x) else 10.0
    fig.update_layout(
        title='Annual totals & 2026 YTD',
        yaxis_title='Net sales (INR lakh)',
        xaxis_title='',
        showlegend=False,
        margin={'l': 65, 'r': 24, 't': 58, 'b': 52},
    )
    fig.update_yaxes(tickformat=',.0f', ticksuffix=' L', range=[0, ymax * 1.18 if ymax else 10], rangemode='tozero')
    fig.update_xaxes(showgrid=False)
    return theme_chart(fig, theme_mode)


def monthly_sales(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    c = chart_palette(theme_mode)
    d = df.copy()
    d['Month'] = pd.to_datetime(d.Order_Date).dt.month
    fig = go.Figure()
    for year, color in [(2024, c['series_a']), (2025, c['sales']), (2026, c['profit'])]:
        g = (
            d[(d.Source_Year.eq(year)) & d.Date_Status_at_Review.ne('Future-dated after review date')]
            .groupby('Month')
            .Net_Sales.sum()
            .reindex(range(1, 13), fill_value=0)
        )
        if d.Source_Year.eq(year).any():
            fig.add_trace(
                go.Scatter(
                    x=MONTHS,
                    y=g.values / 100000,
                    name=f'{year}' + (' to 3 Dec' if year == 2026 else ''),
                    mode='lines+markers',
                    line={'color': color, 'width': 2.5},
                    marker={'color': color, 'size': 6},
                    hovertemplate='%{x}<br>INR %{y:,.2f} lakh<extra>%{fullData.name}</extra>',
                )
            )
    future = d[d.Date_Status_at_Review.eq('Future-dated after review date')]
    if len(future):
        g = future.groupby(pd.to_datetime(future.Order_Date).dt.month).Net_Sales.sum()
        fig.add_trace(
            go.Scatter(
                x=[MONTHS[i - 1] for i in g.index],
                y=g.values / 100000,
                name='2026 future-dated rows',
                mode='markers',
                marker={'color': c['warning'], 'size': 11, 'symbol': 'diamond'},
                hovertemplate='%{x}<br>INR %{y:,.2f} lakh<extra>Future-dated source rows</extra>',
            )
        )
    fig.update_layout(
        title='Monthly net sales by year',
        xaxis_title='Month',
        yaxis_title='Net sales (INR lakh)',
        legend_title='Period',
        margin={'l': 65, 'r': 24, 't': 58, 'b': 48},
    )
    fig.update_yaxes(tickformat=',.0f', ticksuffix=' L', rangemode='tozero')
    fig.update_xaxes(showgrid=False)
    return theme_chart(fig, theme_mode)


def seasonality_heatmap(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    c = chart_palette(theme_mode)
    is_dark = (theme_mode or 'dark') == 'dark'
    heatmap_scale = (
        [[0.0, '#181415'], [0.35, '#4A261E'], [0.7, '#994726'], [1.0, '#D47533']]
        if is_dark
        else [[0.0, '#F4FAF6'], [0.35, '#DDF0E4'], [0.7, '#B4DEC5'], [1.0, '#77B99A']]
    )
    d = df.copy()
    d['Month'] = pd.to_datetime(d.Order_Date).dt.month
    rows, labels = [], []
    for year in sorted(d.Source_Year.unique()):
        g = (
            d[(d.Source_Year.eq(year)) & d.Date_Status_at_Review.ne('Future-dated after review date')]
            .groupby('Month')
            .Net_Sales.sum()
            .reindex(range(1, 13), fill_value=0)
        )
        rows.append((g / 100000).tolist())
        labels.append(f'{year}' + (' through Dec 3' if year == 2026 else ''))
    future = d[d.Date_Status_at_Review.eq('Future-dated after review date')]
    if len(future):
        g = future.groupby(pd.to_datetime(future.Order_Date).dt.month).Net_Sales.sum().reindex(range(1, 13), fill_value=0)
        rows.append((g / 100000).tolist())
        labels.append('2026 future-dated')
    fig = go.Figure(
        go.Heatmap(
            z=rows,
            x=MONTHS,
            y=labels,
            colorscale=heatmap_scale,
            colorbar={'title': 'INR lakh'},
            hovertemplate='%{y}<br>%{x}: INR %{z:,.2f} lakh<extra></extra>',
            text=[[f'{v:.1f}' if v else '' for v in row] for row in rows],
            texttemplate='%{text}',
            textfont={'size': 11, 'color': c['ink']},
            zmin=0,
        )
    )
    fig.update_layout(title='Monthly sales seasonality by year', xaxis_title='Month', yaxis_title='', margin={'l': 135, 'r': 24, 't': 58, 'b': 48})
    fig.update_yaxes(type='category', showgrid=False)
    return theme_chart(fig, theme_mode)


def regional_scatter(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    c = chart_palette(theme_mode)
    x = df.groupby('Region', as_index=False).agg(
        Net_Sales=('Net_Sales', 'sum'),
        Estimated_Contribution_Profit=('Estimated_Contribution_Profit', 'sum'),
        Transactions=('Order_ID', 'size'),
    )
    x['Margin_Pct'] = 100 * x.Estimated_Contribution_Profit / x.Net_Sales.replace(0, pd.NA)
    x['Sales_Lakh'] = x.Net_Sales / 100000
    x['Profit_Lakh'] = x.Estimated_Contribution_Profit / 100000
    scale = c['scale_div']
    fig = px.scatter(
        x,
        x='Sales_Lakh',
        y='Profit_Lakh',
        size='Transactions',
        size_max=44,
        color='Margin_Pct',
        text='Region',
        color_continuous_scale=[[i / (len(scale) - 1), col] for i, col in enumerate(scale)],
        labels={'Sales_Lakh': 'Net sales (INR lakh)', 'Profit_Lakh': 'Estimated contribution profit (INR lakh)', 'Margin_Pct': 'Margin (%)'},
        title='Regional net sales vs estimated contribution profit',
        custom_data=['Transactions', 'Margin_Pct'],
    )
    pos_map = {'Central': 'bottom center', 'South': 'top center', 'East': 'middle right', 'North': 'top center', 'West': 'top center'}
    text_positions = [pos_map.get(r, 'top center') for r in x['Region']]
    fig.update_traces(
        textposition=text_positions,
        marker={'line': {'width': 1.5, 'color': c['ink']}},
        hovertemplate='%{text}<br>Sales INR %{x:,.2f} lakh<br>Contribution INR %{y:,.2f} lakh<br>Margin %{customdata[1]:.1f}%<br>Transactions %{customdata[0]}<extra></extra>',
    )
    fig.update_layout(
        xaxis_title='Net sales (INR lakh)',
        yaxis_title='Estimated contribution profit (INR lakh)',
        margin={'l': 65, 'r': 32, 't': 58, 'b': 48},
    )
    ymin = float(x['Profit_Lakh'].min()) if len(x) else 0.0
    ymax = float(x['Profit_Lakh'].max()) if len(x) else 20.0
    fig.update_yaxes(zeroline=True, range=[min(0, ymin - 2), ymax * 1.18 if ymax > 0 else 20])
    return theme_chart(fig, theme_mode)


def regional_margin(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    c = chart_palette(theme_mode)
    x = df.groupby('Region', as_index=False).agg(Net_Sales=('Net_Sales', 'sum'), Estimated_Contribution_Profit=('Estimated_Contribution_Profit', 'sum'))
    x['Margin_Pct'] = 100 * x.Estimated_Contribution_Profit / x.Net_Sales.replace(0, pd.NA)
    x = x.sort_values('Margin_Pct')
    min_val = x.Margin_Pct.min()
    fig = go.Figure(
        go.Bar(
            x=x.Margin_Pct,
            y=x.Region,
            orientation='h',
            marker_color=[c['warning'] if v == min_val else c['sales'] for v in x.Margin_Pct],
            text=[f'{v:.1f}%' for v in x.Margin_Pct],
            textposition='outside',
            cliponaxis=False,
            customdata=x[['Net_Sales', 'Estimated_Contribution_Profit']].values,
            hovertemplate='%{y}<br>Estimated margin %{x:.1f}%<br>Sales INR %{customdata[0]:,.0f}<br>Contribution INR %{customdata[1]:,.0f}<extra></extra>',
        )
    )
    xmax = float(x.Margin_Pct.max()) if len(x) and pd.notna(x.Margin_Pct.max()) else 25.0
    fig.update_layout(
        title='Estimated contribution margin by region',
        xaxis_title='Estimated contribution margin (%)',
        yaxis_title='',
        margin={'l': 85, 'r': 52, 't': 58, 'b': 48},
    )
    fig.update_xaxes(zeroline=True, ticksuffix='%', range=[0, xmax * 1.18 if xmax > 0 else 25])
    fig.update_yaxes(showgrid=False)
    return theme_chart(fig, theme_mode)


def category_contribution(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    c = chart_palette(theme_mode)
    x = df.groupby('Category', as_index=False).agg(Net_Sales=('Net_Sales', 'sum'), Estimated_Contribution_Profit=('Estimated_Contribution_Profit', 'sum'))
    total_sales = x.Net_Sales.sum()
    x['Sales_Share_Pct'] = 100 * x.Net_Sales / total_sales if total_sales else 0
    x['Margin_Pct'] = 100 * x.Estimated_Contribution_Profit / x.Net_Sales.replace(0, pd.NA)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name='Net sales',
            x=x.Category,
            y=x.Net_Sales / 100000,
            marker_color=c['sales'],
            customdata=x[['Sales_Share_Pct', 'Margin_Pct']].values,
            hovertemplate='%{x}<br>Net sales INR %{y:,.2f} lakh<br>Sales share %{customdata[0]:.1f}%<br>Contribution margin %{customdata[1]:.1f}%<extra></extra>',
        )
    )
    fig.add_trace(
        go.Bar(
            name='Est. contribution profit',
            x=x.Category,
            y=x.Estimated_Contribution_Profit / 100000,
            marker_color=c['profit'],
            hovertemplate='%{x}<br>Estimated contribution INR %{y:,.2f} lakh<extra></extra>',
        )
    )
    fig.update_layout(
        title='Category sales and contribution',
        barmode='group',
        xaxis_title='Category',
        yaxis_title='INR lakh',
        legend_title='Measure',
        margin={'l': 65, 'r': 24, 't': 58, 'b': 52},
    )
    fig.update_yaxes(tickformat=',.0f', ticksuffix=' L', rangemode='tozero')
    fig.update_xaxes(showgrid=False)
    return theme_chart(fig, theme_mode)


def subcategory_contribution(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    c = chart_palette(theme_mode)
    x = df.groupby(['Category', 'Subcategory'], as_index=False).agg(
        Net_Sales=('Net_Sales', 'sum'), Estimated_Contribution_Profit=('Estimated_Contribution_Profit', 'sum')
    )
    x = x.sort_values(['Category', 'Net_Sales'], ascending=[True, True])
    x['Label'] = x.Category + ' | ' + x.Subcategory
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name='Net sales',
            y=x.Label,
            x=x.Net_Sales / 100000,
            orientation='h',
            marker_color=c['sales'],
            hovertemplate='%{y}<br>Net sales INR %{x:,.2f} lakh<extra></extra>',
        )
    )
    fig.add_trace(
        go.Bar(
            name='Est. contribution profit',
            y=x.Label,
            x=x.Estimated_Contribution_Profit / 100000,
            orientation='h',
            marker_color=c['profit'],
            hovertemplate='%{y}<br>Estimated contribution INR %{x:,.2f} lakh<extra></extra>',
        )
    )
    fig.update_layout(
        title='Subcategory sales and estimated contribution',
        barmode='group',
        xaxis_title='INR lakh',
        yaxis_title='',
        legend_title='Measure',
        height=max(430, 26 * len(x) + 100),
        margin={'l': 195, 'r': 24, 't': 58, 'b': 48},
    )
    fig.update_xaxes(tickformat=',.0f', ticksuffix=' L', rangemode='tozero')
    fig.update_yaxes(showgrid=False)
    return theme_chart(fig, theme_mode)


def discount_scatter(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    c = chart_palette(theme_mode)
    x = df.copy()
    x['Discount_Percent'] = 100 * x.Discount_Pct
    x['Margin_Percent'] = 100 * x.Estimated_Contribution_Margin
    fig = px.scatter(
        x,
        x='Discount_Percent',
        y='Margin_Percent',
        color='Category',
        color_discrete_sequence=[c['sales'], c['profit'], c['series_a'], c['warning'], c['support']],
        opacity=0.62,
        labels={'Discount_Percent': 'Discount (%)', 'Margin_Percent': 'Estimated contribution margin (%)'},
        title='Discount versus estimated contribution margin',
        hover_data={'Order_ID': True, 'Net_Sales': ':,.0f', 'Estimated_Contribution_Profit': ':,.0f', 'Discount_Percent': ':.1f', 'Margin_Percent': ':.1f'},
    )
    fig.add_hline(
        y=0,
        line_color=c['warning'],
        line_dash='dash',
        annotation_text='Zero contribution margin',
        annotation_position='bottom right',
    )
    fig.update_layout(
        xaxis_title='Discount (%)',
        yaxis_title='Estimated contribution margin (%)',
        margin={'l': 65, 'r': 28, 't': 58, 'b': 48},
    )
    ymin = float(x.Margin_Percent.min()) if len(x) else -10.0
    ymax = float(x.Margin_Percent.max()) if len(x) else 40.0
    xmax = float(100 * x.Discount_Pct.max()) if len(x) else 30.0
    fig.update_yaxes(range=[min(0, ymin - 3), max(0, ymax + 3)], ticksuffix='%')
    fig.update_xaxes(range=[-1, xmax + 2], ticksuffix='%')
    return theme_chart(fig, theme_mode)


def discount_band_profit(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    c = chart_palette(theme_mode)
    order = ['0%', '>0-10%', '>10-20%', '>20%']
    x = df.groupby('Discount_Band', observed=False, as_index=False).agg(
        Transactions=('Order_ID', 'size'),
        Net_Sales=('Net_Sales', 'sum'),
        Estimated_Contribution_Profit=('Estimated_Contribution_Profit', 'sum'),
    )
    x = x.set_index('Discount_Band').reindex(order).reset_index().fillna(0)
    values = x.Estimated_Contribution_Profit / 100000
    fig = go.Figure(
        go.Bar(
            x=x.Discount_Band,
            y=values,
            marker_color=[c['sales'] if v >= 0 else c['warning'] for v in values],
            text=[f'{v:,.2f} L' for v in values],
            textposition='outside',
            cliponaxis=False,
            customdata=x[['Transactions', 'Net_Sales']].values,
            hovertemplate='%{x}<br>Estimated contribution INR %{y:,.3f} lakh<br>Net sales INR %{customdata[1]:,.0f}<br>Transactions %{customdata[0]}<extra></extra>',
        )
    )
    fig.update_layout(
        title='Total estimated contribution by discount band',
        xaxis_title='Discount band',
        yaxis_title='Estimated contribution (INR lakh)',
        margin={'l': 75, 'r': 25, 't': 58, 'b': 48},
        showlegend=False,
    )
    low = min(float(values.min()), 0)
    high = max(float(values.max()), 0)
    y_bottom = min(low - max(high * 0.16, 2.8), -3.2) if low < 0 else -0.2
    fig.update_yaxes(
        range=[y_bottom, high * 1.18 if high else 1.0],
        zeroline=True,
        tickformat=',.1f',
        ticksuffix=' L',
    )
    fig.update_xaxes(showgrid=False)
    return theme_chart(fig, theme_mode)


def decision_priority_chart(df: pd.DataFrame, theme_mode: str | None = None) -> go.Figure:
    """Two-panel executive evidence chart pairing discount-band contribution and regional margin."""
    c = chart_palette(theme_mode)
    order = ['0%', '>0-10%', '>10-20%', '>20%']
    bands = df.groupby('Discount_Band', observed=False, as_index=False).agg(
        Estimated_Contribution_Profit=('Estimated_Contribution_Profit', 'sum'),
        Transactions=('Order_ID', 'size'),
    )
    bands = bands.set_index('Discount_Band').reindex(order).reset_index().fillna(0)
    band_vals = bands.Estimated_Contribution_Profit / 100000

    reg = df.groupby('Region', as_index=False).agg(
        Net_Sales=('Net_Sales', 'sum'),
        Estimated_Contribution_Profit=('Estimated_Contribution_Profit', 'sum'),
    )
    reg['Margin_Pct'] = 100 * reg.Estimated_Contribution_Profit / reg.Net_Sales.replace(0, pd.NA)
    reg = reg.sort_values('Margin_Pct')
    min_reg = reg.Margin_Pct.min()

    fig = make_subplots(
        rows=1,
        cols=2,
        horizontal_spacing=0.16,
        subplot_titles=(
            '01 · Discount band profit (INR L)',
            '02 · Regional margin (%)',
        ),
    )
    fig.add_trace(
        go.Bar(
            x=bands.Discount_Band,
            y=band_vals,
            marker_color=[c['warning'] if (b == '>20%' or v < 0) else c['sales'] for b, v in zip(bands.Discount_Band, band_vals)],
            text=[f'{v:,.2f} L' for v in band_vals],
            textposition='outside',
            cliponaxis=False,
            showlegend=False,
            customdata=bands[['Transactions']].values,
            hovertemplate='Band %{x}<br>Contribution INR %{y:,.2f} lakh<br>Transactions %{customdata[0]}<extra></extra>',
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=reg.Margin_Pct,
            y=reg.Region,
            orientation='h',
            marker_color=[c['warning'] if v == min_reg else c['series_a'] for v in reg.Margin_Pct],
            text=[f'{v:.1f}%' for v in reg.Margin_Pct],
            textposition='outside',
            cliponaxis=False,
            showlegend=False,
            hovertemplate='%{y}<br>Est. margin %{x:.1f}%<extra></extra>',
        ),
        row=1,
        col=2,
    )
    fig.update_layout(
        title='Executive decision evidence: the two priority signals',
        margin={'l': 60, 'r': 55, 't': 82, 'b': 48},
        height=400,
    )
    low = min(float(band_vals.min()), 0)
    high = max(float(band_vals.max()), 0)
    y_bottom = min(low - max(high * 0.16, 2.8), -3.2) if low < 0 else -0.2
    fig.update_yaxes(range=[y_bottom, high * 1.18 if high else 1.0], ticksuffix=' L', row=1, col=1)
    fig.update_xaxes(showgrid=False, row=1, col=1)
    xmax = float(reg.Margin_Pct.max()) if len(reg) and pd.notna(reg.Margin_Pct.max()) else 25.0
    fig.update_xaxes(range=[0, xmax * 1.24 if xmax > 0 else 25], ticksuffix='%', row=1, col=2)
    fig.update_yaxes(showgrid=False, row=1, col=2)
    return theme_chart(fig, theme_mode)
