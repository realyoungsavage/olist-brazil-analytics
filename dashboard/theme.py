"""Design system: Premium Brazilian editorial x Swiss modernism x contemporary finance.
Fonts: Manrope (headings), Inter (body), Instrument Serif (a few accents)."""
import base64

IVORY, PAPER, FOREST, INK = "#F6F1E7", "#FBF8F1", "#0B3D2E", "#15201B"
GREEN, GREEN2, YELLOW, BLUE = "#0E5A3A", "#4A8C69", "#D2A63C", "#22407A"
WHITE, MUTED, LINE, RISK = "#FFFFFF", "#6A6F66", "#DDD5C3", "#A8321F"
RISK_SCALE = ["#F6EBC8", "#D2A63C", "#C26B2A", "#A8321F"]
GREEN_SCALE = ["#EEF1E6", "#8DB79B", "#0E5A3A"]
HEAD = "Manrope, 'Helvetica Neue', Helvetica, Arial, sans-serif"
BODY = "Inter, 'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "'Instrument Serif', Georgia, 'Times New Roman', serif"
FONT = BODY
FONT_URL = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Manrope:wght@500;600;700;800"
            "&family=Instrument+Serif:ital@0;1&display=swap")

NAV_COUNT = 8


def _svg_uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


SIDE_ART = _svg_uri('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 300"><g fill="none" stroke="#E0B450" stroke-opacity=".10" stroke-width="1">'
                    '<polygon points="140,10 270,150 140,290 10,150"/><polygon points="140,52 228,150 140,248 52,150"/></g>'
                    '<circle cx="140" cy="150" r="46" fill="#22407A" fill-opacity=".22"/></svg>')


def css(page_index: int) -> str:
    """Global CSS. The page-entry keyframe NAME contains the page index, so the entrance animation restarts
    only when the page changes - never on filter or slider reruns."""
    nums = "".join(f'[data-testid="stSidebar"] .st-key-nav_{i} button p::before{{content:"{i+1:02d}";}}' for i in range(NAV_COUNT))
    return f"""
<style>
@import url('{FONT_URL}');
:root {{ --ivory:{IVORY}; --paper:{PAPER}; --forest:{FOREST}; --ink:{INK}; --green:{GREEN}; --green2:{GREEN2};
  --gold:{YELLOW}; --blue:{BLUE}; --muted:{MUTED}; --line:{LINE}; --risk:{RISK}; }}
html, body, .stApp, [data-testid="stMarkdownContainer"], label, input, textarea, button {{ font-family:{BODY}; }}
.stApp {{ background:var(--ivory); color:var(--ink); }}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{ display:none !important; }}
header[data-testid="stHeader"] {{ background:transparent; }}
[data-testid="stMainBlockContainer"], .block-container {{ max-width:1240px; padding:2.4rem 3rem 5rem 3rem;
  animation:pgIn{page_index} 320ms cubic-bezier(.22,.61,.36,1) both; }}
@keyframes pgIn{page_index} {{ from {{opacity:0; transform:translateY(12px);}} to {{opacity:1; transform:none;}} }}
h1,h2,h3,h4 {{ font-family:{HEAD}; color:var(--ink); }}

/* ---------- Sidebar: deep forest navigation ---------- */
[data-testid="stSidebar"] {{ background:var(--forest) url('{SIDE_ART}') no-repeat center bottom / 100% auto; border-right:0; }}
[data-testid="stSidebar"] .block-container {{ animation:none; }}
[data-testid="stSidebarUserContent"] {{ padding:1.8rem .6rem 1.4rem .6rem !important; }}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap:.2rem; }}
.brand, .brand-sub, .side-note {{ padding-left:.9rem; padding-right:.6rem; }}
.brand {{ font-family:{HEAD}; font-weight:800; font-size:2.1rem; letter-spacing:-.045em; color:#F6F1E7; line-height:1; display:flex; align-items:center; gap:.55rem; }}
.brand img {{ width:26px; height:26px; }}
.brand-sub {{ font-size:.8rem; color:rgba(246,241,231,.62); margin:.55rem 0 1.8rem 0; letter-spacing:.01em; }}
[data-testid="stSidebar"] .stButton {{ margin:0; }}
[data-testid="stSidebar"] .stButton > button {{ width:100%; justify-content:flex-start; background:transparent; border:0; border-left:2px solid transparent;
  border-radius:0; padding:.6rem .9rem; box-shadow:none; min-height:2.6rem; color:rgba(246,241,231,.72); transition:background-color .2s ease, color .2s ease, border-color .2s ease, padding-left .2s ease; }}
[data-testid="stSidebar"] .stButton > button > div {{ width:100%; justify-content:flex-start; }}
[data-testid="stSidebar"] .stButton > button p {{ width:100%; font-family:{HEAD}; font-weight:600; font-size:.92rem; letter-spacing:-.005em; color:inherit; text-align:left; display:grid; grid-template-columns:1.3rem 1fr; gap:.8rem; align-items:baseline; line-height:1.25; }}
[data-testid="stSidebar"] .stButton > button p::before {{ font-family:{BODY}; font-size:.68rem; font-weight:500; letter-spacing:.08em; color:rgba(224,180,80,.8); min-width:1.2rem; }}
[data-testid="stSidebar"] .stButton > button:hover {{ background:rgba(246,241,231,.07); color:#fff; padding-left:1.1rem; }}
[data-testid="stSidebar"] .stButton > button[kind="primary"], [data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {{ background:rgba(246,241,231,.1); border-left-color:var(--gold); color:#fff; }}
[data-testid="stSidebar"] .stButton > button:focus-visible {{ outline:2px solid var(--gold); outline-offset:-2px; }}
{nums}
.side-note {{ font-size:.72rem; color:rgba(246,241,231,.5); line-height:1.55; margin-top:2rem; padding:0 .3rem; }}

/* ---------- Editorial typography ---------- */
.eyebrow {{ font-size:.85rem; font-weight:500; color:var(--green); display:flex; align-items:center; gap:.7rem; letter-spacing:.01em; }}
.eyebrow::before {{ content:""; width:30px; height:1px; background:var(--gold); }}
.display {{ font-family:{HEAD}; font-weight:800; font-size:clamp(2.3rem,4.4vw,3.9rem); letter-spacing:-.04em; line-height:1.03; margin:.9rem 0 1.1rem 0; color:var(--forest); }}
.display mark {{ background:none; color:var(--green); font-family:{SERIF}; font-style:italic; font-weight:400; letter-spacing:-.015em; font-size:1.1em; padding:0; white-space:nowrap; }}
.deck {{ font-size:1.12rem; line-height:1.65; color:#4B524B; max-width:36rem; margin:0; }}
.ph {{ display:grid; grid-template-columns:1fr 210px; gap:2rem; align-items:center; }}
.ph .motif {{ width:210px; height:170px; justify-self:end; opacity:.95; }}
.ask {{ margin:1.7rem 0 2.2rem 0; padding-top:1.1rem; border-top:1px solid var(--line); max-width:46rem; }}
.ask span {{ display:block; font-size:.78rem; color:var(--muted); margin-bottom:.35rem; }}
.ask p {{ font-family:{SERIF}; font-style:italic; font-size:1.5rem; line-height:1.3; margin:0; color:var(--ink); }}
.sec {{ margin:3.6rem 0 1.4rem 0; }}
.sec h2 {{ font-family:{HEAD}; font-weight:700; font-size:1.75rem; letter-spacing:-.025em; margin:0; padding:0; color:var(--forest); }}
.sec p {{ color:var(--muted); font-size:.92rem; line-height:1.6; margin:.5rem 0 0 0; max-width:42rem; }}
.prose p, p.prose {{ font-size:1rem; line-height:1.75; color:#26302A; margin:0 0 1rem 0; max-width:40rem; }}
.prose strong {{ font-weight:600; color:var(--forest); }}
.prose.sm p {{ font-size:.9rem; line-height:1.65; color:#4B524B; }}
.mini {{ font-family:{HEAD}; font-size:.9rem; font-weight:700; color:var(--green); margin:0 0 .5rem 0; letter-spacing:-.005em; }}
.small {{ font-size:.82rem; color:var(--muted); line-height:1.5; }}
.rule {{ border:0; border-top:1px solid var(--line); margin:2rem 0; }}

/* Story rows: numbered editorial passages instead of boxed cards */
.story {{ display:grid; grid-template-columns:minmax(150px,.7fr) 2fr; gap:2.4rem; padding:1.6rem 0; border-top:1px solid var(--line); }}
.story:last-of-type {{ border-bottom:1px solid var(--line); }}
.story .no {{ font-family:{SERIF}; font-style:italic; font-size:2.6rem; line-height:1; color:var(--gold); }}
.story h3 {{ font-family:{HEAD}; font-weight:700; font-size:1.25rem; letter-spacing:-.02em; margin:.5rem 0 0 0; color:var(--forest); }}
.story .prose p {{ max-width:44rem; }}
.cols2 {{ display:grid; grid-template-columns:1fr 1fr; gap:3rem; }}
.cols3 {{ display:grid; grid-template-columns:repeat(3,1fr); gap:2.2rem; }}
.col h3 {{ font-family:{HEAD}; font-weight:700; font-size:1.05rem; margin:0 0 .6rem 0; padding-top:.9rem; border-top:2px solid var(--forest); color:var(--forest); letter-spacing:-.01em; }}
.col p {{ font-size:.94rem; line-height:1.7; color:#33403A; margin:0 0 .8rem 0; }}
@media (max-width: 900px) {{ .story, .cols2, .cols3, .ph {{ grid-template-columns:1fr; gap:1rem; }} .ph .motif {{ display:none; }} }}

/* Reading the evidence */
.evi h3 {{ font-family:{HEAD}; font-weight:700; font-size:.92rem; color:var(--green); margin:0 0 .5rem 0; }}
.evi .lead-p {{ font-size:1.12rem; line-height:1.7; color:var(--ink); margin:0 0 1.6rem 0; }}
.evi .std {{ font-size:.98rem; line-height:1.7; color:#33403A; margin:0 0 1rem 0; }}
.margin-note {{ border-left:1px solid var(--gold); padding-left:1.2rem; }}
.margin-note p {{ font-size:.86rem; line-height:1.65; color:#5A6159; margin:0; }}

/* Notes (replace badges + bordered callouts) */
.note {{ border-left:2px solid var(--green); padding:.35rem 0 .35rem 1.1rem; margin:1.2rem 0; max-width:50rem; font-size:.92rem; line-height:1.65; color:#2F3A34; }}
.note .tag {{ font-family:{HEAD}; font-weight:700; font-size:.78rem; color:var(--green); margin-right:.55rem; }}
.note.model {{ border-color:var(--blue); }} .note.model .tag {{ color:var(--blue); }}
.note.scenario {{ border-color:var(--gold); }} .note.scenario .tag {{ color:#8A6A14; }}
.note.proposal {{ border-color:var(--ink); }} .note.proposal .tag {{ color:var(--ink); }}
.note.hypothesis {{ border-color:#A9A89B; }} .note.hypothesis .tag {{ color:var(--muted); }}
.note.warn {{ border-color:var(--risk); }} .note.warn .tag {{ color:var(--risk); }}

.conclusion {{ margin:3.4rem 0 1.6rem 0; padding:2.4rem 0 0 0; border-top:2px solid var(--forest); display:grid; grid-template-columns:minmax(150px,.7fr) 2fr; gap:2.4rem; }}
.conclusion .lab {{ font-family:{HEAD}; font-weight:700; color:var(--green); font-size:.92rem; }}
.conclusion p {{ font-family:{SERIF}; font-size:1.85rem; line-height:1.3; color:var(--forest); margin:0; max-width:46rem; letter-spacing:-.005em; }}

/* Hero */
.hero {{ position:relative; min-height:470px; border-radius:6px; overflow:hidden; background:var(--ivory); }}
.hero .art {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:right center; }}
.hero .fade {{ position:absolute; inset:0; background:linear-gradient(90deg, var(--ivory) 0%, var(--ivory) 26%, rgba(246,241,231,.82) 40%, rgba(246,241,231,.4) 54%, rgba(246,241,231,0) 70%); }}
.hero .copy {{ position:relative; padding:3.4rem 0 3rem 0; max-width:46%; }}
.hero .stamp-flag {{ position:absolute; left:2.6rem; bottom:1.6rem; display:flex; gap:.5rem; align-items:center; font-size:.76rem; color:var(--muted); }}
.hero-cap {{ font-size:.74rem; color:var(--muted); margin-top:.5rem; text-align:right; }}
@media (max-width: 900px) {{ .hero .copy {{ max-width:100%; padding:2rem 1.4rem; }} .hero .fade {{ background:linear-gradient(180deg,var(--ivory) 20%, rgba(246,241,231,.55) 100%); }} .hero .stamp-flag {{ display:none; }} }}

/* Letter (proposed message) */
.stamp {{ display:inline-block; font-size:.78rem; font-weight:600; color:var(--risk); border-bottom:1px solid var(--risk); padding-bottom:.1rem; margin-bottom:1rem; }}
.msg {{ background:var(--paper); border:1px solid var(--line); padding:2rem 2.2rem; max-width:620px; box-shadow:0 18px 40px -22px rgba(11,61,46,.35); font-size:.96rem; line-height:1.75; position:relative; }}
.msg::before {{ content:""; position:absolute; left:0; top:0; width:100%; height:3px; background:linear-gradient(90deg,var(--green) 0 33%,var(--gold) 33% 66%,var(--blue) 66%); }}
.msg .subj {{ font-family:{HEAD}; font-weight:700; border-bottom:1px solid var(--line); padding-bottom:.7rem; margin-bottom:1rem; }}

/* ---------- Widgets ---------- */
[data-testid="stMain"] .stButton > button, [data-testid="stMain"] .stDownloadButton > button {{ background:transparent; color:var(--green); border:1px solid var(--green);
  border-radius:999px; font-weight:600; padding:.35rem 1.1rem; transition:background-color .2s ease, color .2s ease, transform .2s ease; }}
[data-testid="stMain"] .stButton > button:hover, [data-testid="stMain"] .stDownloadButton > button:hover {{ background:var(--green); color:#fff; transform:translateY(-1px); }}
[data-testid="stMain"] .stButton > button:focus-visible, [data-testid="stMain"] .stDownloadButton > button:focus-visible, a:focus-visible {{ outline:3px solid var(--gold); outline-offset:2px; }}
[data-testid="stExpander"] {{ background:transparent; border:0; border-top:1px solid var(--line); border-radius:0; }}
[data-testid="stExpander"] details {{ border:0; }}
[data-testid="stExpander"] summary {{ padding:1rem 0; }}
[data-testid="stExpander"] summary p {{ font-family:{HEAD}; font-weight:600; font-size:1.02rem; letter-spacing:-.01em; }}
[data-testid="stExpander"] summary:hover p {{ color:var(--green); }}
[data-testid="stExpander"]:last-of-type {{ border-bottom:1px solid var(--line); }}
[data-testid="stMetric"] {{ background:transparent; border:0; border-left:1px solid var(--line); padding:.1rem 0 .1rem .9rem; }}
[data-testid="stMetricLabel"] p {{ font-size:.8rem; color:var(--muted); }}
[data-testid="stMetricValue"] {{ font-family:{HEAD}; font-weight:700; letter-spacing:-.025em; color:var(--forest); font-size:clamp(1.2rem,1.75vw,1.7rem) !important; line-height:1.15; }}
/* never truncate metric text with an ellipsis: wrap instead */
[data-testid="stMetricValue"], [data-testid="stMetricValue"] > div, [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] > div, [data-testid="stMetricLabel"] p, [data-testid="stMetricDelta"], [data-testid="stMetricDelta"] > div {{
  overflow:visible !important; text-overflow:clip !important; white-space:normal !important; overflow-wrap:anywhere; }}
.stTabs [data-baseweb="tab-list"] {{ gap:2.2rem; border-bottom:1px solid var(--line); }}
.stTabs [data-baseweb="tab"] {{ padding:.7rem 0; background:transparent; height:auto; }}
.stTabs [data-baseweb="tab"] p {{ font-family:{HEAD}; font-weight:600; font-size:.95rem; color:var(--muted); letter-spacing:-.005em; }}
.stTabs [aria-selected="true"] p {{ color:var(--forest); }}
.stTabs [data-baseweb="tab-highlight"] {{ background:var(--green); height:2px; }}
.stTabs [data-baseweb="tab-border"] {{ display:none; }}
[data-testid="stPlotlyChart"] {{ background:transparent; border:0; padding:0; }}
[data-testid="stDataFrame"] {{ border:1px solid var(--line); border-radius:4px; }}
[data-testid="stCaptionContainer"] {{ color:var(--muted); }}

@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ animation:none !important; transition:none !important; scroll-behavior:auto !important; }}
}}
</style>
"""


def style_fig(fig, height: int = 380, legend: bool = True):
    """Shared Plotly look: transparent canvas on ivory, hairline grid, Inter text, restrained 300 ms transitions."""
    fig.update_layout(
        height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=BODY, size=12, color=INK),
        margin=dict(l=24, r=18, t=58, b=42),
        title=dict(font=dict(family=HEAD, size=15, color=FOREST), x=0.0, xanchor="left", y=0.96),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1, font=dict(size=11, color=MUTED)),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=LINE, font=dict(family=BODY, size=12, color=INK)),
        transition=dict(duration=300, easing="cubic-in-out"),
        colorway=[GREEN, YELLOW, BLUE, GREEN2, MUTED],
    )
    fig.update_xaxes(automargin=True, showgrid=False, linecolor="rgba(21,32,27,.25)", tickfont=dict(size=11, color=MUTED), zeroline=False, ticks="outside", tickcolor="rgba(21,32,27,.25)")
    fig.update_yaxes(automargin=True, title_standoff=14, gridcolor="rgba(21,32,27,.08)", linecolor="rgba(0,0,0,0)", tickfont=dict(size=11, color=MUTED), zeroline=False)
    return fig
