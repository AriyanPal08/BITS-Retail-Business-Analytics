CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600&display=swap');
:root {
  --dashboard-accent: #d16c4c;
  --dashboard-accent-2: #4a9c91;
  --dashboard-glow: rgba(209, 108, 76, .17);
}
html, body, [class*="st-"] {font-family: 'DM Sans', sans-serif;}
.block-container {max-width: 1440px; padding-top: 1.2rem; padding-bottom: 3.5rem;}
/* A layered paper-and-teal atmosphere that remains visible in both themes. */
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(ellipse at 8% 7%, rgba(74, 156, 145, .18), transparent 31rem),
    radial-gradient(ellipse at 92% 9%, rgba(209, 108, 76, .15), transparent 27rem),
    radial-gradient(ellipse at 60% 75%, rgba(177, 155, 112, .08), transparent 38rem),
    var(--background-color);
}
[data-testid="stHeader"] {background: transparent;}
.hero-shell {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 2rem;
  padding: 1.8rem 2rem 1.65rem;
  margin: .45rem 0 1.4rem;
  border: 1px solid rgba(128, 128, 128, .18);
  border-radius: 28px;
  background: color-mix(in srgb, var(--secondary-background-color) 78%, transparent);
  box-shadow: 0 20px 60px rgba(20, 33, 38, .10);
  backdrop-filter: blur(18px);
}
.hero-kicker {font-size: .72rem; font-weight: 700; letter-spacing: .18em; text-transform: uppercase; color: var(--dashboard-accent-2);}
.hero-title {font-family: 'Space Grotesk', sans-serif; font-size: clamp(2.1rem, 4vw, 3.55rem); line-height: 1.04; font-weight: 400; letter-spacing: -.045em; margin: .55rem 0 .7rem; color: var(--text-color);}
.hero-title em {font-style: normal; color: var(--dashboard-accent);}
.hero-copy {max-width: 48rem; margin: 0; opacity: .76; font-size: 1rem; line-height: 1.6;}
.hero-chip {white-space: nowrap; padding: .62rem .92rem; border-radius: 999px; background: var(--background-color); border: 1px solid rgba(128,128,128,.22); font-size: .78rem; font-weight: 600; opacity: .9;}

/* Theme-safe surfaces: inherit Streamlit's current foreground/background. */
div[data-testid="stMetric"] {
  background: var(--secondary-background-color);
  border: 1px solid rgba(128, 128, 128, .20);
  padding: 18px 20px;
  border-radius: 20px;
  box-shadow: 0 12px 32px rgba(20, 33, 38, .08);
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
h1, h2, h3 {font-family: 'Space Grotesk', sans-serif;}
h1 {font-weight: 500 !important; letter-spacing: -.035em;}
h2, h3 {font-weight: 500 !important; letter-spacing: -.02em;}
div[data-testid="stAlert"] {border-radius: 14px;}
div[data-baseweb="tab-list"] {gap: 8px;}
button[data-baseweb="tab"] {border-radius: 999px; padding: .62rem 1rem;}
button[data-baseweb="tab"] p {font-weight: 600;}
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {border-radius: 12px;}
div[data-testid="stSidebar"] {border-right: 1px solid rgba(128, 128, 128, .22);}
.creator-badge {
  display: inline-block;
  margin: .2rem 0 1rem;
  padding: .35rem .7rem;
  border: 1px solid rgba(209, 108, 76, .5);
  border-radius: 999px;
  color: var(--text-color);
  background: color-mix(in srgb, var(--dashboard-accent) 13%, var(--secondary-background-color));
  font-size: .82rem;
  letter-spacing: .02em;
}
.section-intro {max-width: 58rem; margin: -.15rem 0 1rem; opacity: .74; line-height: 1.6;}
.finding-card, .action-card {
  color: var(--text-color);
  background: color-mix(in srgb, var(--secondary-background-color) 86%, transparent);
  border: 1px solid rgba(128,128,128,.19);
  border-radius: 20px;
  box-shadow: 0 12px 34px rgba(20,33,38,.08);
  padding: 1.15rem 1.2rem 1.25rem;
  height: 100%;
  backdrop-filter: blur(14px);
}
.decision-kicker {font-size: .73rem; letter-spacing: .16em; font-weight: 700; color: var(--dashboard-accent-2); margin: 1.3rem 0 .85rem;}
.action-kicker-main {color: var(--dashboard-accent); margin-top: 1.8rem;}
.finding-card {border-top: 3px solid var(--dashboard-accent-2);}
.finding-index {font: 700 .72rem 'DM Sans', sans-serif; letter-spacing: .14em; color: var(--dashboard-accent-2); text-transform: uppercase;}
.finding-title, .action-title {font: 500 1.02rem 'Space Grotesk', sans-serif; letter-spacing: -.02em; margin: .65rem 0 .55rem;}
.finding-copy, .action-copy {font-size: .91rem; line-height: 1.58; opacity: .82; margin: 0;}
.action-card {border-top: 3px solid var(--dashboard-accent); padding: 1.4rem;}
.action-kicker {font-size: .72rem; font-weight: 700; letter-spacing: .13em; text-transform: uppercase; color: var(--dashboard-accent);}
.action-title {font-size: 1.16rem;}
.action-evidence {margin: .7rem 0; padding: .8rem .9rem; border-left: 2px solid var(--dashboard-accent-2); background: color-mix(in srgb, var(--dashboard-accent-2) 9%, transparent); border-radius: 0 12px 12px 0; font-size: .88rem; line-height: 1.55;}
.action-meta {font-size: .82rem; opacity: .74; line-height: 1.55; margin: .65rem 0 0;}
@media (max-width: 760px) {
  .hero-shell {align-items: flex-start; flex-direction: column; gap: 1rem; padding: 1.35rem;}
  .hero-title {font-size: 2.2rem;}
  .hero-chip {white-space: normal;}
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
