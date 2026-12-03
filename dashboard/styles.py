"""Theme-driven CSS generator for Midnight Ember (dark) and Spring Bloom (light)."""
from theme import get_theme_tokens


def build_css(mode: str | None = "dark") -> str:
    """Return the complete stylesheet bound to the active Midnight Ember or Spring Bloom tokens."""
    t = get_theme_tokens(mode)
    kpi = t["kpi"]
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;350;400;500;600&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {{
  color-scheme: {t['color_scheme']};
  --ri-bg: {t['bg_primary']};
  --ri-bg-soft: {t['bg_secondary']};
  --ri-surface: {t['surface_card']};
  --ri-elevated: {t['surface_elevated']};
  --ri-ink: {t['text_primary']};
  --ri-text: {t['text_secondary']};
  --ri-muted: {t['text_muted']};
  --ri-primary: {t['accent_primary']};
  --ri-secondary: {t['accent_secondary']};
  --ri-coral: {t['accent_coral']};
  --ri-red: {t['accent_red']};
  --ri-gold: {t['accent_gold']};
  --ri-primary-ink: {t['primary_ink']};
  --ri-secondary-ink: {t['secondary_ink']};
  --ri-border: {t['border_subtle']};
  --ri-border-strong: {t['border_strong']};
  --ri-grid: {t['chart_grid']};
  --ri-network: {t['network_wire']};
  --ri-node: {t['network_core_node']};
  --ri-glow-a: {t['glow_a']};
  --ri-glow-b: {t['glow_b']};
  --ri-glow-c: {t['glow_c']};
  --ri-shadow: {t['shadow']};
  --ri-chip-bg: {t['chip_bg']};
  --ri-chip-border: {t['chip_border']};
  --ri-chip-text: {t['chip_text']};
  --ri-info-bg: {t['info_bg']};
  --ri-info-border: {t['info_border']};
  --ri-warn-bg: {t['warn_bg']};
  --ri-warn-border: {t['warn_border']};
  --ri-table-head: {t['table_head_bg']};
  --ri-table-hover: {t['table_row_hover']};
  --ri-kpi-sales: {kpi['sales']};
  --ri-kpi-profit: {kpi['profit']};
  --ri-kpi-margin: {kpi['margin']};
  --ri-kpi-orders: {kpi['orders']};
}}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
  background-color: var(--ri-bg) !important;
  color: var(--ri-text) !important;
  font-family: 'Outfit', sans-serif;
  font-weight: 350;
}}

/* Apply typography cleanly without breaking Streamlit Material Symbols ligature icons */
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stCaptionContainer"],
[data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-baseweb="select"],
[data-baseweb="input"],
button[kind] {{
  font-family: 'Outfit', sans-serif;
}}

[data-testid="stIconMaterial"],
[class*="material-symbols"],
span[translate="no"] {{
  font-family: 'Material Symbols Rounded', 'Material Icons', sans-serif !important;
  font-weight: normal !important;
  font-style: normal !important;
  letter-spacing: normal !important;
}}

.block-container,
[data-testid="stMainBlockContainer"] {{
  max-width: 1480px;
  padding-top: 4.35rem !important;
  padding-bottom: 3.5rem !important;
}}

[data-testid="stAppViewContainer"] {{
  position: relative;
  background-color: var(--ri-bg) !important;
  background-image:
    radial-gradient(ellipse at 9% 6%, var(--ri-glow-a), transparent 32rem),
    radial-gradient(ellipse at 91% 8%, var(--ri-glow-b), transparent 29rem),
    radial-gradient(ellipse at 72% 60%, var(--ri-glow-c), transparent 36rem),
    radial-gradient(circle at 1px 1px, {t['grid_dot']} 1px, transparent 1.35px),
    linear-gradient({t['grid_line']} 1px, transparent 1px),
    linear-gradient(90deg, {t['grid_line']} 1px, transparent 1px) !important;
  background-size: auto, auto, auto, 26px 26px, 88px 88px, 88px 88px !important;
  background-attachment: fixed !important;
}}

[data-testid="stAppViewContainer"]::before {{
  content: "";
  position: fixed;
  z-index: 0;
  pointer-events: none;
  inset: 0;
  opacity: 0.22;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 520 360' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' stroke='%239b9188' stroke-opacity='.24' stroke-width='1'%3E%3Cpath d='M-30 96C75 8 131 174 245 96s168-112 310-12M-25 145C70 60 133 222 250 147S423 31 557 123M-36 201c104-85 167 76 286 1s172-116 312-26M-20 256c104-86 167 76 286 1s172-115 312-26'/%3E%3C/g%3E%3C/svg%3E");
  background-size: 620px 430px;
  background-position: 76% 8%;
  background-repeat: repeat;
  mask-image: linear-gradient(110deg, transparent 12%, black 48%, transparent 100%);
}}

/* Streamlit top header bar: translucent, legible controls, never clashing with scrolled titles */
[data-testid="stHeader"] {{
  background: color-mix(in srgb, var(--ri-bg) 84%, transparent) !important;
  backdrop-filter: blur(12px);
  border-bottom: 1px solid color-mix(in srgb, var(--ri-border) 55%, transparent);
}}
[data-testid="stHeader"] button,
[data-testid="stHeader"] a,
[data-testid="stHeader"] span,
[data-testid="stToolbar"] button {{
  color: var(--ri-ink) !important;
}}
[data-testid="stHeader"] svg {{
  fill: var(--ri-ink) !important;
  color: var(--ri-ink) !important;
}}

[data-testid="stMainBlockContainer"] {{
  position: relative;
  z-index: 1;
  color: var(--ri-ink) !important;
}}

section.main p,
section.main li,
section.main label,
section.main [data-testid="stMarkdownContainer"],
section.main [data-testid="stMarkdownContainer"] p,
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {{
  color: var(--ri-text) !important;
}}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {{
  color: var(--ri-muted) !important;
  font-size: 0.86rem;
}}

section.main h1, section.main h2, section.main h3, h1, h2, h3 {{
  color: var(--ri-ink) !important;
  font-family: 'Space Grotesk', sans-serif !important;
  letter-spacing: -0.025em;
  font-weight: 500 !important;
}}

/* Top utility / theme strip */
.ri-topbar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.45rem 0 0.75rem;
  border-bottom: 1px solid var(--ri-border);
  margin-bottom: 0.35rem;
}}
.ri-topbar-meta {{
  display: flex;
  align-items: center;
  gap: 0.65rem;
  font: 500 0.68rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--ri-muted);
}}
.ri-theme-pill {{
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.25rem 0.7rem;
  border-radius: 999px;
  border: 1px solid var(--ri-border);
  background: var(--ri-surface);
  color: var(--ri-primary-ink);
  font: 500 0.68rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}}

/* Segmented Theme Switcher inside app */
.st-key-theme_mode_toggle > label {{
  display: none;
}}
.st-key-theme_mode_toggle div[role="radiogroup"] {{
  display: inline-flex;
  flex-wrap: nowrap;
  gap: 0.2rem;
  padding: 0.24rem;
  border-radius: 999px;
  border: 1px solid var(--ri-border);
  background: color-mix(in srgb, var(--ri-surface) 92%, transparent);
  box-shadow: 0 8px 20px var(--ri-shadow);
  margin-left: auto;
  width: max-content;
}}
.st-key-theme_mode_toggle div[role="radiogroup"] label {{
  margin: 0 !important;
  padding: 0.3rem 0.68rem !important;
  border-radius: 999px !important;
  border: 1px solid transparent !important;
  white-space: nowrap !important;
  cursor: pointer;
  transition: background 0.2s ease, border-color 0.2s ease, transform 0.2s ease;
}}
.st-key-theme_mode_toggle div[role="radiogroup"] label > div:first-child {{
  display: none !important;
}}
.st-key-theme_mode_toggle div[role="radiogroup"] label p {{
  font: 500 0.75rem 'Space Grotesk', sans-serif !important;
  letter-spacing: 0.04em;
  color: var(--ri-text) !important;
  margin: 0 !important;
}}
.st-key-theme_mode_toggle div[role="radiogroup"] label:has(input:checked) {{
  background: color-mix(in srgb, var(--ri-primary) 22%, var(--ri-surface)) !important;
  border-color: var(--ri-border-strong) !important;
}}
.st-key-theme_mode_toggle div[role="radiogroup"] label:has(input:checked) p {{
  color: var(--ri-ink) !important;
  font-weight: 600 !important;
}}

/* Hero */
.hero-copy-block {{
  position: relative;
  padding: 2rem 0.2rem 1.7rem;
  min-height: 325px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}}
.hero-copy-block::before {{
  content: "";
  position: absolute;
  width: 220px;
  height: 220px;
  left: -85px;
  top: 22px;
  border: 1px solid color-mix(in srgb, var(--ri-network) 22%, transparent);
  border-radius: 50%;
  box-shadow:
    0 0 0 25px color-mix(in srgb, var(--ri-network) 4%, transparent),
    0 0 0 52px color-mix(in srgb, var(--ri-network) 3%, transparent);
  pointer-events: none;
}}
.hero-kicker {{
  position: relative;
  font: 500 0.72rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.19em;
  color: var(--ri-primary-ink);
  text-transform: uppercase;
  display: flex;
  align-items: center;
  gap: 0.6rem;
}}
.live-dot, .caption-pulse {{
  display: inline-block;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--ri-primary);
  box-shadow: 0 0 12px color-mix(in srgb, var(--ri-primary) 65%, transparent);
  animation: ambient-pulse 3.6s ease-in-out infinite;
}}
.hero-title {{
  position: relative;
  font-family: 'Outfit', sans-serif !important;
  font-size: clamp(2.65rem, 4.9vw, 5rem);
  line-height: 0.99;
  font-weight: 300 !important;
  letter-spacing: -0.055em !important;
  margin: 1rem 0 0.95rem;
  color: var(--ri-ink) !important;
}}
.hero-title em {{
  font-style: normal;
  color: var(--ri-secondary-ink);
  font-weight: 400;
}}
.hero-copy {{
  position: relative;
  max-width: 39rem;
  margin: 0;
  opacity: 1;
  font-size: 1.02rem;
  line-height: 1.65;
  font-weight: 350;
  color: var(--ri-text) !important;
}}
.hero-byline {{
  position: relative;
  display: flex;
  align-items: center;
  margin-top: 1.55rem;
  font: 400 0.74rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.075em;
  color: var(--ri-muted);
}}
.hero-byline b {{
  font-weight: 600;
  letter-spacing: 0.02em;
  color: var(--ri-ink);
}}
.byline-rule {{
  height: 1px;
  width: 26px;
  background: var(--ri-secondary);
  margin-right: 0.75rem;
}}

/* Spatial Network Graphic */
.network-stage {{
  position: relative;
  height: 335px;
  max-width: 560px;
  margin: 0 0 0.2rem auto;
  display: flex;
  align-items: center;
  justify-content: center;
  isolation: isolate;
}}
.network-stage::before {{
  content: "";
  position: absolute;
  width: 66%;
  height: 68%;
  border-radius: 50%;
  background: radial-gradient(ellipse, var(--ri-glow-a), var(--ri-glow-b) 52%, transparent 74%);
  filter: blur(14px);
  z-index: -1;
}}
.retail-network {{
  width: 100%;
  height: 100%;
  overflow: visible;
  filter: drop-shadow(0 6px 24px color-mix(in srgb, var(--ri-network) 22%, transparent));
}}
.retail-network text {{
  fill: var(--ri-text) !important;
}}
.network-orbit {{
  position: absolute;
  border: 1px solid color-mix(in srgb, var(--ri-network) 22%, transparent);
  border-radius: 50%;
  transform: rotate(-24deg);
  pointer-events: none;
}}
.orbit-one {{
  width: 78%;
  height: 45%;
  animation: orbit-breathe 9s ease-in-out infinite;
}}
.orbit-two {{
  width: 58%;
  height: 75%;
  transform: rotate(38deg);
  border-style: dashed;
  border-color: color-mix(in srgb, var(--ri-coral) 22%, transparent);
}}
.network-caption {{
  position: absolute;
  right: 7%;
  bottom: 4%;
  font: 500 0.64rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.19em;
  color: var(--ri-muted);
  display: flex;
  align-items: center;
  gap: 0.6rem;
}}
.network-caption i {{
  font-style: normal;
  color: var(--ri-secondary-ink);
}}

/* KPI Metric Cards */
.metric-grid {{
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1rem;
  margin: 0.3rem 0 1.15rem;
}}
.metric-card {{
  --metric-accent: var(--ri-primary);
  position: relative;
  overflow: hidden;
  min-height: 154px;
  padding: 1.2rem 1.25rem 1.05rem;
  border: 1px solid var(--ri-border);
  border-radius: 17px;
  background: color-mix(in srgb, var(--ri-surface) 92%, transparent);
  box-shadow: 0 14px 36px var(--ri-shadow);
  backdrop-filter: blur(16px);
  transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
  animation: panel-in 0.36s both;
}}
.metric-card:nth-child(2) {{ animation-delay: 0.06s; }}
.metric-card:nth-child(3) {{ animation-delay: 0.12s; }}
.metric-card:nth-child(4) {{ animation-delay: 0.18s; }}
.metric-card::before {{
  content: "";
  position: absolute;
  inset: -1px auto auto 0;
  width: 58%;
  height: 2.5px;
  background: linear-gradient(90deg, var(--metric-accent), transparent);
  opacity: 0.95;
}}
.metric-card::after {{
  content: "";
  position: absolute;
  width: 140px;
  height: 140px;
  border-radius: 50%;
  right: -72px;
  top: -78px;
  background: var(--metric-accent);
  opacity: 0.09;
  filter: blur(4px);
}}
.metric-card:hover {{
  transform: translateY(-4px);
  border-color: color-mix(in srgb, var(--metric-accent) 62%, transparent);
  box-shadow: 0 20px 44px var(--ri-shadow), 0 0 24px color-mix(in srgb, var(--metric-accent) 14%, transparent);
}}
.metric-sales {{ --metric-accent: var(--ri-kpi-sales); }}
.metric-profit {{ --metric-accent: var(--ri-kpi-profit); }}
.metric-margin {{ --metric-accent: var(--ri-kpi-margin); }}
.metric-orders {{ --metric-accent: var(--ri-kpi-orders); }}
.metric-topline {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.6rem;
  position: relative;
  z-index: 1;
}}
.metric-label {{
  font: 500 0.67rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.12em;
  line-height: 1.35;
  color: var(--ri-text);
}}
.metric-mark {{
  width: 9px;
  height: 9px;
  flex-shrink: 0;
  border: 1.5px solid var(--metric-accent);
  transform: rotate(45deg);
  box-shadow: 0 0 10px color-mix(in srgb, var(--metric-accent) 45%, transparent);
  opacity: 0.95;
}}
.metric-value {{
  position: relative;
  z-index: 1;
  margin: 0.78rem 0 0.34rem;
  font: 400 clamp(1.55rem, 2.3vw, 2.15rem) 'Outfit', sans-serif;
  letter-spacing: -0.04em;
  line-height: 1.1;
  color: var(--ri-ink);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}}
.metric-context {{
  position: relative;
  z-index: 1;
  font: 400 0.6rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.095em;
  color: var(--ri-muted);
}}
.metric-signal {{
  position: absolute;
  right: 1.2rem;
  bottom: 1rem;
  display: flex;
  align-items: flex-end;
  gap: 3px;
  height: 18px;
  opacity: 0.7;
}}
.metric-signal i {{
  display: block;
  width: 2.5px;
  background: var(--metric-accent);
  border-radius: 2px;
  height: var(--h, 35%);
}}
.metric-signal i:nth-child(2n) {{ --h: 72%; }}
.metric-signal i:nth-child(3n) {{ --h: 48%; }}
.metric-signal i:nth-child(4n) {{ --h: 92%; }}

/* Alerts (Scope / Future-date warnings) */
div[data-testid="stAlert"],
div[data-testid="stAlertContainer"] {{
  border-radius: 14px !important;
  background: var(--ri-info-bg) !important;
  background-color: var(--ri-info-bg) !important;
  color: var(--ri-ink) !important;
  border: 1px solid var(--ri-border) !important;
  border-left: 3px solid var(--ri-info-border) !important;
  box-shadow: 0 8px 24px var(--ri-shadow);
}}
div[data-testid="stAlert"] > div,
div[data-testid="stAlert"] [data-baseweb="notification"],
div[data-testid="stAlertContainer"] > div {{
  background: transparent !important;
  background-color: transparent !important;
  color: var(--ri-ink) !important;
}}
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] div,
div[data-testid="stAlert"] svg {{
  color: var(--ri-ink) !important;
  fill: var(--ri-ink) !important;
}}

/* Q1-Q5 Navigation Pill Bar */
.st-key-active_question > label {{
  display: none;
}}
.st-key-active_question div[role="radiogroup"] {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.26rem;
  padding: 0.34rem;
  border: 1px solid var(--ri-border);
  border-radius: 999px;
  background: color-mix(in srgb, var(--ri-surface) 92%, transparent);
  box-shadow: 0 12px 30px var(--ri-shadow);
  width: max-content;
  max-width: 100%;
  margin: 0.45rem 0 1.25rem;
}}
.st-key-active_question div[role="radiogroup"] label {{
  margin: 0 !important;
  padding: 0.48rem 0.86rem !important;
  border: 1px solid transparent !important;
  border-radius: 999px !important;
  background: transparent !important;
  white-space: nowrap !important;
  cursor: pointer;
  transition: background 0.2s ease, border-color 0.2s ease, transform 0.2s ease;
}}
.st-key-active_question div[role="radiogroup"] label > div:first-child {{
  display: none !important;
}}
.st-key-active_question div[role="radiogroup"] label p {{
  font: 500 0.82rem 'Space Grotesk', sans-serif !important;
  color: var(--ri-text) !important;
  margin: 0 !important;
  letter-spacing: -0.01em;
}}
.st-key-active_question div[role="radiogroup"] label:hover {{
  transform: translateY(-1px);
  background: color-mix(in srgb, var(--ri-primary) 10%, var(--ri-surface)) !important;
}}
.st-key-active_question div[role="radiogroup"] label:hover p {{
  color: var(--ri-ink) !important;
}}
.st-key-active_question div[role="radiogroup"] label:has(input:checked) {{
  background: color-mix(in srgb, var(--ri-primary) 22%, var(--ri-surface)) !important;
  border-color: var(--ri-border-strong) !important;
  box-shadow: 0 4px 14px color-mix(in srgb, var(--ri-primary) 16%, transparent);
}}
.st-key-active_question div[role="radiogroup"] label:has(input:checked) p {{
  color: var(--ri-ink) !important;
  font-weight: 600 !important;
}}
.st-key-active_question div[role="radiogroup"] label:has(input:focus-visible),
button:focus-visible,
[role="combobox"]:focus-visible {{
  outline: 2px solid var(--ri-primary) !important;
  outline-offset: 2px !important;
}}

/* Sidebar & Form Controls */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {{
  background: var(--ri-bg-soft) !important;
  border-right: 1px solid var(--ri-border) !important;
  color: var(--ri-text) !important;
}}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {{
  color: var(--ri-ink) !important;
}}
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="input"] > div {{
  background: var(--ri-surface) !important;
  border: 1px solid var(--ri-border) !important;
  border-radius: 12px !important;
  color: var(--ri-ink) !important;
}}
[data-testid="stSidebar"] [data-baseweb="tag"] {{
  background: var(--ri-chip-bg) !important;
  border: 1px solid var(--ri-chip-border) !important;
  color: var(--ri-chip-text) !important;
  border-radius: 8px !important;
}}
[data-testid="stSidebar"] [data-baseweb="tag"] span {{
  color: var(--ri-chip-text) !important;
  font-weight: 500;
}}
[data-testid="stSidebar"] [data-baseweb="tag"] svg {{
  fill: var(--ri-chip-text) !important;
  color: var(--ri-chip-text) !important;
}}
[data-testid="stSidebar"] svg {{
  color: var(--ri-text) !important;
}}

/* Portal Dropdown Menus */
div[data-baseweb="popover"],
div[data-baseweb="menu"],
div[data-baseweb="popover"] ul,
ul[role="listbox"] {{
  background: var(--ri-surface) !important;
  color: var(--ri-ink) !important;
  border: 1px solid var(--ri-border) !important;
  box-shadow: 0 14px 36px var(--ri-shadow) !important;
}}
div[data-baseweb="popover"] li,
ul[role="listbox"] li,
[role="option"] {{
  background: transparent !important;
  color: var(--ri-text) !important;
}}
div[data-baseweb="popover"] li:hover,
[role="option"]:hover,
[role="option"][aria-selected="true"] {{
  background: var(--ri-elevated) !important;
  color: var(--ri-ink) !important;
}}

/* Expanders & Download Button */
[data-testid="stExpander"] {{
  border: 1px solid var(--ri-border) !important;
  border-radius: 14px !important;
  background: color-mix(in srgb, var(--ri-surface) 92%, transparent) !important;
  overflow: hidden;
  margin-top: 0.75rem;
}}
[data-testid="stExpander"] details summary {{
  background: transparent !important;
  color: var(--ri-ink) !important;
  padding: 0.75rem 1rem !important;
}}
[data-testid="stExpander"] details summary p {{
  color: var(--ri-ink) !important;
  font-weight: 500 !important;
}}
[data-testid="stExpander"] details summary svg,
[data-testid="stExpander"] [data-testid="stIconMaterial"] {{
  color: var(--ri-primary-ink) !important;
  fill: var(--ri-primary-ink) !important;
}}

[data-testid="stDownloadButton"] button {{
  background: var(--ri-surface) !important;
  color: var(--ri-ink) !important;
  border: 1px solid var(--ri-border-strong) !important;
  border-radius: 12px !important;
  padding: 0.52rem 1.05rem !important;
  font: 500 0.85rem 'Space Grotesk', sans-serif !important;
  transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}}
[data-testid="stDownloadButton"] button:hover {{
  transform: translateY(-2px);
  border-color: var(--ri-primary) !important;
  box-shadow: 0 10px 26px var(--ri-shadow);
}}

/* Question Stage Header & Explanation Card */
.question-kicker {{
  font: 500 0.68rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--ri-primary-ink);
  margin: 0.15rem 0 0.35rem;
}}
.question-context {{
  font-size: 0.94rem;
  color: var(--ri-muted);
  margin: 0 0 1rem;
  line-height: 1.55;
}}
.analysis-callout {{
  margin: 1rem 0 1.15rem;
  padding: 1rem 1.15rem;
  border-radius: 14px;
  border: 1px solid var(--ri-border);
  border-left: 3px solid var(--ri-primary);
  background: color-mix(in srgb, var(--ri-surface) 92%, transparent);
  color: var(--ri-text);
  font-size: 0.93rem;
  line-height: 1.6;
  box-shadow: 0 10px 26px var(--ri-shadow);
  animation: panel-in 0.36s 0.22s both;
}}
.analysis-callout b {{
  color: var(--ri-ink);
  font-weight: 600;
}}

/* Chart Container Surface */
div[data-testid="stPlotlyChart"] {{
  border: 1px solid var(--ri-border);
  border-radius: 17px;
  background: color-mix(in srgb, var(--ri-surface) 86%, transparent);
  box-shadow: 0 14px 36px var(--ri-shadow);
  padding: 0.65rem 0.75rem 0.35rem;
  margin-bottom: 1rem;
  backdrop-filter: blur(12px);
}}

/* Editorial Theme-Aware Data Tables */
.ri-table-title {{
  font: 500 0.74rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--ri-primary-ink);
  margin: 0.9rem 0 0.45rem;
}}
.ri-table-wrap {{
  width: 100%;
  overflow-x: auto;
  border: 1px solid var(--ri-border);
  border-radius: 15px;
  background: color-mix(in srgb, var(--ri-surface) 94%, transparent);
  box-shadow: 0 12px 30px var(--ri-shadow);
  margin-bottom: 1rem;
  animation: panel-in 0.36s 0.18s both;
}}
.ri-table {{
  width: 100%;
  border-collapse: collapse;
  font-family: 'Outfit', sans-serif;
  font-size: 0.89rem;
  font-variant-numeric: tabular-nums;
  color: var(--ri-text);
}}
.ri-table thead th {{
  background: var(--ri-table-head);
  color: var(--ri-ink);
  font: 500 0.72rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  text-align: left;
  padding: 0.72rem 0.95rem;
  border-bottom: 1px solid var(--ri-border);
  white-space: nowrap;
}}
.ri-table thead th.num,
.ri-table tbody td.num {{
  text-align: right;
}}
.ri-table tbody td {{
  padding: 0.64rem 0.95rem;
  border-bottom: 1px solid color-mix(in srgb, var(--ri-border) 65%, transparent);
  color: var(--ri-text);
  white-space: nowrap;
}}
.ri-table tbody tr:last-child td {{
  border-bottom: none;
}}
.ri-table tbody tr:hover {{
  background: var(--ri-table-hover);
}}

/* Decision & Insight Cards (Staggered Reveal) */
.decision-kicker {{
  font: 500 0.7rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--ri-primary-ink);
  margin: 1.25rem 0 0.85rem;
}}
.action-kicker-main {{
  color: var(--ri-secondary-ink);
  margin-top: 1.65rem;
}}
.finding-card, .action-card {{
  color: var(--ri-text);
  background: color-mix(in srgb, var(--ri-surface) 93%, transparent);
  border: 1px solid var(--ri-border);
  border-radius: 17px;
  box-shadow: 0 14px 34px var(--ri-shadow);
  padding: 1.2rem 1.25rem 1.3rem;
  height: 100%;
  backdrop-filter: blur(14px);
  transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
  animation: card-reveal 0.42s cubic-bezier(0.22, 1, 0.36, 1) both;
}}
.finding-card:hover, .action-card:hover {{
  transform: translateY(-3px);
  border-color: var(--ri-border-strong);
  box-shadow: 0 18px 40px var(--ri-shadow);
}}
.finding-card {{
  border-top: 2.5px solid var(--ri-primary);
}}
.finding-index {{
  font: 500 0.68rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.14em;
  color: var(--ri-primary-ink);
  text-transform: uppercase;
}}
.finding-title, .action-title {{
  font: 500 1.04rem 'Outfit', sans-serif;
  letter-spacing: -0.02em;
  margin: 0.6rem 0 0.5rem;
  color: var(--ri-ink);
}}
.finding-evidence {{
  margin: 0.55rem 0;
  padding: 0.58rem 0.8rem;
  border-left: 2px solid var(--ri-primary);
  background: color-mix(in srgb, var(--ri-primary) 9%, var(--ri-surface));
  border-radius: 0 10px 10px 0;
  font-size: 0.84rem;
  line-height: 1.5;
  color: var(--ri-ink);
}}
.finding-copy, .action-copy {{
  font-size: 0.9rem;
  line-height: 1.56;
  margin: 0;
  font-weight: 350;
  color: var(--ri-text);
}}
.finding-implication {{
  margin: 0.62rem 0 0;
  font-size: 0.82rem;
  line-height: 1.5;
  color: var(--ri-muted);
}}
.finding-implication b {{
  color: var(--ri-primary-ink);
  font-weight: 600;
}}
.action-card {{
  border-top: 2.5px solid var(--ri-secondary);
  padding: 1.35rem;
}}
.action-kicker {{
  font: 500 0.68rem 'Space Grotesk', sans-serif;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  color: var(--ri-secondary-ink);
}}
.action-title {{
  font-size: 1.15rem;
}}
.action-evidence {{
  margin: 0.7rem 0;
  padding: 0.78rem 0.9rem;
  border-left: 2.5px solid var(--ri-primary);
  background: color-mix(in srgb, var(--ri-primary) 10%, var(--ri-surface));
  color: var(--ri-ink);
  border-radius: 0 12px 12px 0;
  font-size: 0.88rem;
  line-height: 1.55;
}}
.action-meta {{
  font-size: 0.82rem;
  line-height: 1.55;
  margin: 0.65rem 0 0;
  color: var(--ri-muted);
}}
.action-meta b {{
  color: var(--ri-ink);
}}

/* Staggered Insight & Action Card Choreography */
.finding-card-0 {{ animation-delay: 0.24s; }}
.finding-card-1 {{ animation-delay: 0.34s; }}
.finding-card-2 {{ animation-delay: 0.44s; }}
.action-card-0 {{ animation-delay: 0.28s; }}
.action-card-1 {{ animation-delay: 0.40s; }}

/* Direction-Aware Section Stage Transitions */
[class*="st-key-question-stage-"] {{
  animation: section-enter 0.32s cubic-bezier(0.22, 1, 0.36, 1) both;
}}
[class*="st-key-question-stage-next"] {{ --stage-x: 16px; }}
[class*="st-key-question-stage-previous"] {{ --stage-x: -16px; }}
[class*="st-key-question-stage-neutral"] {{ --stage-x: 0px; }}

/* Chart-First Reveal & Native SVG Layer Entry Animations */
[class*="st-key-q1-monthly-primary"],
[class*="st-key-q2-regional-primary"],
[class*="st-key-q3-category-primary"],
[class*="st-key-q4-discount-primary"],
[class*="st-key-q5-decision-primary"] {{
  animation: panel-in 0.34s 0.04s cubic-bezier(0.22, 1, 0.36, 1) both;
}}

[class*="st-key-q1-annual-support"],
[class*="st-key-q1-heatmap-support"],
[class*="st-key-q2-margin-support"],
[class*="st-key-q3-subcategory-support"],
[class*="st-key-q4-bands-support"] {{
  animation: panel-in 0.34s 0.16s cubic-bezier(0.22, 1, 0.36, 1) both;
}}

/* Line chart progressive draw */
[class*="st-key-q1-monthly-primary"] .scatterlayer .trace .lines {{
  animation: svg-wipe-right 0.72s 0.08s cubic-bezier(0.22, 1, 0.36, 1) both;
}}
[class*="st-key-q1-monthly-primary"] .scatterlayer .trace .points {{
  animation: svg-fade-in 0.35s 0.38s ease both;
}}

/* Vertical bar growth */
[class*="st-key-q1-annual-support"] .barlayer,
[class*="st-key-q3-category-primary"] .barlayer,
[class*="st-key-q4-bands-support"] .barlayer,
[class*="st-key-q5-decision-primary"] .barlayer {{
  animation: svg-wipe-up 0.56s 0.14s cubic-bezier(0.22, 1, 0.36, 1) both;
}}

/* Horizontal bar sweep */
[class*="st-key-q2-margin-support"] .barlayer,
[class*="st-key-q3-subcategory-support"] .barlayer {{
  animation: svg-wipe-right 0.58s 0.16s cubic-bezier(0.22, 1, 0.36, 1) both;
}}

/* Scatter & Heatmap entry */
[class*="st-key-q2-regional-primary"] .scatterlayer .trace,
[class*="st-key-q4-discount-primary"] .scatterlayer .trace,
[class*="st-key-q1-heatmap-support"] .heatmaplayer {{
  animation: svg-fade-in 0.48s 0.12s ease both;
}}

.dashboard-footer {{
  margin-top: 2.5rem;
  padding-top: 1rem;
  border-top: 1px solid var(--ri-border);
  color: var(--ri-muted);
  text-align: center;
  font-size: 0.82rem;
}}

@keyframes section-enter {{
  from {{ opacity: 0.2; transform: translateX(var(--stage-x, 0)); }}
  to {{ opacity: 1; transform: translateX(0); }}
}}
@keyframes panel-in {{
  from {{ opacity: 0; transform: translateY(10px); }}
  to {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes card-reveal {{
  from {{ opacity: 0; transform: translateY(14px) scale(0.988); }}
  to {{ opacity: 1; transform: translateY(0) scale(1); }}
}}
@keyframes svg-wipe-right {{
  from {{ clip-path: inset(0 100% 0 0); opacity: 0.5; }}
  to {{ clip-path: inset(0 0 0 0); opacity: 1; }}
}}
@keyframes svg-wipe-up {{
  from {{ clip-path: inset(100% 0 0 0); opacity: 0.5; }}
  to {{ clip-path: inset(0 0 0 0); opacity: 1; }}
}}
@keyframes svg-fade-in {{
  from {{ opacity: 0; }}
  to {{ opacity: 1; }}
}}
@keyframes ambient-pulse {{
  0%, 100% {{ transform: scale(1); opacity: 0.88; }}
  50% {{ transform: scale(1.18); opacity: 1; }}
}}
@keyframes orbit-breathe {{
  0%, 100% {{ opacity: 0.72; }}
  50% {{ opacity: 1; }}
}}

@media (max-width: 980px) {{
  .metric-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .network-stage {{ height: 270px; }}
}}

@media (max-width: 700px) {{
  .block-container, [data-testid="stMainBlockContainer"] {{ padding-top: 4.9rem !important; }}
  .hero-copy-block {{ min-height: 0; padding: 1.1rem 0 0.5rem; }}
  .hero-title {{ font-size: 2.65rem; }}
  .network-stage {{ height: 225px; margin: 0 auto; }}
  .metric-grid {{ gap: 0.65rem; }}
  .metric-card {{ padding: 1rem; min-height: 140px; }}
  .metric-value {{ font-size: 1.5rem; }}
  .metric-context {{ font-size: 0.54rem; }}
  .st-key-active_question div[role="radiogroup"] {{
    width: 100%;
    overflow-x: auto;
    flex-wrap: nowrap;
  }}
  .st-key-active_question div[role="radiogroup"] label {{
    white-space: nowrap;
    padding: 0.52rem 0.78rem !important;
  }}
}}

@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{
    scroll-behavior: auto !important;
    animation-duration: 0.01ms !important;
    animation-delay: 0ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }}
}}
</style>
"""
