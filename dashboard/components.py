"""Reusable editorial UI components shared by all pages."""
from __future__ import annotations
import base64, html
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from . import theme
from .data_loader import ASSETS

PAGES = ["Executive Dashboard", "Customer Analytics", "Sales & Business Performance", "Geographical Analysis",
         "Predictive AI", "Customer Reviews & NLP", "Business Decision Lab", "Recommendations & Evidence"]
KIND_LABEL = {"fact": "Observed fact", "model": "Model output", "scenario": "Hypothetical scenario",
              "proposal": "Proposed intervention", "hypothesis": "Untested hypothesis"}


def goto(page: str):
    """Callback for navigation buttons (sidebar and in-page links)."""
    st.session_state["nav"] = page


def esc(x) -> str:
    return html.escape(str(x))


def _uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def _current_index() -> int:
    try:
        return PAGES.index(st.session_state.get("nav", PAGES[0]))
    except ValueError:
        return 0


def motif(i: int) -> str:
    """Quiet geometric motif (flag rhombus / disc / horizon) - a different composition for each page."""
    g, y, b, k = theme.GREEN, theme.YELLOW, theme.BLUE, theme.FOREST
    shapes = {
        0: "",
        1: f'<circle cx="120" cy="90" r="70" fill="{g}" fill-opacity=".92"/><circle cx="150" cy="70" r="46" fill="none" stroke="{y}" stroke-width="1.5"/><circle cx="98" cy="112" r="22" fill="{b}"/>',
        2: f'<g fill="{g}"><rect x="30" y="118" width="34" height="42"/><rect x="74" y="92" width="34" height="68" fill-opacity=".8"/><rect x="118" y="64" width="34" height="96" fill-opacity=".65"/></g><path d="M28 70 C80 60 120 30 186 14" fill="none" stroke="{y}" stroke-width="2"/><circle cx="186" cy="14" r="6" fill="{y}"/>',
        3: f'<g fill="none" stroke="{g}" stroke-width="1.2"><polygon points="110,10 205,85 110,160 15,85"/><polygon points="110,34 172,85 110,136 48,85" stroke="{y}"/><polygon points="110,58 140,85 110,112 80,85"/></g><circle cx="110" cy="85" r="9" fill="{b}"/>',
        4: f'<g fill="{g}">' + "".join(f'<circle cx="{30+x*22}" cy="{22+y_*22}" r="{2.2 if (x+y_)%3 else 4}" fill-opacity="{.35 if (x+y_)%3 else .95}"/>' for x in range(8) for y_ in range(7)) + f'</g><polygon points="110,40 170,85 110,130 50,85" fill="none" stroke="{y}" stroke-width="1.6"/><circle cx="110" cy="85" r="16" fill="{b}"/>',
        5: f'<circle cx="92" cy="80" r="56" fill="{g}" fill-opacity=".9"/><circle cx="142" cy="92" r="56" fill="none" stroke="{y}" stroke-width="1.6"/><path d="M142 36 A56 56 0 0 1 142 148" fill="{b}" fill-opacity=".85"/>',
        6: f'<polygon points="110,30 190,110 30,110" fill="none" stroke="{g}" stroke-width="1.5"/><circle cx="110" cy="74" r="34" fill="{y}" fill-opacity=".9"/><rect x="30" y="122" width="160" height="2" fill="{k}"/><circle cx="48" cy="140" r="8" fill="{b}"/><circle cx="172" cy="140" r="8" fill="{g}"/>',
        7: f'<circle cx="110" cy="92" r="52" fill="{y}" fill-opacity=".92"/><rect x="0" y="92" width="220" height="80" fill="#F6F1E7"/>' + "".join(f'<rect x="{18+n*6}" y="{100+n*12}" width="{184-n*12}" height="1.6" fill="{g}" fill-opacity="{.9-n*.12:.2f}"/>' for n in range(5)),
    }
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 170">' + shapes.get(i, shapes[1]) + "</svg>"
    return f'<img class="motif" alt="" src="{_uri(svg)}">'


def page_header(kicker: str, title: str, question: str, lead: str = ""):
    kicker = kicker.split("·", 1)[-1].strip() if "·" in kicker and kicker[:2] in {f"M{n}" for n in range(1, 8)} else kicker
    st.markdown(f'<div class="ph"><div><div class="eyebrow">{esc(kicker)}</div><h1 class="display">{title}</h1>'
                + (f'<p class="deck">{lead}</p>' if lead else "") + f'</div>{motif(_current_index())}</div>'
                f'<div class="ask"><span>The question this page answers</span><p>{esc(question)}</p></div>', unsafe_allow_html=True)


def section(title: str, text: str = ""):
    st.markdown(f'<div class="sec"><h2>{esc(title)}</h2>' + (f"<p>{text}</p>" if text else "") + "</div>", unsafe_allow_html=True)


def _sentences(items) -> str:
    import re
    out = []
    for i in items:
        i = str(i).strip()
        tail = re.sub(r"<[^>]+>\s*$", "", i)[-1:]
        out.append(i if tail in ".!?)" else i + ".")
    return " ".join(out)


def prose(paragraphs: list[str], small: bool = False):
    st.markdown(f'<div class="prose{" sm" if small else ""}">' + "".join(f"<p>{p}</p>" for p in paragraphs) + "</div>", unsafe_allow_html=True)


def story_row(numeral: str, title: str, paragraphs: list[str]):
    st.markdown(f'<div class="story"><div><div class="no">{numeral}</div><h3>{title}</h3></div><div class="prose">' + "".join(f"<p>{p}</p>" for p in paragraphs) + "</div></div>", unsafe_allow_html=True)


def columns_text(blocks: list[tuple[str, list[str]]]):
    cls = "cols3" if len(blocks) == 3 else "cols2"
    st.markdown(f'<div class="{cls}">' + "".join(f'<div class="col"><h3>{t}</h3>' + "".join(f"<p>{p}</p>" for p in ps) + "</div>" for t, ps in blocks) + "</div>", unsafe_allow_html=True)


def conclusion(text: str, label: str = "In conclusion"):
    st.markdown(f'<div class="conclusion"><div class="lab">{esc(label)}</div><p>{text}</p></div>', unsafe_allow_html=True)


def callout(text: str, kind: str = "fact", warn: bool = False):
    cls = "warn" if warn else kind
    st.markdown(f'<div class="note {cls}"><span class="tag">{KIND_LABEL[kind]}</span>{text}</div>', unsafe_allow_html=True)


def insight_triplet(findings, implications, limitations):
    """Editorial 'reading the evidence' block: findings and implications as prose, limitations as a margin note."""
    st.markdown('<hr class="rule">', unsafe_allow_html=True)
    left, right = st.columns([1.75, 1], gap="large")
    left.markdown('<div class="evi"><h3>What the data show</h3><p class="lead-p">' + _sentences(findings) + '</p><h3>What it means for the business</h3><p class="std">'
                  + _sentences(implications) + "</p></div>", unsafe_allow_html=True)
    right.markdown('<div class="margin-note"><div class="evi"><h3>Keep in mind</h3></div><p>' + _sentences(limitations) + "</p></div>", unsafe_allow_html=True)


def _frame(doc: str, height: int):
    """Render self-generated HTML. st.iframe is the supported API on current Streamlit;
    st.components.v1.html (deprecated, scheduled for removal) is only a fallback for old versions."""
    if hasattr(st, "iframe"):
        st.iframe(doc, height=height, width="stretch")
    else:
        components.html(doc, height=height)


def kpi_row(items: list[dict], height: int | None = None, size: str = "md"):
    """Animated KPI counters inside one sandboxed iframe, so reruns that do not change the items never replay
    the count-up. Ends on the exact value, honours prefers-reduced-motion, and the final value is already in the
    HTML as a no-JS fallback. items: value, label, sub, decimals, prefix, suffix."""
    height = height or {"lg": 178, "md": 150, "sm": 132}[size]
    fs = {"lg": "clamp(34px,4.4vw,58px)", "md": "clamp(28px,3.4vw,44px)", "sm": "clamp(24px,2.7vw,34px)"}[size]
    cells = []
    for it in items:
        d = it.get("decimals", 0); pre = it.get("prefix", "").strip(); suf = it.get("suffix", "")
        final = f"{it['value']:,.{d}f}"
        cells.append(f'<div class="k"><div class="n">' + (f'<span class="u">{esc(pre)}</span>' if pre else "") +
                     f'<span class="v" data-v="{it["value"]}" data-d="{d}">{esc(final)}</span>' + (f'<span class="u s">{esc(suf)}</span>' if suf else "") +
                     f'</div><div class="l">{esc(it["label"])}</div><div class="s">{esc(it.get("sub", ""))}</div></div>')
    doc = f"""<style>@import url('{theme.FONT_URL}');
body{{margin:0;font-family:{theme.BODY};color:{theme.INK};background:transparent}}
.row{{display:grid;grid-template-columns:repeat({len(items)},1fr);border-top:1px solid {theme.FOREST}}}
.k{{padding:18px 20px 14px 20px;border-left:1px solid {theme.LINE}}} .k:first-child{{border-left:0;padding-left:0}}
.n{{font-family:{theme.HEAD};font-size:{fs};font-weight:700;letter-spacing:-.04em;line-height:1.05;color:{theme.FOREST};white-space:nowrap}}
.u{{font-size:.42em;font-weight:600;color:{theme.GREEN2};letter-spacing:0;margin-right:.35em;vertical-align:.5em}} .u.s{{margin:0 0 0 .12em}}
.l{{font-size:13.5px;font-weight:600;margin-top:10px;letter-spacing:-.005em}} .s{{font-size:12px;color:{theme.MUTED};margin-top:3px;line-height:1.45;max-width:230px}}
@media(max-width:700px){{.row{{grid-template-columns:1fr 1fr}}.k:nth-child(odd){{border-left:0;padding-left:0}}}}
</style><div class="row">{''.join(cells)}</div>
<script>
(function(){{
 var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches; if(reduce)return;
 function fmt(v,d){{return v.toLocaleString('en-US',{{minimumFractionDigits:d,maximumFractionDigits:d}});}}
 document.querySelectorAll('.v').forEach(function(el){{
  var t=parseFloat(el.dataset.v),d=parseInt(el.dataset.d),t0=null,dur=1000; el.textContent=fmt(0,d);
  function step(ts){{ if(!t0)t0=ts; var k=Math.min((ts-t0)/dur,1),e=1-Math.pow(1-k,4); el.textContent=(k<1)?fmt(t*e,d):fmt(t,d); if(k<1)requestAnimationFrame(step); }}
  requestAnimationFrame(step);
 }});
}})();
</script>"""
    _frame(doc, height)


def plot(fig, key: str | None = None):
    cfg = {"displaylogo": False, "responsive": True, "displayModeBar": False}
    for kw in ({"width": "stretch", "theme": None}, {"use_container_width": True, "theme": None}, {"use_container_width": True}):
        try:
            st.plotly_chart(fig, key=key, config=cfg, **kw); return
        except TypeError:
            continue


def table(df: pd.DataFrame, name: str, column_config=None, height: int | None = None, download: bool = True):
    kw = dict(hide_index=True, column_config=column_config)
    if height: kw["height"] = height
    try:
        st.dataframe(df, width="stretch", **kw)
    except TypeError:
        st.dataframe(df, use_container_width=True, **kw)
    if download:
        st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"), f"{name}.csv", "text/csv", key=f"dl_{name}")


def hero(title_html: str, sub: str, caption: str, eyebrow: str = "Olist · AI-powered business intelligence"):
    p = ASSETS / "hero_rio.svg"
    art = f'<img class="art" alt="Illustration of Rio de Janeiro with Christ the Redeemer at sunset" src="{_uri(p.read_text(encoding="utf-8"))}">' if p.exists() else ""
    st.markdown(f'<div class="hero">{art}<div class="fade"></div><div class="copy"><div class="eyebrow">{esc(eyebrow)}</div>'
                f'<h1 class="display">{title_html}</h1><p class="deck">{sub}</p></div></div><div class="hero-cap">{caption}</div>', unsafe_allow_html=True)


def pct(x, d=1): return f"{x:.{d}f}%"
def brl(x, d=2): return f"BRL {x:,.{d}f}"
def brl_compact(x):
    """Short money label that always fits a narrow metric: BRL 9.01M / BRL 583k / BRL 162.30."""
    a = abs(x)
    if a >= 1e6: return f"BRL {x/1e6:,.2f}M"
    if a >= 1e4: return f"BRL {x/1e3:,.0f}k"
    return f"BRL {x:,.2f}"
