CSS = """
<style>
:root {
  --dashboard-accent: #ff4b6e;
  --dashboard-accent-2: #7c5cff;
  --dashboard-glow: rgba(255, 75, 110, .18);
}
.block-container {max-width: 1440px; padding-top: 1.2rem; padding-bottom: 3.5rem;}
/* A quiet, product-style canvas that adapts to Streamlit light/dark themes. */
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(circle at 8% 2%, rgba(124, 92, 255, .12), transparent 26rem),
    radial-gradient(circle at 92% 12%, rgba(255, 75, 110, .10), transparent 23rem),
    var(--background-color);
}
[data-testid="stHeader"] {background: transparent;}
.hero-shell {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 2rem;
  padding: 1.5rem 1.65rem 1.35rem;
  margin-bottom: 1.1rem;
  border: 1px solid rgba(128, 128, 128, .22);
  border-radius: 24px;
  background: linear-gradient(135deg, rgba(255,255,255,.14), rgba(124,92,255,.08));
  box-shadow: 0 18px 55px rgba(0,0,0,.10);
}
.hero-kicker {font-size: .76rem; letter-spacing: .16em; text-transform: uppercase; opacity: .70;}
.hero-title {font-size: clamp(2rem, 4vw, 3.7rem); line-height: .98; font-weight: 800; letter-spacing: -.055em; margin: .35rem 0 .55rem;}
.hero-title span {color: var(--text-color);}
.hero-title em {font-style: normal; background: linear-gradient(100deg, var(--dashboard-accent), var(--dashboard-accent-2)); -webkit-background-clip: text; background-clip: text; color: transparent;}
.hero-copy {max-width: 46rem; margin: 0; opacity: .72; font-size: .96rem;}
.hero-chip {white-space: nowrap; padding: .55rem .85rem; border-radius: 999px; background: var(--secondary-background-color); border: 1px solid rgba(128,128,128,.22); font-size: .78rem; opacity: .82;}

/* Theme-safe surfaces: inherit Streamlit's current foreground/background. */
div[data-testid="stMetric"] {
  background: var(--secondary-background-color);
  border: 1px solid rgba(128, 128, 128, .28);
  padding: 16px 18px;
  border-radius: 16px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, .08);
  transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}
div[data-testid="stMetric"]:hover {
  transform: translateY(-3px);
  border-color: var(--dashboard-accent);
  box-shadow: 0 12px 30px var(--dashboard-glow);
}
div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricLabel"],
div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
  color: var(--text-color) !important;
}
h1, h2, h3, p, label, span {color: inherit;}
h1 {
  background: linear-gradient(90deg, var(--dashboard-accent), var(--dashboard-accent-2));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent !important;
  font-weight: 800 !important;
  letter-spacing: -.025em;
}
h2, h3 {font-weight: 700 !important;}
div[data-testid="stAlert"] {border-radius: 14px;}
div[data-baseweb="tab-list"] {gap: 8px;}
button[data-baseweb="tab"] {border-radius: 999px; padding: .55rem .95rem;}
button[data-baseweb="tab"] p {font-weight: 600;}
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {border-radius: 12px;}
div[data-testid="stSidebar"] {border-right: 1px solid rgba(128, 128, 128, .22);}
.creator-badge {
  display: inline-block;
  margin: .2rem 0 1rem;
  padding: .35rem .7rem;
  border: 1px solid rgba(255, 75, 110, .5);
  border-radius: 999px;
  color: var(--text-color);
  background: linear-gradient(90deg, rgba(255,75,110,.14), rgba(124,92,255,.14));
  font-size: .82rem;
  letter-spacing: .02em;
}
.dashboard-footer {
  margin-top: 2.5rem;
  padding-top: 1rem;
  border-top: 1px solid rgba(128, 128, 128, .25);
  color: var(--text-color);
  opacity: .72;
  text-align: center;
  font-size: .82rem;
}
</style>
"""
