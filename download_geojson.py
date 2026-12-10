"""Optional one-off helper: downloads Brazil state boundaries to dashboard/assets/brazil_states.geojson.
Sources: IBGE malhas API (public Brazilian government data) with an open GeoJSON mirror as fallback."""
from dashboard import data_loader as dl
gj, msg = dl.brazil_geojson()
print("OK:" if gj else "FAILED:", msg)
