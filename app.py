"""Olist | Brazil E-Commerce Analytics.  Launch: streamlit run app.py"""
from pathlib import Path
import streamlit as st
from PIL import Image

_ICON = Path(__file__).parent / "dashboard" / "assets" / "favicon.png"
st.set_page_config(page_title="Olist | Brazil E-Commerce Analytics", page_icon=Image.open(_ICON) if _ICON.exists() else None,
                   layout="wide", initial_sidebar_state="expanded")

from dashboard import data_loader as dl, theme
from dashboard.components import PAGES, goto, _uri
from dashboard.pages import executive, customers, sales, geography, predictive_ai, reviews, decision_lab, recommendations

ROUTES = dict(zip(PAGES, [executive, customers, sales, geography, predictive_ai, reviews, decision_lab, recommendations]))
st.session_state.setdefault("nav", PAGES[0])
current = st.session_state["nav"]

MARK = _uri('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><polygon points="16,2 30,16 16,30 2,16" fill="#E0B450"/><circle cx="16" cy="16" r="7.5" fill="#22407A"/><circle cx="16" cy="16" r="7.5" fill="none" stroke="#F6F1E7" stroke-width="1"/></svg>')

with st.sidebar:
    st.markdown(f'<div class="brand">Olist<img alt="" src="{MARK}"></div><div class="brand-sub">Brazil e-commerce analytics</div>', unsafe_allow_html=True)
    for i, p in enumerate(PAGES):
        kw = dict(key=f"nav_{i}", type="primary" if p == current else "secondary", on_click=goto, args=(p,))
        try:
            st.button(p, width="stretch", **kw)
        except TypeError:
            st.button(p, use_container_width=True, **kw)
    st.markdown('<div class="side-note">Data: Brazilian E-Commerce Public Dataset by Olist, 2016–2018.<br>Historical, observational data — not a forecast.</div>', unsafe_allow_html=True)

st.markdown(theme.css(PAGES.index(current)), unsafe_allow_html=True)
missing = dl.missing_files()
if missing:
    st.error("Required analysis files are missing from the artifacts/ folder: " + ", ".join(missing))
    st.stop()
try:
    ROUTES[current].render()
except Exception as exc:  # keep the app usable and the error readable
    st.error(f"This page could not be rendered: {exc}")
    st.exception(exc)
