# Olist | Brazil E-Commerce Analytics

Streamlit app (8 pages) that reads the saved analysis outputs in `artifacts/`. Nothing is retrained; no secrets, API keys or paid services are needed.

## Deploy on Streamlit Community Cloud
1. Create a GitHub repository and upload **the contents of this folder** (so `app.py` and `requirements.txt` sit at the repository root). Total size is about 3.7 MB.
2. On share.streamlit.io choose **Create app → Deploy a public app from GitHub**, pick the repository and branch, and set **Main file path** to `app.py`.
3. Under **Advanced settings** select **Python 3.12** (3.11 or 3.13 also work). Leave **Secrets** empty.
4. Deploy. The first start installs `requirements.txt` (about 1–2 minutes).

## Run locally (Windows CMD)
```bat
cd /d <folder containing app.py>
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## What is included
- `app.py`, `dashboard/` (pages, charts, theme, validations) and `.streamlit/config.toml`.
- `artifacts/`: only the 29 small result files the app reads (about 3 MB). The 164 MB raw dataset and the 13 MB development mapping are **not** needed: `source_stats.json` and `validation_order_customers.csv` are small derived copies (rebuild with `prepare_deploy_data.py` in the original project).
- `dashboard/assets/`: hero illustration, favicon and `brazil_state_polygons.json` (state outlines from IBGE public data, simplified; the map needs no internet or CDN).
- All paths are relative; there are no Windows paths, `.venv`, caches or notebooks.

## Checks performed (automated, before packaging)
| Check | Result |
|---|---|
| Data validation suite (files, populations, reconciliations, model vs saved metrics, economics) | 29 / 29 pass, also with no raw data present |
| Interaction tests with Streamlit `AppTest` (`python tests/test_app.py`): all 8 pages render, navigation, segment selector, sales month/metric/category/seller filters, map metric and state selectors, budget explorer vs recomputed values, economics simulator vs formulas (4 scenarios), save-scenario, fairness selector, 12 questions present | 8 / 8 pass on Streamlit 1.68 / Plotly 7.2 / pandas 3.0 **and** on Streamlit 1.40 / Plotly 5.24 / pandas 2.2.2 / NumPy 2.0 |
| Real Chromium run (`Playwright`) on both version sets: no page exceptions, charts present, CSV downloads from every tab with a download button open as valid CSV, map draws 27 state polygons with hover data and re-draws on all five metrics and on state change, chart hover tooltip, reduced-motion disables the page animation | 34 / 34 pass |
| Fixes confirmed in the browser | Customer Analytics metrics show full values (no ellipses); Sales monthly axis labels no longer overlap (compact `1M / 500k` ticks, auto margins) |

## Still needs your own browser check
- Firefox, Safari and phones/tablets (I only ran Chromium).
- Manrope / Instrument Serif rendering: fonts load from Google Fonts, which was blocked in my test environment (fallback fonts were used). Offline users see Helvetica/Georgia.
- The *feel* of the animations (page fade, KPI count-up, hover) on a real screen.
- Behaviour on Streamlit Cloud itself (cold start time, memory); the app loads under 1 GB of data and caches every file.
- Licence/attribution of the dataset (CC BY-NC-SA 4.0, non-commercial) before making the app public.

## Notes
- Deprecated API avoided: KPI counters use `st.iframe` on current Streamlit and fall back to `st.components.v1.html` on older versions.
- If the map file is ever missing, the Geography page falls back to a point map and says so.
