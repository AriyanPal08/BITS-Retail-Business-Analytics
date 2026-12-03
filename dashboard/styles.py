"""Shared Midnight Ember / Spring Bloom interface tokens and components."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300..600&family=Space+Grotesk:wght@400;500;600&display=swap');
:root, html[data-theme="light"], body[data-theme="light"] {
  color-scheme: light;
  --ri-bg:#fbfdfb; --ri-bg-soft:#f4f8f5; --ri-surface:#ffffff; --ri-elevated:#fff9fb;
  --ri-ink:#24262a; --ri-text:#414946; --ri-muted:#69716e;
  --ri-primary-ink:#3e7557; --ri-secondary-ink:#a35170;
  --ri-primary:#77b99a; --ri-secondary:#9fcdb3; --ri-coral:#cf7895; --ri-red:#ba647f; --ri-gold:#e6aebb;
  --ri-border:rgba(75,103,85,.16); --ri-grid:rgba(50,65,55,.11);
  --ri-network:#79b99b; --ri-node:#dd93ad; --ri-glow-mint:rgba(112,190,151,.16); --ri-glow-pink:rgba(231,167,187,.16);
  --ri-shadow:rgba(42,62,49,.10);
}
html[data-theme="dark"], body[data-theme="dark"], [data-theme="dark"] {
  color-scheme: dark;
  --ri-bg:#09090b; --ri-bg-soft:#111014; --ri-surface:#171518; --ri-elevated:#211c1b;
  --ri-ink:#ffffff; --ri-text:#e4ddda; --ri-muted:#b8aaa3;
  --ri-primary-ink:#f0b84b; --ri-secondary-ink:#f0a06c;
  --ri-primary:#f0b84b; --ri-secondary:#e78a48; --ri-coral:#e76f51; --ri-red:#c94f55; --ri-gold:#f5d58b;
  --ri-border:rgba(255,221,190,.14); --ri-grid:rgba(255,240,225,.105);
  --ri-network:#e5aa4b; --ri-node:#e76f51; --ri-glow-mint:rgba(240,184,75,.15); --ri-glow-pink:rgba(201,79,85,.12);
  --ri-shadow:rgba(0,0,0,.34);
}
html, body, [class*="st-"] {font-family:'Outfit',sans-serif;font-weight:350;}
.block-container {max-width:1500px;padding-top:1rem;padding-bottom:3.5rem;}
[data-testid="stAppViewContainer"] {position:relative;background-color:var(--ri-bg);background-image:
  radial-gradient(ellipse at 8% 6%,var(--ri-glow-mint),transparent 30rem),
  radial-gradient(ellipse at 92% 8%,var(--ri-glow-pink),transparent 27rem),
  radial-gradient(ellipse at 74% 62%,color-mix(in srgb,var(--ri-primary) 8%,transparent),transparent 36rem),
  radial-gradient(circle at 1px 1px,color-mix(in srgb,var(--ri-network) 16%,transparent) 1px,transparent 1.3px),
  linear-gradient(color-mix(in srgb,var(--ri-network) 6%,transparent) 1px,transparent 1px),
  linear-gradient(90deg,color-mix(in srgb,var(--ri-network) 6%,transparent) 1px,transparent 1px);
  background-size:auto,auto,auto,25px 25px,84px 84px,84px 84px;background-attachment:fixed;}
[data-testid="stAppViewContainer"]::before {content:"";position:fixed;z-index:0;pointer-events:none;inset:0;opacity:.18;
  background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 520 360' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' stroke='%23a39d94' stroke-opacity='.22' stroke-width='1'%3E%3Cpath d='M-30 96C75 8 131 174 245 96s168-112 310-12M-25 145C70 60 133 222 250 147S423 31 557 123M-36 201c104-85 167 76 286 1s172-116 312-26M-20 256c104-86 167 76 286 1s172-115 312-26'/%3E%3C/g%3E%3C/svg%3E");
  background-size:620px 430px;background-position:76% 8%;background-repeat:repeat;mask-image:linear-gradient(110deg,transparent 12%,black 48%,transparent 100%);}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stMainBlockContainer"] {position:relative;z-index:1;color:var(--ri-ink);}
section.main p,section.main label,section.main [data-testid="stMarkdownContainer"] {color:var(--ri-text);}
section.main h1,section.main h2,section.main h3 {color:var(--ri-ink);font-family:'Space Grotesk',sans-serif;letter-spacing:-.025em;}
.hero-copy-block {position:relative;padding:2.4rem .2rem 1.9rem;min-height:330px;display:flex;flex-direction:column;justify-content:center;}
.hero-copy-block::before {content:"";position:absolute;width:220px;height:220px;left:-85px;top:25px;border:1px solid color-mix(in srgb,var(--ri-network) 20%,transparent);border-radius:50%;box-shadow:0 0 0 25px color-mix(in srgb,var(--ri-network) 4%,transparent),0 0 0 52px color-mix(in srgb,var(--ri-network) 3%,transparent);pointer-events:none;}
.hero-kicker {position:relative;font:500 .7rem 'Space Grotesk',sans-serif;letter-spacing:.19em;color:var(--ri-primary-ink);text-transform:uppercase;display:flex;align-items:center;gap:.6rem;}
.live-dot,.caption-pulse {display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--ri-primary);box-shadow:0 0 12px color-mix(in srgb,var(--ri-primary) 65%,transparent);}
.hero-title {position:relative;font-family:'Outfit',sans-serif!important;font-size:clamp(2.7rem,5vw,5.2rem);line-height:.99;font-weight:300!important;letter-spacing:-.055em!important;margin:1.1rem 0 1rem;color:var(--ri-ink)!important;}
.hero-title em {font-style:normal;color:var(--ri-secondary-ink);font-weight:350;}
.hero-copy {position:relative;max-width:39rem;margin:0;opacity:1;font-size:1.02rem;line-height:1.65;font-weight:350;color:var(--ri-text)!important;}
.hero-byline {position:relative;display:flex;align-items:center;margin-top:1.65rem;font:400 .72rem 'Space Grotesk',sans-serif;letter-spacing:.075em;color:var(--ri-muted);}
.hero-byline b {font-weight:600;letter-spacing:.02em;color:var(--ri-ink);}.byline-rule {height:1px;width:25px;background:var(--ri-secondary);margin-right:.7rem;}
.network-stage {position:relative;height:340px;max-width:560px;margin:-.2rem 0 .2rem auto;display:flex;align-items:center;justify-content:center;isolation:isolate;}
.network-stage::before {content:"";position:absolute;width:64%;height:68%;border-radius:50%;background:radial-gradient(ellipse,var(--ri-glow-mint),var(--ri-glow-pink) 48%,transparent 73%);filter:blur(13px);z-index:-1;}
.retail-network {width:100%;height:100%;overflow:visible;filter:drop-shadow(0 4px 24px color-mix(in srgb,var(--ri-network) 20%,transparent));}
.retail-network text {fill:var(--ri-text)!important;}.retail-network #wire stop:nth-child(1){stop-color:var(--ri-network);}.retail-network #wire stop:nth-child(2){stop-color:var(--ri-primary);}.retail-network #wire stop:nth-child(3){stop-color:var(--ri-coral);}
.retail-network .orbital-lines {stroke:var(--ri-network);}.retail-network .outer-nodes {fill:var(--ri-primary);}.retail-network .core-nodes {fill:var(--ri-coral);}.retail-network #coreGlow stop:first-child {stop-color:var(--ri-secondary);}
.network-orbit {position:absolute;border:1px solid color-mix(in srgb,var(--ri-network) 19%,transparent);border-radius:50%;transform:rotate(-24deg);pointer-events:none;}
.orbit-one {width:78%;height:45%;}.orbit-two {width:58%;height:75%;transform:rotate(38deg);border-style:dashed;border-color:color-mix(in srgb,var(--ri-coral) 18%,transparent);}
.network-caption {position:absolute;right:7%;bottom:4%;font:500 .64rem 'Space Grotesk',sans-serif;letter-spacing:.19em;color:var(--ri-muted);display:flex;align-items:center;gap:.6rem;}.network-caption i{font-style:normal;color:var(--ri-secondary);}
.metric-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1rem;margin:.2rem 0 1.15rem;}
.metric-card {--metric-accent:var(--ri-primary);position:relative;overflow:hidden;min-height:155px;padding:1.2rem 1.25rem 1rem;border:1px solid var(--ri-border);border-radius:17px;background:color-mix(in srgb,var(--ri-surface) 88%,transparent);box-shadow:0 18px 42px var(--ri-shadow);backdrop-filter:blur(16px);transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease;animation:panel-in .34s both;}
.metric-card::before {content:"";position:absolute;inset:-1px auto auto 0;width:52%;height:2px;background:linear-gradient(90deg,var(--metric-accent),transparent);opacity:.9;}
.metric-card::after {content:"";position:absolute;width:140px;height:140px;border-radius:50%;right:-72px;top:-78px;background:var(--metric-accent);opacity:.07;filter:blur(4px);}
.metric-card:hover {transform:translateY(-4px);border-color:color-mix(in srgb,var(--metric-accent) 58%,transparent);box-shadow:0 20px 44px var(--ri-shadow),0 0 26px color-mix(in srgb,var(--metric-accent) 13%,transparent);}
.metric-sales{--metric-accent:var(--ri-primary)}.metric-profit{--metric-accent:var(--ri-secondary)}.metric-margin{--metric-accent:var(--ri-coral)}.metric-orders{--metric-accent:var(--ri-red)}
.metric-topline{display:flex;align-items:center;justify-content:space-between;gap:.6rem;position:relative;z-index:1;}.metric-label{font:500 .66rem 'Space Grotesk',sans-serif;letter-spacing:.12em;line-height:1.35;color:var(--ri-text);}
.metric-mark{width:9px;height:9px;border:1px solid var(--metric-accent);transform:rotate(45deg);box-shadow:0 0 10px color-mix(in srgb,var(--metric-accent) 45%,transparent);opacity:.9;}
.metric-value{position:relative;z-index:1;margin:.78rem 0 .32rem;font:350 clamp(1.6rem,2.35vw,2.15rem) 'Outfit',sans-serif;letter-spacing:-.045em;line-height:1.1;color:var(--ri-ink);white-space:nowrap;}
.metric-context{position:relative;z-index:1;font:400 .59rem 'Space Grotesk',sans-serif;letter-spacing:.095em;color:var(--ri-muted);}.metric-signal{position:absolute;right:1.2rem;bottom:1rem;display:flex;align-items:flex-end;gap:3px;height:18px;opacity:.62;}
.metric-signal i{display:block;width:2px;background:var(--metric-accent);border-radius:2px;height:var(--h,35%);}.metric-signal i:nth-child(2n){--h:72%}.metric-signal i:nth-child(3n){--h:48%}.metric-signal i:nth-child(4n){--h:90%}
h1,h2,h3{font-family:'Space Grotesk',sans-serif;} h2,h3{font-weight:500!important;letter-spacing:-.02em;}
div[data-testid="stAlert"]{border-radius:14px;background:var(--ri-surface);color:var(--ri-text);border:1px solid var(--ri-border);}
div[data-baseweb="tab-list"]{gap:8px;padding:.35rem;border:1px solid var(--ri-border);border-radius:999px;background:color-mix(in srgb,var(--ri-surface) 82%,transparent);width:max-content;max-width:100%;}
button[data-baseweb="tab"]{border-radius:999px;padding:.62rem 1rem;transition:background .2s ease,color .2s ease,transform .2s ease;}
button[data-baseweb="tab"] p{font:500 .86rem 'Space Grotesk',sans-serif;color:var(--ri-text)!important;}
button[data-baseweb="tab"][aria-selected="true"]{background:color-mix(in srgb,var(--ri-primary) 21%,var(--ri-surface));box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--ri-primary) 38%,transparent);}
button[data-baseweb="tab"]:focus-visible,button:focus-visible,[role="combobox"]:focus-visible{outline:2px solid var(--ri-secondary)!important;outline-offset:3px;}
.st-key-active_question>label{display:none;}
.st-key-active_question div[role="radiogroup"]{display:flex;flex-wrap:wrap;gap:.35rem;padding:.35rem;border:1px solid var(--ri-border);border-radius:999px;background:color-mix(in srgb,var(--ri-surface) 84%,transparent);width:max-content;max-width:100%;}
.st-key-active_question div[role="radiogroup"] label{margin:0;padding:.56rem .92rem;border:1px solid transparent;border-radius:999px;color:var(--ri-text);transition:background .2s ease,border-color .2s ease,transform .2s ease;}
.st-key-active_question div[role="radiogroup"] label:has(input:checked){background:color-mix(in srgb,var(--ri-primary) 21%,var(--ri-surface));border-color:color-mix(in srgb,var(--ri-primary) 40%,transparent);color:var(--ri-ink);}
.st-key-active_question div[role="radiogroup"] label:has(input:checked) p{color:var(--ri-ink)!important;}
.st-key-active_question div[role="radiogroup"] label:has(input:focus-visible){outline:2px solid var(--ri-secondary);outline-offset:2px;}
.st-key-active_question div[role="radiogroup"] label:hover{transform:translateY(-1px);}
div[data-baseweb="select"]>div,div[data-baseweb="input"]>div{border-radius:12px;}
div[data-testid="stSidebar"]{border-right:1px solid var(--ri-border);background:var(--ri-bg-soft);}
/* BaseWeb menus are rendered in a portal, so target their root independently. */
div[data-baseweb="popover"] ul,div[data-baseweb="menu"],div[data-baseweb="popover"]{background:var(--ri-surface);color:var(--ri-ink);border-color:var(--ri-border);}
div[data-baseweb="popover"] li{color:var(--ri-text);}
.decision-kicker{font:500 .7rem 'Space Grotesk',sans-serif;letter-spacing:.16em;color:var(--ri-primary-ink);margin:1.3rem 0 .85rem;}
.action-kicker-main{color:var(--ri-secondary-ink);margin-top:1.8rem;}
.finding-card,.action-card{color:var(--ri-text);background:color-mix(in srgb,var(--ri-surface) 91%,transparent);border:1px solid var(--ri-border);border-radius:17px;box-shadow:0 14px 34px var(--ri-shadow);padding:1.15rem 1.2rem 1.25rem;height:100%;backdrop-filter:blur(14px);transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease;animation:panel-in .34s both;}
.finding-card:hover,.action-card:hover{transform:translateY(-3px);border-color:color-mix(in srgb,var(--ri-primary) 48%,var(--ri-border));box-shadow:0 18px 38px var(--ri-shadow);}
.finding-card{border-top:2px solid var(--ri-primary);}.finding-index{font:500 .68rem 'Space Grotesk',sans-serif;letter-spacing:.14em;color:var(--ri-primary-ink);text-transform:uppercase;}
.finding-title,.action-title{font:450 1.02rem 'Outfit',sans-serif;letter-spacing:-.02em;margin:.65rem 0 .55rem;color:var(--ri-ink);}
.finding-copy,.action-copy{font-size:.91rem;line-height:1.58;opacity:1;margin:0;font-weight:350;color:var(--ri-text);}
.action-card{border-top:2px solid var(--ri-secondary);padding:1.4rem;}.action-kicker{font:500 .68rem 'Space Grotesk',sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--ri-secondary-ink);}
.action-title{font-size:1.16rem;}.action-evidence{margin:.7rem 0;padding:.8rem .9rem;border-left:2px solid var(--ri-primary);background:color-mix(in srgb,var(--ri-primary) 11%,var(--ri-surface));color:var(--ri-text);border-radius:0 12px 12px 0;font-size:.88rem;line-height:1.55;}
.action-meta{font-size:.82rem;opacity:1;line-height:1.55;margin:.65rem 0 0;color:var(--ri-muted);}
.dashboard-footer{margin-top:2.5rem;padding-top:1rem;border-top:1px solid var(--ri-border);color:var(--ri-muted);text-align:center;font-size:.82rem;}
/* Direction is applied by the small in-app section navigator. */
[class*="st-key-question-stage-"]{animation:section-enter .32s cubic-bezier(.2,.7,.2,1) both;}
[class*="st-key-question-stage-next"]{--stage-x:12px}[class*="st-key-question-stage-previous"]{--stage-x:-12px}[class*="st-key-question-stage-neutral"]{--stage-x:0px}
[class*="st-key-q1-monthly-primary"],[class*="st-key-q2-regional-primary"],[class*="st-key-q3-category-primary"],[class*="st-key-q4-discount-primary"]{animation:panel-in .36s .04s both;}
[class*="st-key-q1-annual-support"],[class*="st-key-q1-heatmap-support"],[class*="st-key-q2-margin-support"],[class*="st-key-q3-subcategory-support"],[class*="st-key-q4-bands-support"]{animation:panel-in .34s .14s both;}
.finding-card-0{animation-delay:.08s}.finding-card-1{animation-delay:.18s}.finding-card-2{animation-delay:.28s}
.action-card-0{animation-delay:.08s}.action-card-1{animation-delay:.2s}
@keyframes section-enter{from{opacity:.35;transform:translateX(var(--stage-x,0))}to{opacity:1;transform:translateX(0)}}
@keyframes panel-in{from{opacity:0;transform:translateY(9px)}to{opacity:1;transform:translateY(0)}}
@media (max-width:980px){.metric-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.network-stage{height:280px;}}
@media (max-width:700px){.hero-copy-block{min-height:0;padding:1.3rem 0 .5rem}.hero-title{font-size:2.9rem}.network-stage{height:230px;margin:0 auto}.metric-grid{gap:.65rem}.metric-card{padding:1rem;min-height:142px}.metric-value{font-size:1.55rem}.metric-context{font-size:.53rem}div[data-baseweb="tab-list"],.st-key-active_question div[role="radiogroup"]{width:100%;overflow-x:auto;flex-wrap:nowrap}button[data-baseweb="tab"]{padding:.55rem .72rem}.st-key-active_question div[role="radiogroup"] label{white-space:nowrap;padding:.55rem .72rem}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;}}
</style>
"""
