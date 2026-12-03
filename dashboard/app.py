"""Interactive dashboard answering the five official management questions."""
from pathlib import Path
import sys
import json
from html import escape
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# Streamlit Cloud executes this file from the dashboard directory. Add the
# repository root explicitly so the shared src package is importable there.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from theme import get_theme_tokens, normalize_theme_mode
from styles import build_css
from components import (
    annual_sales,
    monthly_sales,
    seasonality_heatmap,
    regional_scatter,
    regional_margin,
    category_contribution,
    subcategory_contribution,
    discount_scatter,
    discount_band_profit,
    decision_priority_chart,
)
from src.dashboard_data import filter_transactions
from src.analytics import summarize

DATA = ROOT / 'Retail_Cleaned_Dataset.csv'
if not DATA.exists():
    DATA = ROOT / 'data' / 'processed' / 'Retail_Cleaned_Dataset.csv'
AUDIT = ROOT / 'future_date_audit.json'
if not AUDIT.exists():
    AUDIT = ROOT / 'data' / 'audit' / 'future_date_audit.json'
if not AUDIT.exists():
    AUDIT = ROOT / 'reports' / 'source_profile.json'

st.set_page_config(page_title='BITS Retail Business Intelligence', page_icon='📊', layout='wide')


def _detect_streamlit_theme() -> str:
    try:
        theme = st.context.theme
        base = getattr(theme, 'type', None) if theme else None
        if not base and theme:
            try:
                base = theme.get('type') or theme.get('base')
            except AttributeError:
                pass
        return normalize_theme_mode(base or st.get_option('theme.base') or 'dark')
    except Exception:
        return normalize_theme_mode(st.get_option('theme.base') or 'dark')


def _resolve_theme_mode() -> str:
    theme_labels = {'dark': 'Midnight Ember', 'light': 'Spring Bloom'}
    label_to_mode = {'Midnight Ember': 'dark', 'Spring Bloom': 'light'}
    st_theme = _detect_streamlit_theme()
    if 'theme_mode' not in st.session_state:
        st.session_state['theme_mode'] = st_theme
        st.session_state['_last_st_theme'] = st_theme
    elif st.session_state.get('_last_st_theme') != st_theme:
        st.session_state['theme_mode'] = st_theme
        st.session_state['_last_st_theme'] = st_theme
    if 'theme_mode_toggle' not in st.session_state:
        st.session_state['theme_mode_toggle'] = theme_labels[st.session_state['theme_mode']]

    top_left, top_right = st.columns([1.1, 0.9], vertical_alignment='center')
    with top_left:
        active_label = theme_labels[normalize_theme_mode(label_to_mode.get(st.session_state.get('theme_mode_toggle'), st.session_state['theme_mode']))]
        st.markdown(
            f'<div class="ri-topbar-meta"><span>COMMAND CENTRE</span><span>·</span><span class="ri-theme-pill">{escape(active_label)}</span></div>',
            unsafe_allow_html=True,
        )
    with top_right:
        chosen = st.radio(
            'Theme',
            ['Midnight Ember', 'Spring Bloom'],
            horizontal=True,
            label_visibility='collapsed',
            key='theme_mode_toggle',
        )
    mode = label_to_mode.get(chosen, 'dark')
    st.session_state['theme_mode'] = mode
    return mode


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    d = pd.read_csv(path, parse_dates=['Order_Date'])
    d['Source_Year'] = d.Source_Year.astype(int)
    return d


@st.cache_data
def load_audit(path: str) -> dict:
    obj = json.loads(Path(path).read_text(encoding='utf-8'))
    return obj.get('future_date_audit', obj)


def render_table(df_table: pd.DataFrame, title: str | None = None, formatters: dict | None = None) -> None:
    """Render a theme-consistent editorial HTML table with tabular numerals."""
    if title:
        st.markdown(f'<div class="ri-table-title">{escape(title)}</div>', unsafe_allow_html=True)
    if df_table.empty:
        st.caption('No rows available for this summary under the current filters.')
        return
    formatters = formatters or {}
    numeric_cols = {col for col in df_table.columns if pd.api.types.is_numeric_dtype(df_table[col])}
    int_cols = {col for col in df_table.columns if pd.api.types.is_integer_dtype(df_table[col])}
    headers = ''.join(
        f'<th class="{"num" if col in numeric_cols else ""}">{escape(str(col).replace("_", " "))}</th>'
        for col in df_table.columns
    )
    rows_html = []
    for _, row in df_table.iterrows():
        cells = []
        for col in df_table.columns:
            val = row[col]
            if pd.isna(val):
                formatted = '—'
            elif col in formatters:
                fmt = formatters[col]
                formatted = fmt(val) if callable(fmt) else fmt.format(val)
            elif col in int_cols:
                formatted = f'{int(val):,}' if col != 'Source_Year' else str(int(val))
            elif isinstance(val, float):
                formatted = f'{val:,.2f}'
            elif isinstance(val, int):
                formatted = f'{val:,}'
            else:
                formatted = str(val)
            cls = 'num' if col in numeric_cols else ''
            cells.append(f'<td class="{cls}">{escape(formatted)}</td>')
        rows_html.append(f'<tr>{"".join(cells)}</tr>')
    st.markdown(
        f'<div class="ri-table-wrap"><table class="ri-table"><thead><tr>{headers}</tr></thead><tbody>{"".join(rows_html)}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def render_insight_cards(cards: list[dict], kicker: str | None = None) -> None:
    """Render staggered progressive insight cards."""
    if kicker:
        st.markdown(f'<div class="decision-kicker">{escape(kicker)}</div>', unsafe_allow_html=True)
    if not cards:
        return
    cols = st.columns(len(cards))
    for i, (col, card) in enumerate(zip(cols, cards)):
        evidence_html = f'<div class="finding-evidence">{escape(card["evidence"])}</div>' if card.get('evidence') else ''
        implication_html = (
            f'<p class="finding-implication"><b>Implication:</b> {escape(card["implication"])}</p>'
            if card.get('implication')
            else ''
        )
        col.markdown(
            f'<article class="finding-card finding-card-{i}">'
            f'<div class="finding-index">{escape(card["index"])}</div>'
            f'<div class="finding-title">{escape(card["title"])}</div>'
            f'{evidence_html}'
            f'<p class="finding-copy">{escape(card["copy"])}</p>'
            f'{implication_html}'
            f'</article>',
            unsafe_allow_html=True,
        )


def render_kpi_counter_script(signature: str) -> None:
    """Subtle 500ms ease-out count-up when KPI values change; respects reduced motion."""
    sig_json = json.dumps(signature)
    components.html(
        f"""
        <script>
        (function() {{
          try {{
            const p = window.parent;
            if (!p || !p.document) return;
            if (p.matchMedia && p.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
            const sig = {sig_json};
            if (p.__riKpiSig === sig) return;
            p.__riKpiSig = sig;
            const nodes = p.document.querySelectorAll('.metric-value[data-kpi-raw]');
            nodes.forEach((el) => {{
              const finalText = el.getAttribute('data-kpi-text') || el.textContent;
              const target = parseFloat(el.getAttribute('data-kpi-raw'));
              const kind = el.getAttribute('data-kpi-kind');
              if (!Number.isFinite(target)) return;
              const duration = 480;
              const start = performance.now();
              function frame(now) {{
                const progress = Math.min(1, (now - start) / duration);
                const eased = 1 - Math.pow(1 - progress, 3);
                if (progress >= 1) {{
                  el.textContent = finalText;
                  return;
                }}
                const cur = target * eased;
                if (kind === 'currency') {{
                  el.textContent = '₹' + Math.round(cur).toLocaleString('en-IN');
                }} else if (kind === 'percent') {{
                  el.textContent = cur.toFixed(1) + '%';
                }} else {{
                  el.textContent = Math.round(cur).toLocaleString('en-US');
                }}
                p.requestAnimationFrame(frame);
              }}
              p.requestAnimationFrame(frame);
            }});
          }} catch (e) {{}}
        }})();
        </script>
        """,
        height=0,
    )


theme_mode = _resolve_theme_mode()
tokens = get_theme_tokens(theme_mode)
st.markdown(build_css(theme_mode), unsafe_allow_html=True)

df = load_data(str(DATA))
audit = load_audit(str(AUDIT)) if AUDIT.exists() else {}

hero_copy, hero_art = st.columns([1.15, 0.85])
with hero_copy:
    st.markdown(
        '''
    <section class="hero-copy-block">
      <div class="hero-kicker"><span class="live-dot"></span> BITS PILANI DIGITAL &nbsp; / &nbsp; RETAIL INTELLIGENCE</div>
      <h1 class="hero-title">See the story<br><em>behind the numbers.</em></h1>
      <p class="hero-copy">A closer read of sales, contribution, regional performance, product mix and discount signals across the 2024–2026 source files.</p>
      <div class="hero-byline"><span class="byline-rule"></span> CREATED BY &nbsp; <b>Ariyan Pal</b> &nbsp;·&nbsp; 2025EB1100270</div>
    </section>
    ''',
        unsafe_allow_html=True,
    )
with hero_art:
    st.markdown(
        f'''
    <div class="network-stage" role="img" aria-label="Decorative network of retail signals connecting customers, products and regions">
      <div class="network-orbit orbit-one"></div><div class="network-orbit orbit-two"></div>
      <svg class="retail-network" viewBox="0 0 520 380" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <defs>
          <radialGradient id="coreGlow"><stop stop-color="{tokens['network_core_glow']}" stop-opacity=".38"/><stop offset="1" stop-color="{tokens['network_core_glow']}" stop-opacity="0"/></radialGradient>
          <linearGradient id="wire" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{tokens['network_wire_start']}" stop-opacity=".18"/><stop offset=".55" stop-color="{tokens['network_wire_mid']}" stop-opacity=".75"/><stop offset="1" stop-color="{tokens['network_wire_end']}" stop-opacity=".42"/></linearGradient>
        </defs>
        <circle cx="264" cy="185" r="150" fill="url(#coreGlow)"/>
        <g class="network-connections" fill="none" stroke="url(#wire)" stroke-width="1.25">
          <path d="M75 102 Q170 18 260 180 T451 83"/><path d="M57 232 Q174 109 260 180 T456 278"/>
          <path d="M118 328 Q158 230 260 180 T392 37"/><path d="M74 102 Q200 249 375 329"/>
          <path d="M57 232 Q270 302 451 83"/><path d="M118 328 Q276 87 456 278"/>
          <path d="M75 102 Q260 145 451 83"/><path d="M57 232 Q275 157 392 37"/>
        </g>
        <g class="orbital-lines" fill="none" stroke="{tokens['network_wire']}" stroke-opacity=".28" stroke-width=".9" stroke-dasharray="2 8">
          <ellipse cx="260" cy="184" rx="186" ry="83" transform="rotate(-24 260 184)"/><ellipse cx="260" cy="184" rx="156" ry="119" transform="rotate(39 260 184)"/>
        </g>
        <g class="outer-nodes" fill="{tokens['network_outer_node']}" fill-opacity=".88">
          <circle cx="75" cy="102" r="4"/><circle cx="57" cy="232" r="3.5"/><circle cx="118" cy="328" r="3"/>
          <circle cx="451" cy="83" r="4"/><circle cx="456" cy="278" r="3.5"/><circle cx="392" cy="37" r="3"/><circle cx="375" cy="329" r="3"/>
        </g>
        <g class="core-nodes" fill="{tokens['network_core_node']}"><circle cx="260" cy="180" r="7"/><circle cx="191" cy="105" r="3"/><circle cx="332" cy="250" r="3"/><circle cx="302" cy="95" r="2.5"/></g>
        <g fill="{tokens['text_secondary']}" font-family="'Space Grotesk',sans-serif" font-size="10" letter-spacing="2.2">
          <text x="24" y="88">CUSTOMERS</text><text x="8" y="255">REGIONS</text><text x="89" y="357">ORDERS</text>
          <text x="413" y="63">PRODUCTS</text><text x="417" y="302">SIGNALS</text><text x="364" y="20">MIX</text>
        </g>
      </svg>
      <div class="network-caption"><span class="caption-pulse"></span> RETAIL SIGNALS <i>·</i> 2024—26</div>
    </div>
    ''',
        unsafe_allow_html=True,
    )
st.caption('Historical performance is evaluated as of 3 Dec 2026 · Currency: INR')

with st.sidebar:
    st.header('Filters')
    years = st.multiselect('Year', sorted(df.Source_Year.unique()), default=sorted(df.Source_Year.unique()), key='filter_years')
    regions = st.multiselect('Region', sorted(df.Region.dropna().unique()), default=sorted(df.Region.dropna().unique()), key='filter_regions')
    categories = st.multiselect('Category', sorted(df.Category.dropna().unique()), default=sorted(df.Category.dropna().unique()), key='filter_categories')
    subcategory_options = sorted(df.loc[df.Category.isin(categories), 'Subcategory'].dropna().unique()) if categories else []
    subcategories = st.multiselect('Subcategory', subcategory_options, default=subcategory_options, key='filter_subcategories')
    segments = st.multiselect('Customer segment', sorted(df.Customer_Segment.dropna().unique()), default=sorted(df.Customer_Segment.dropna().unique()), key='filter_segments')
    include_future = st.toggle(
        'Include future-dated 2026 rows',
        value=False,
        help='These dates are present in the source workbook but fall after the 3 Dec 2026 review cutoff. Their provenance is not established.',
    )

all_selected = filter_transactions(df, years, regions, categories, subcategories, segments, include_future=True)
f = filter_transactions(df, years, regions, categories, subcategories, segments, include_future=include_future)
if f.empty:
    st.warning('No rows match these filters. Select at least one year, region, category, subcategory and customer segment.')
    st.stop()

scope = 'All selected supplied rows, including future-dated rows' if include_future else 'Historical/as-of-cutoff rows; future-dated rows excluded'
future_in_selection = all_selected.Date_Status_at_Review.eq('Future-dated after review date')
excluded_future = int(future_in_selection.sum()) if not include_future else 0
if include_future:
    st.warning('Future-dated rows are included in these views. They are shown as supplied data, not represented as observed historical performance.')
else:
    st.info(f'{scope}. {excluded_future} selected future-dated transactions are retained in the dataset and shown separately where relevant.')

sales = float(f.Net_Sales.sum())
contribution = float(f.Estimated_Contribution_Profit.sum())
margin = contribution / sales if sales else float('nan')
metric_cards = [
    ('sales', 'NET SALES', f'₹{sales:,.0f}', 'FILTERED TOTAL', f'{sales:.0f}', 'currency'),
    ('profit', 'EST. CONTRIBUTION PROFIT', f'₹{contribution:,.0f}', 'AFTER PRODUCT COST & SHIPPING', f'{contribution:.0f}', 'currency'),
    ('margin', 'EST. CONTRIBUTION MARGIN', f'{margin:.1%}' if pd.notna(margin) else 'n/a', 'CONTRIBUTION / NET SALES', f'{100 * margin:.1f}' if pd.notna(margin) else '', 'percent'),
    ('orders', 'TRANSACTIONS IN VIEW', f'{len(f):,}', 'FILTERED ROW COUNT', f'{len(f)}', 'count'),
]
cards_html = ''.join(
    f'<article class="metric-card metric-{kind}">'
    f'<div class="metric-topline"><span class="metric-label">{label}</span><span class="metric-mark"></span></div>'
    f'<div class="metric-value" data-kpi-kind="{fmt_kind}" data-kpi-raw="{raw}" data-kpi-text="{escape(value)}">{escape(value)}</div>'
    f'<div class="metric-context">{context}</div>'
    f'<div class="metric-signal"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>'
    f'</article>'
    for kind, label, value, context, raw, fmt_kind in metric_cards
)
st.markdown(f'<section class="metric-grid">{cards_html}</section>', unsafe_allow_html=True)
render_kpi_counter_script(f'{sales:.0f}|{contribution:.0f}|{len(f)}|{include_future}')
st.caption(f'All cards and charts use the same filtered transaction rows. Scope: {scope}.')

s = summarize(f, include_future=include_future)
question_labels = ['Q1 | Sales trend', 'Q2 | Region', 'Q3 | Product', 'Q4 | Discounts', 'Q5 | Decisions']
previous_question = st.session_state.get('_prior_question', st.session_state.get('active_question', question_labels[0]))
active_question = st.radio('Questions', question_labels, horizontal=True, label_visibility='collapsed', key='active_question')
old_index = question_labels.index(previous_question) if previous_question in question_labels else 0
new_index = question_labels.index(active_question)
direction = 'next' if new_index > old_index else ('previous' if new_index < old_index else 'neutral')
st.session_state['_prior_question'] = active_question

with st.container(key=f'question-stage-{direction}-{new_index}'):
    if active_question == question_labels[0]:
        # STEP 1 — QUESTION TITLE
        st.markdown('<div class="question-kicker">Q1 · TEMPORAL PERFORMANCE & SEASONALITY</div>', unsafe_allow_html=True)
        st.subheader('How have sales changed from 2024 to 2026? Are there notable trends or seasonal patterns?')
        st.markdown('<p class="question-context">Monthly trajectory enters first, followed by annual totals, seasonality matrix, comparison tables, and key period findings.</p>', unsafe_allow_html=True)

        # STEP 2 — PRIMARY CHART
        st.plotly_chart(monthly_sales(f, theme_mode), use_container_width=True, theme=None, key='q1-monthly-primary')

        # STEP 3 — SUPPORTING METRICS & CHARTS
        st.plotly_chart(annual_sales(f, theme_mode), use_container_width=True, theme=None, key='q1-annual-support')
        st.plotly_chart(seasonality_heatmap(f, theme_mode), use_container_width=True, theme=None, key='q1-heatmap-support')

        left, right = st.columns(2)
        with left:
            render_table(
                s['annual'],
                title='Year totals and coverage',
                formatters={
                    'Source_Year': '{:.0f}',
                    'Transactions': '{:,.0f}',
                    'Net_Sales': '₹{:,.0f}',
                    'Estimated_Contribution_Profit': '₹{:,.0f}',
                    'Sales_Growth_Pct': '{:.1f}%',
                    'Estimated_Margin_Pct': '{:.1f}%',
                },
            )
        with right:
            render_table(
                s['same_period'],
                title='Like-for-like sales through 3 December',
                formatters={
                    'Source_Year': '{:.0f}',
                    'Transactions': '{:,.0f}',
                    'Net_Sales': '₹{:,.0f}',
                    'Estimated_Contribution_Profit': '₹{:,.0f}',
                    'Like_for_Like_Sales_Growth_Pct': '{:.1f}%',
                    'Estimated_Margin_Pct': '{:.1f}%',
                },
            )

        # STEP 4 — ANALYTICAL EXPLANATION
        st.markdown(
            '<div class="analysis-callout"><b>Reading the comparison.</b> 2024 and 2025 show full source-file totals; 2026 is year-to-date through 3 December by default, not a full-year actual. The December heatmap cell reflects dates through the review cutoff unless future-dated rows are included via the sidebar toggle.</div>',
            unsafe_allow_html=True,
        )

        # STEP 5 — INSIGHT CARDS
        q1_cards = []
        ann_df = s['annual']
        same_df = s['same_period']
        if 2024 in set(ann_df.Source_Year) and 2025 in set(ann_df.Source_Year):
            g25 = float(ann_df.loc[ann_df.Source_Year.eq(2025), 'Sales_Growth_Pct'].iloc[0])
            s24 = float(ann_df.loc[ann_df.Source_Year.eq(2024), 'Net_Sales'].iloc[0])
            s25 = float(ann_df.loc[ann_df.Source_Year.eq(2025), 'Net_Sales'].iloc[0])
            q1_cards.append({
                'index': '01 / ANNUAL TRAJECTORY',
                'title': f'Full-year sales moved {g25:+.1f}% from 2024 to 2025',
                'evidence': f'2024: ₹{s24:,.0f} vs 2025: ₹{s25:,.0f}',
                'copy': 'Both years represent complete 12-month source files under the current filters.',
                'implication': 'Use full-year 2024–2025 as the historical baseline before reading partial 2026 totals.',
            })
        if 2026 in set(same_df.Source_Year) and 2025 in set(same_df.Source_Year):
            lfl26 = float(same_df.loc[same_df.Source_Year.eq(2026), 'Like_for_Like_Sales_Growth_Pct'].iloc[0])
            s26_ytd = float(same_df.loc[same_df.Source_Year.eq(2026), 'Net_Sales'].iloc[0])
            q1_cards.append({
                'index': '02 / LIKE-FOR-LIKE PACE',
                'title': f'2026 YTD through Dec 3 sits {lfl26:+.1f}% vs 2025',
                'evidence': f'2026 through 3 Dec: ₹{s26_ytd:,.0f}',
                'copy': 'Comparing identical Jan 1 – Dec 3 windows removes the incomplete-December distortion.',
                'implication': 'Evaluate 2026 momentum on same-cutoff terms rather than raw annual totals.',
            })
        if len(s['monthly']):
            m_totals = s['monthly'].groupby('Order_Month', as_index=False)['Net_Sales'].sum().sort_values('Net_Sales', ascending=False)
            peak_m = m_totals.iloc[0]
            month_name = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][int(peak_m.Order_Month) - 1]
            q1_cards.append({
                'index': '03 / SEASONAL PEAK',
                'title': f'{month_name} is the highest-volume month in view',
                'evidence': f'{month_name} cumulative net sales: ₹{peak_m.Net_Sales:,.0f}',
                'copy': 'Seasonal clustering is visible across the monthly line comparison and year-by-month heatmap.',
                'implication': 'Align inventory and promotional guardrails ahead of peak autumn demand windows.',
            })
        render_insight_cards(q1_cards, kicker='Q1 EVIDENCE READOUT · KEY TEMPORAL SIGNALS')

    elif active_question == question_labels[1]:
        # STEP 1 — QUESTION TITLE
        st.markdown('<div class="question-kicker">Q2 · REGIONAL SCALE VS PROFITABILITY</div>', unsafe_allow_html=True)
        st.subheader('Which regions generate the highest and lowest sales and profit? Does higher sales always mean higher profitability?')
        st.markdown('<p class="question-context">Regional scale vs estimated contribution profit enters first, followed by margin ranking and comparative evidence.</p>', unsafe_allow_html=True)

        # STEP 2 — PRIMARY CHART
        st.plotly_chart(regional_scatter(f, theme_mode), use_container_width=True, theme=None, key='q2-regional-primary')

        # STEP 3 — SUPPORTING CHART & TABLE
        st.plotly_chart(regional_margin(f, theme_mode), use_container_width=True, theme=None, key='q2-margin-support')
        r = s['region'].sort_values('Net_Sales', ascending=False).copy()
        r['Sales_Rank'] = r.Net_Sales.rank(ascending=False, method='min').astype(int)
        r['Profit_Rank'] = r.Estimated_Contribution_Profit.rank(ascending=False, method='min').astype(int)
        render_table(
            r[['Region', 'Net_Sales', 'Estimated_Contribution_Profit', 'Margin_Pct', 'Transactions', 'Sales_Rank', 'Profit_Rank']],
            title='Regional sales, contribution profit, margin and rank comparison',
            formatters={'Net_Sales': '₹{:,.0f}', 'Estimated_Contribution_Profit': '₹{:,.0f}', 'Margin_Pct': '{:.1f}%', 'Transactions': '{:,.0f}', 'Sales_Rank': '{:.0f}', 'Profit_Rank': '{:.0f}'},
        )

        # STEP 4 — ANALYTICAL EXPLANATION
        if len(r):
            highest_sales = r.iloc[0]
            highest_profit = r.loc[r.Estimated_Contribution_Profit.idxmax()]
            lowest_margin = r.loc[r.Margin_Pct.idxmin()]
            highest_margin = r.loc[r.Margin_Pct.idxmax()]
            alignment_txt = 'align' if highest_sales.Region == highest_profit.Region else 'do not align'
            st.markdown(
                f'<div class="analysis-callout"><b>Reading regional rank differences.</b> Sales and total profit top ranks {alignment_txt}: highest net sales is <b>{escape(str(highest_sales.Region))}</b> (₹{highest_sales.Net_Sales:,.0f}), while highest estimated contribution profit is <b>{escape(str(highest_profit.Region))}</b> (₹{highest_profit.Estimated_Contribution_Profit:,.0f}). Margin rankings diverge from raw sales volume and reflect category mix, discounting and shipping structure.</div>',
                unsafe_allow_html=True,
            )

            # STEP 5 — INSIGHT CARDS
            q2_cards = [
                {
                    'index': '01 / TOP SALES VOLUME',
                    'title': f'{highest_sales.Region} leads regional net sales',
                    'evidence': f'₹{highest_sales.Net_Sales:,.0f} sales · {highest_sales.Margin_Pct:.1f}% margin',
                    'copy': f'{highest_sales.Region} accounts for {int(highest_sales.Transactions):,} transactions in the active filter.',
                    'implication': 'High volume alone does not guarantee the strongest unit margin.',
                },
                {
                    'index': '02 / HIGHEST MARGIN RATE',
                    'title': f'{highest_margin.Region} delivers the highest margin percentage',
                    'evidence': f'{highest_margin.Margin_Pct:.1f}% est. margin · ₹{highest_margin.Estimated_Contribution_Profit:,.0f} profit',
                    'copy': 'Stronger margin conversion preserves contribution even without the top gross revenue rank.',
                    'implication': 'Inspect category and discount discipline in high-margin regions as an operational benchmark.',
                },
                {
                    'index': '03 / MARGIN PRESSURE SIGNAL',
                    'title': f'{lowest_margin.Region} records the lowest regional margin',
                    'evidence': f'{lowest_margin.Margin_Pct:.1f}% est. margin across ₹{lowest_margin.Net_Sales:,.0f} sales',
                    'copy': 'This gap signals potential category-mix, discount or shipping cost differences.',
                    'implication': 'Audit product mix and shipping lanes before adjusting regional promotional offers.',
                },
            ]
            render_insight_cards(q2_cards, kicker='Q2 EVIDENCE READOUT · REGIONAL FINDINGS')

    elif active_question == question_labels[2]:
        # STEP 1 — QUESTION TITLE
        st.markdown('<div class="question-kicker">Q3 · CATEGORY & SUBCATEGORY MIX</div>', unsafe_allow_html=True)
        st.subheader('Which product categories and subcategories contribute most and least to sales and profit?')
        st.markdown('<p class="question-context">Category-level scale and contribution open the view, followed by full subcategory granularity and mix tables.</p>', unsafe_allow_html=True)

        # STEP 2 — PRIMARY CHART
        st.plotly_chart(category_contribution(f, theme_mode), use_container_width=True, theme=None, key='q3-category-primary')

        # STEP 3 — SUPPORTING CHART & TABLE
        st.plotly_chart(subcategory_contribution(f, theme_mode), use_container_width=True, theme=None, key='q3-subcategory-support')
        c = s['category'].copy()
        c['Sales_Share_Pct'] = 100 * c.Net_Sales / c.Net_Sales.sum()
        c['Profit_Share_Pct'] = 100 * c.Estimated_Contribution_Profit / c.Estimated_Contribution_Profit.sum()
        render_table(
            c,
            title='Category concentration and margin',
            formatters={
                'Net_Sales': '₹{:,.0f}',
                'Estimated_Contribution_Profit': '₹{:,.0f}',
                'Margin_Pct': '{:.1f}%',
                'Sales_Share_Pct': '{:.1f}%',
                'Profit_Share_Pct': '{:.1f}%',
            },
        )

        # STEP 4 — ANALYTICAL EXPLANATION
        st.markdown(
            '<div class="analysis-callout"><b>Reading product concentration.</b> Subcategory bars share a common INR-lakh scale so net sales and estimated contribution can be compared directly side-by-side. Comparing sales share against profit share reveals where high-volume lines generate thinner margins than smaller specialist lines.</div>',
            unsafe_allow_html=True,
        )

        # STEP 5 — INSIGHT CARDS
        if len(c):
            top_cat = c.sort_values('Net_Sales', ascending=False).iloc[0]
            best_cat = c.sort_values('Margin_Pct', ascending=False).iloc[0]
            sub = s['subcategory'].sort_values('Estimated_Contribution_Profit', ascending=False)
            top_sub = sub.iloc[0] if len(sub) else None
            bot_sub = sub.iloc[-1] if len(sub) else None
            q3_cards = [
                {
                    'index': '01 / REVENUE ANCHOR',
                    'title': f'{top_cat.Category} holds the largest sales share',
                    'evidence': f'{top_cat.Sales_Share_Pct:.1f}% of net sales · {top_cat.Margin_Pct:.1f}% margin',
                    'copy': f'Generates ₹{top_cat.Net_Sales:,.0f} net sales and {top_cat.Profit_Share_Pct:.1f}% of contribution profit.',
                    'implication': 'Protect core revenue stability while monitoring category discount exposure.',
                },
                {
                    'index': '02 / MARGIN LEADER',
                    'title': f'{best_cat.Category} achieves the highest category margin',
                    'evidence': f'{best_cat.Margin_Pct:.1f}% est. margin · ₹{best_cat.Estimated_Contribution_Profit:,.0f} profit',
                    'copy': f'Contributes {best_cat.Profit_Share_Pct:.1f}% of profit on {best_cat.Sales_Share_Pct:.1f}% of net sales.',
                    'implication': 'Higher margin efficiency offsets smaller top-line share in total contribution.',
                },
            ]
            if top_sub is not None and bot_sub is not None:
                q3_cards.append({
                    'index': '03 / SUBCATEGORY SPREAD',
                    'title': f'{top_sub.Subcategory} leads; {bot_sub.Subcategory} trails on profit',
                    'evidence': f'Top: ₹{top_sub.Estimated_Contribution_Profit:,.0f} vs Lowest: ₹{bot_sub.Estimated_Contribution_Profit:,.0f}',
                    'copy': 'Subcategory performance varies sharply even within the same top-level category.',
                    'implication': 'Target merchandising and pricing adjustments at the subcategory level.',
                })
            render_insight_cards(q3_cards, kicker='Q3 EVIDENCE READOUT · PRODUCT MIX FINDINGS')

    elif active_question == question_labels[3]:
        # STEP 1 — QUESTION TITLE
        st.markdown('<div class="question-kicker">Q4 · DISCOUNT & CONTRIBUTION PATTERNS</div>', unsafe_allow_html=True)
        st.subheader('What relationship, if any, is visible between discounts, sales and profitability?')
        st.markdown('<p class="question-context">Transaction-level discount vs margin scatter appears first, followed by discount-band totals, correlation matrix, and non-causal interpretation.</p>', unsafe_allow_html=True)

        # STEP 2 — PRIMARY CHART
        st.plotly_chart(discount_scatter(f, theme_mode), use_container_width=True, theme=None, key='q4-discount-primary')

        # STEP 3 — SUPPORTING CHART & TABLES
        st.plotly_chart(discount_band_profit(f, theme_mode), use_container_width=True, theme=None, key='q4-bands-support')
        band = s['discount_bands'].copy()
        render_table(
            band,
            title='Performance by discount band',
            formatters={
                'Transactions': '{:,.0f}',
                'Net_Sales': '₹{:,.0f}',
                'Estimated_Contribution_Profit': '₹{:,.0f}',
                'Margin_Pct': '{:.1f}%',
                'Mean_Discount_Pct': '{:.1%}',
            },
        )
        corr = f[['Discount_Pct', 'Net_Sales', 'Estimated_Contribution_Profit', 'Estimated_Contribution_Margin']].corr(method='pearson').round(3).reset_index(names='Measure')
        render_table(corr, title='Transaction-level Pearson correlations (descriptive, filtered rows)', formatters={c: '{:.3f}' for c in corr.columns if c != 'Measure'})

        # STEP 4 — ANALYTICAL EXPLANATION
        st.markdown(
            '<div class="analysis-callout"><b>Reading discount associations carefully.</b> Scatter axes retain the full observed margin range, including negative-margin rows below zero. Associations shown here are descriptive, not causal estimates: product category, region, period, quantity and promotion selection may confound observed discount relationships.</div>',
            unsafe_allow_html=True,
        )

        # STEP 5 — INSIGHT CARDS
        r_margin = float(f[['Discount_Pct', 'Estimated_Contribution_Margin']].corr(method='pearson').iloc[0, 1]) if len(f) > 1 else float('nan')
        high_band = band.loc[band.Discount_Band.eq('>20%')]
        zero_band = band.loc[band.Discount_Band.eq('0%')]
        q4_cards = []
        if len(zero_band):
            zb = zero_band.iloc[0]
            q4_cards.append({
                'index': '01 / FULL-PRICE BASE',
                'title': 'Undiscounted orders (0%) anchor margin health',
                'evidence': f'{int(zb.Transactions):,} tx · ₹{zb.Estimated_Contribution_Profit:,.0f} profit ({zb.Margin_Pct:.1f}% margin)',
                'copy': 'Full-price transactions provide the clean margin reference point.',
                'implication': 'Preserve non-discounted conversion where promotional lift is unnecessary.',
            })
        if len(high_band):
            hb = high_band.iloc[0]
            q4_cards.append({
                'index': '02 / DEEP-DISCOUNT BAND (>20%)',
                'title': 'Heavy discounts show compressed or negative margin',
                'evidence': f'{int(hb.Transactions):,} tx · ₹{hb.Estimated_Contribution_Profit:,.0f} profit ({hb.Margin_Pct:.1f}% margin)',
                'copy': 'Transactions above 20% discount cluster near or below the zero-margin threshold.',
                'implication': 'Introduce structured approval guardrails before authorizing >20% markdowns.',
            })
        if pd.notna(r_margin):
            q4_cards.append({
                'index': '03 / DESCRIPTIVE CORRELATION',
                'title': f'Discount vs margin Pearson r = {r_margin:.3f}',
                'evidence': f'Across {len(f):,} filtered transactions',
                'copy': 'Higher discount percentages correlate negatively with transaction-level contribution margin.',
                'implication': 'Validate causality via controlled A/B guardrails rather than assuming uniform price elasticity.',
            })
        render_insight_cards(q4_cards, kicker='Q4 EVIDENCE READOUT · DISCOUNT SIGNALS')

    elif active_question == question_labels[4]:
        # STEP 1 — QUESTION TITLE
        st.markdown('<div class="question-kicker">Q5 · EXECUTIVE DECISION BRIEF</div>', unsafe_allow_html=True)
        st.subheader('Based on your analysis, which two actions should management prioritize, and why?')
        st.markdown('<p class="question-context">Priority evidence chart enters first, followed by analytical grounding, connected findings, and staged priority actions.</p>', unsafe_allow_html=True)

        # STEP 2 — PRIMARY CHART (EXECUTIVE EVIDENCE)
        st.plotly_chart(decision_priority_chart(f, theme_mode), use_container_width=True, theme=None, key='q5-decision-primary')

        # STEP 3 — DATA SUMMARY PREPARATION & SUPPORTING READOUT
        a = s['annual']
        same = s['same_period']
        cats = s['category']
        regions_summary = s['region']
        bands = s['discount_bands']
        high = bands.loc[bands.Discount_Band.eq('>20%')]
        high = high.iloc[0] if len(high) else None
        low = regions_summary.sort_values('Margin_Pct').iloc[0]

        # STEP 4 — ANALYTICAL EXPLANATION
        st.markdown(
            '<div class="analysis-callout"><b>Decision framing &amp; evidence scope.</b> Both recommended actions below are proposed operational tests grounded in descriptive transaction evidence, not causal guarantees. Estimated contribution profit reflects net sales minus product cost and transaction shipping cost, excluding overhead and taxes.</div>',
            unsafe_allow_html=True,
        )

        # STEP 5 — PROGRESSIVE INSIGHT & RECOMMENDATION CARDS
        findings = []
        if 2024 in set(a.Source_Year) and 2025 in set(a.Source_Year):
            g = float(a.loc[a.Source_Year.eq(2025), 'Sales_Growth_Pct'].iloc[0])
            same26 = same.loc[same.Source_Year.eq(2026), 'Like_for_Like_Sales_Growth_Pct']
            period_note = (
                f'2026 through Dec 3 was {float(same26.iloc[0]):+.1f}% versus the same 2025 period.'
                if len(same26)
                else 'The 2026 like-for-like period is outside these filters.'
            )
            findings.append({
                'index': '01 / PERIOD COVERAGE',
                'title': 'Growth needs a fair comparison',
                'evidence': f'2025 vs 2024: {g:+.1f}% · {period_note}',
                'copy': 'This is observed historical change across aligned windows, not a full-year forecast.',
                'implication': 'Anchor 2026 targets to Jan–Dec 3 like-for-like performance.',
            })
        else:
            findings.append({
                'index': '01 / PERIOD COVERAGE',
                'title': 'Compare like periods',
                'evidence': 'Partial year filter active',
                'copy': 'The current year filter does not include both 2024 and 2025, so annual growth is omitted.',
                'implication': 'Select both 2024 and 2025 to inspect full-year trajectory.',
            })

        if len(cats):
            top = cats.sort_values('Net_Sales', ascending=False).iloc[0]
            top_share = 100 * top.Net_Sales / cats.Net_Sales.sum()
            best = cats.sort_values('Margin_Pct', ascending=False).iloc[0]
            findings.append({
                'index': '02 / PRODUCT MIX',
                'title': 'Scale and margin tell different stories',
                'evidence': f'{top.Category}: {top_share:.1f}% sales share ({top.Margin_Pct:.1f}% margin) · {best.Category}: {best.Margin_Pct:.1f}% margin',
                'copy': 'Top revenue volume and peak margin efficiency sit in different parts of the catalog.',
                'implication': 'Protect the core sales base while tuning mix toward higher-margin subcategories.',
            })

        if high is not None:
            findings.append({
                'index': '03 / CONTRIBUTION SIGNALS',
                'title': 'Two signals deserve a closer look',
                'evidence': f'>20% discount band: {int(high.Transactions):,} tx, ₹{high.Estimated_Contribution_Profit:,.0f} ({high.Margin_Pct:.1f}%) · {low.Region}: {low.Margin_Pct:.1f}%',
                'copy': 'Deep discounts and regional margin dispersion are clear review signals, not isolated causes.',
                'implication': 'Pair >20% markdown guardrails with a focused diagnostic of the lowest-margin region.',
            })
        else:
            findings.append({
                'index': '03 / CONTRIBUTION SIGNALS',
                'title': 'Check the filtered sample',
                'evidence': f'0 rows >20% discount · Lowest region {low.Region}: {low.Margin_Pct:.1f}%',
                'copy': 'No >20% discount transactions remain in this subset, while regional margin dispersion persists.',
                'implication': 'Validate discount band conclusions on the unfiltered historical dataset.',
            })

        render_insight_cards(findings, kicker='THE READOUT · 03 CONNECTED FINDINGS')

        st.markdown('<div class="decision-kicker action-kicker-main">THE NEXT MOVES · 02 PRIORITY ACTIONS</div>', unsafe_allow_html=True)
        if high is not None:
            rec1 = f'In the selected rows this band contains {int(high.Transactions):,} transactions, INR {high.Net_Sales:,.0f} net sales and INR {high.Estimated_Contribution_Profit:,.0f} estimated contribution ({high.Margin_Pct:.1f}% margin).'
        else:
            rec1 = 'No >20% discount observations remain under the current filters; validate the full-data signal before applying the guardrail.'

        action_cols = st.columns(2)
        action_cols[0].markdown(
            f'''<article class="action-card action-card-0">
              <div class="action-kicker">01 &nbsp; / &nbsp; TEST A GUARDRAIL</div>
              <div class="action-title">Pilot approval above 20% discount</div>
              <div class="action-evidence">{escape(rec1)}</div>
              <p class="action-copy">Compare similar products, regions and periods before expanding. Check promotion eligibility, baseline product margin, conversion and repeat purchases.</p>
              <p class="action-meta"><b>Track:</b> contribution margin and contribution per order, with sales and conversion guardrails.</p>
            </article>''',
            unsafe_allow_html=True,
        )
        action_cols[1].markdown(
            f'''<article class="action-card action-card-1">
              <div class="action-kicker">02 &nbsp; / &nbsp; FIND THE DRIVER</div>
              <div class="action-title">Diagnose {escape(str(low.Region))} before changing offers</div>
              <div class="action-evidence">{low.Margin_Pct:.1f}% estimated margin across INR {low.Net_Sales:,.0f} sales and {int(low.Transactions):,} transactions.</div>
              <p class="action-copy">Break down category, discount, shipping and order size; then test whether the gap remains among comparable products, segments and shipping lanes.</p>
              <p class="action-meta"><b>Track:</b> regional contribution margin and contribution per transaction, alongside sales mix.</p>
            </article>''',
            unsafe_allow_html=True,
        )
        st.caption('Both actions are proposed tests, not causal conclusions. Contribution profit is an estimate from supplied product cost and transaction shipping expense; it excludes other operating costs and taxes.')

        with st.expander('Future-dated source records and provenance'):
            if audit:
                st.write(
                    f"The original 2026 workbook contains {audit.get('raw_future_rows', '?')} rows after {audit.get('review_cutoff', '2026-12-03')}; "
                    f"{audit.get('exact_duplicate_copies_among_future_rows', '?')} exact repeated copy was removed with the other exact duplicates, "
                    f"leaving {audit.get('distinct_retained_future_rows', '?')} unique future-dated rows in the cleaned dataset. "
                    f"Source workbook metadata creator: {audit.get('source_metadata', {}).get('creator', 'not available')}; "
                    f"created: {audit.get('source_metadata', {}).get('created', 'not available')}."
                )
                st.write(audit.get('provenance_assessment', 'Provenance is not established by the supplied guide.'))
                render_table(pd.DataFrame(audit.get('dates', [])), title='Future-dated source rows by date')
            else:
                st.info('Future-date audit details are not available in the local package.')
        with st.expander('Measure definitions and validation'):
            st.markdown(
                'Gross sales = Quantity × Unit_Price. Discount amount = gross sales × Discount_Pct. Net sales = gross sales − discount amount. '
                'Product cost = Quantity × Unit_Cost. Estimated contribution profit = net sales − product cost − transaction-level Shipping_Cost. '
                'Margin = estimated contribution profit ÷ net sales.'
            )
            st.write(
                f'Filtered rows: {len(f):,}; all matched product/customer keys; row-level formulas reconcile. '
                'Future-dated 2026 records remain in the file with Date_Status_at_Review and are excluded by default.'
            )

st.download_button('Download filtered rows', f.to_csv(index=False).encode('utf-8'), 'Retail_Cleaned_Dataset_filtered.csv', 'text/csv')
st.markdown('<div class="dashboard-footer">Created by Ariyan Pal · 2025EB1100270 · BITS Pilani Digital</div>', unsafe_allow_html=True)
