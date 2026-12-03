CSS = """
<style>
:root {
  --dashboard-accent: #ff4b6e;
  --dashboard-accent-2: #7c5cff;
  --dashboard-glow: rgba(255, 75, 110, .18);
}
.block-container {max-width: 1440px; padding-top: 1.2rem; padding-bottom: 3.5rem;}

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
button[data-baseweb="tab"] {border-radius: 10px 10px 0 0;}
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
