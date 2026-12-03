CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;350;400;450;500;600&family=Space+Grotesk:wght@400;500;600&display=swap');
:root {
  --dashboard-accent: #f09a78;
  --dashboard-accent-2: #61cbbb;
  --dashboard-glow: rgba(97, 203, 187, .2);
  --retail-amber: #e8b56b;
  --retail-violet: #a99be2;
}
html, body, [class*="st-"] {font-family: 'Outfit', sans-serif; font-weight: 350;}
.block-container {max-width: 1500px; padding-top: 1rem; padding-bottom: 3.5rem;}
[data-testid="stAppViewContainer"] {
  position: relative;
  background-color: var(--background-color);
  background-image:
    radial-gradient(ellipse at 8% 5%, rgba(53, 178, 167, .19), transparent 29rem),
    radial-gradient(ellipse at 91% 8%, rgba(227, 139, 105, .15), transparent 26rem),
    radial-gradient(ellipse at 72% 56%, rgba(127, 113, 183, .08), transparent 33rem),
    radial-gradient(circle at 1px 1px, rgba(141, 193, 185, .12) 1px, transparent 1.3px),
    linear-gradient(rgba(127, 177, 171, .045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(127, 177, 171, .045) 1px, transparent 1px);
  background-size: auto, auto, auto, 25px 25px, 84px 84px, 84px 84px;
  background-position: center, center, center, 0 0, 0 0, 0 0;
  background-attachment: fixed;
}
[data-testid="stAppViewContainer"]::before {
  content: ""; position: fixed; z-index: 0; pointer-events: none; inset: 0;
  opacity: .16;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 520 360' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' stroke='%2376cfc4' stroke-opacity='.33' stroke-width='1'%3E%3Cpath d='M-30 96C75 8 131 174 245 96s168-112 310-12M-25 145C70 60 133 222 250 147S423 31 557 123M-36 201c104-85 167 76 286 1s172-116 312-26M-20 256c104-86 167 76 286 1s172-115 312-26'/%3E%3C/g%3E%3C/svg%3E");
  background-size: 620px 430px; background-position: 76% 8%; background-repeat: repeat;
  mask-image: linear-gradient(110deg, transparent 12%, black 48%, transparent 100%);
}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stMainBlockContainer"] {position: relative; z-index: 1;}
.hero-copy-block {position: relative; padding: 2.4rem .2rem 1.9rem; min-height: 330px; display:flex; flex-direction:column; justify-content:center;}
.hero-copy-block::before {content:""; position:absolute; width:220px; height:220px; left:-85px; top:25px; border:1px solid rgba(97,203,187,.14); border-radius:50%; box-shadow:0 0 0 25px rgba(97,203,187,.025),0 0 0 52px rgba(97,203,187,.018); pointer-events:none;}
.hero-kicker {position:relative; font:500 .7rem 'Space Grotesk',sans-serif; letter-spacing:.19em; color:var(--dashboard-accent-2); text-transform:uppercase; display:flex; align-items:center; gap:.6rem;}
.live-dot,.caption-pulse {display:inline-block; width:7px;height:7px;border-radius:50%;background:var(--dashboard-accent-2);box-shadow:0 0 12px rgba(97,203,187,.75);}
.hero-title {position:relative; font-family:'Outfit',sans-serif; font-size:clamp(2.7rem,5vw,5.2rem); line-height:.99; font-weight:300; letter-spacing:-.055em; margin:1.1rem 0 1rem; color:var(--text-color);}
.hero-title em {font-style:normal;color:var(--dashboard-accent);font-weight:350;}
.hero-copy {position:relative;max-width:39rem;margin:0;opacity:.76;font-size:1.02rem;line-height:1.65;font-weight:350;}
.hero-byline {position:relative;display:flex;align-items:center;margin-top:1.65rem;font:400 .72rem 'Space Grotesk',sans-serif;letter-spacing:.075em;opacity:.78;}
.hero-byline b {font-weight:600;letter-spacing:.02em;color:var(--text-color);}
.byline-rule {height:1px;width:25px;background:var(--dashboard-accent);margin-right:.7rem;}
.network-stage {position:relative;height:340px;max-width:560px;margin:-.2rem 0 .2rem auto;display:flex;align-items:center;justify-content:center;isolation:isolate;}
.network-stage::before {content:"";position:absolute;width:64%;height:68%;border-radius:50%;background:radial-gradient(ellipse,rgba(35,147,142,.2),rgba(209,124,96,.075) 48%,transparent 73%);filter:blur(13px);z-index:-1;}
.retail-network {width:100%;height:100%;overflow:visible;filter:drop-shadow(0 4px 24px rgba(52,168,156,.16));}
.retail-network text {fill:var(--text-color);}
.network-orbit {position:absolute;border:1px solid rgba(97,203,187,.13);border-radius:50%;transform:rotate(-24deg);pointer-events:none;}
.orbit-one {width:78%;height:45%;}.orbit-two {width:58%;height:75%;transform:rotate(38deg);border-style:dashed;border-color:rgba(232,181,107,.15);}
.network-caption {position:absolute;right:7%;bottom:4%;font:500 .64rem 'Space Grotesk',sans-serif;letter-spacing:.19em;color:var(--text-color);opacity:.68;display:flex;align-items:center;gap:.6rem;}
.network-caption i {font-style:normal;color:var(--dashboard-accent);}
.metric-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1rem;margin:.2rem 0 1.15rem;}
.metric-card {--metric-accent:var(--dashboard-accent-2);position:relative;overflow:hidden;min-height:155px;padding:1.2rem 1.25rem 1rem;border:1px solid rgba(139,177,174,.23);border-radius:17px;background:color-mix(in srgb,var(--secondary-background-color) 77%,transparent);box-shadow:0 18px 42px rgba(4,17,20,.1);backdrop-filter:blur(16px);transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease;}
.metric-card::before {content:"";position:absolute;inset:-1px auto auto 0;width:52%;height:2px;background:linear-gradient(90deg,var(--metric-accent),transparent);opacity:.9;}
.metric-card::after {content:"";position:absolute;width:140px;height:140px;border-radius:50%;right:-72px;top:-78px;background:var(--metric-accent);opacity:.07;filter:blur(4px);}
.metric-card:hover {transform:translateY(-4px);border-color:color-mix(in srgb,var(--metric-accent) 58%,transparent);box-shadow:0 20px 44px rgba(3,15,18,.2),0 0 26px color-mix(in srgb,var(--metric-accent) 13%,transparent);}
.metric-sales {--metric-accent:#61cbbb;}.metric-profit {--metric-accent:#e8b56b;}.metric-margin {--metric-accent:#f09a78;}.metric-orders {--metric-accent:#a99be2;}
.metric-topline {display:flex;align-items:center;justify-content:space-between;gap:.6rem;position:relative;z-index:1;}
.metric-label {font:500 .66rem 'Space Grotesk',sans-serif;letter-spacing:.12em;line-height:1.35;color:var(--text-color);opacity:.75;}
.metric-mark {width:9px;height:9px;border:1px solid var(--metric-accent);transform:rotate(45deg);box-shadow:0 0 10px var(--metric-accent);opacity:.9;}
.metric-value {position:relative;z-index:1;margin:.78rem 0 .32rem;font:350 clamp(1.6rem,2.35vw,2.15rem) 'Outfit',sans-serif;letter-spacing:-.045em;line-height:1.1;color:var(--text-color);white-space:nowrap;}
.metric-context {position:relative;z-index:1;font:400 .59rem 'Space Grotesk',sans-serif;letter-spacing:.095em;opacity:.52;}
.metric-signal {position:absolute;right:1.2rem;bottom:1rem;display:flex;align-items:flex-end;gap:3px;height:18px;opacity:.62;}
.metric-signal i {display:block;width:2px;background:var(--metric-accent);border-radius:2px;height:var(--h,35%);}
.metric-signal i:nth-child(2n) {--h:72%;}.metric-signal i:nth-child(3n) {--h:48%;}.metric-signal i:nth-child(4n) {--h:90%;}
h1, h2, h3, [data-testid="stMetricLabel"] {font-family:'Space Grotesk',sans-serif;}
h1 {font-weight:500 !important;letter-spacing:-.035em;} h2,h3 {font-weight:500 !important;letter-spacing:-.02em;}
p,label,span {color:inherit;}
div[data-testid="stAlert"] {border-radius:14px;backdrop-filter:blur(12px);}
div[data-baseweb="tab-list"] {gap:8px;}
button[data-baseweb="tab"] {border-radius:999px;padding:.62rem 1rem;}
button[data-baseweb="tab"] p {font-weight:500;font-family:'Space Grotesk',sans-serif;}
div[data-baseweb="select"] > div,div[data-baseweb="input"] > div {border-radius:12px;}
div[data-testid="stSidebar"] {border-right:1px solid rgba(128,128,128,.22);}
.decision-kicker {font:500 .7rem 'Space Grotesk',sans-serif;letter-spacing:.16em;color:var(--dashboard-accent-2);margin:1.3rem 0 .85rem;}
.action-kicker-main {color:var(--dashboard-accent);margin-top:1.8rem;}
.finding-card,.action-card {color:var(--text-color);background:color-mix(in srgb,var(--secondary-background-color) 83%,transparent);border:1px solid rgba(139,177,174,.23);border-radius:17px;box-shadow:0 14px 34px rgba(4,17,20,.12);padding:1.15rem 1.2rem 1.25rem;height:100%;backdrop-filter:blur(14px);}
.finding-card {border-top:2px solid var(--dashboard-accent-2);}
.finding-index {font:500 .68rem 'Space Grotesk',sans-serif;letter-spacing:.14em;color:var(--dashboard-accent-2);text-transform:uppercase;}
.finding-title,.action-title {font:450 1.02rem 'Outfit',sans-serif;letter-spacing:-.02em;margin:.65rem 0 .55rem;}
.finding-copy,.action-copy {font-size:.91rem;line-height:1.58;opacity:.8;margin:0;font-weight:350;}
.action-card {border-top:2px solid var(--dashboard-accent);padding:1.4rem;}
.action-kicker {font:500 .68rem 'Space Grotesk',sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--dashboard-accent);}
.action-title {font-size:1.16rem;}
.action-evidence {margin:.7rem 0;padding:.8rem .9rem;border-left:2px solid var(--dashboard-accent-2);background:color-mix(in srgb,var(--dashboard-accent-2) 9%,transparent);border-radius:0 12px 12px 0;font-size:.88rem;line-height:1.55;}
.action-meta {font-size:.82rem;opacity:.74;line-height:1.55;margin:.65rem 0 0;}
.dashboard-footer {margin-top:2.5rem;padding-top:1rem;border-top:1px solid rgba(128,128,128,.25);color:var(--text-color);opacity:.72;text-align:center;font-size:.82rem;}
@media (max-width: 980px) {.metric-grid {grid-template-columns:repeat(2,minmax(0,1fr));}.network-stage {height:280px;}}
@media (max-width: 700px) {.hero-copy-block {min-height:0;padding:1.3rem 0 .5rem;}.hero-title {font-size:2.9rem;}.network-stage {height:230px;margin:0 auto;}.metric-grid {gap:.65rem;}.metric-card {padding:1rem;min-height:142px;}.metric-value {font-size:1.55rem;}.metric-context {font-size:.53rem;}}
</style>
"""
