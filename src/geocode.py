"""Add latitude/longitude for each institution's city (GeoNames, via the geonamescache package).

Writes data/processed/locations.csv. Run once: python src/geocode.py
"""
from pathlib import Path

import geonamescache
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "processed" / "r1_genai_policies_clean.csv")  # run clean.py first
gc = geonamescache.GeonamesCache(min_city_population=500)
us = [c for c in gc.get_cities().values() if c["countrycode"] == "US"]
idx = {}
for c in sorted(us, key=lambda c: -c["population"]):  # biggest match wins
    names = {c["name"].lower(), *[a.lower() for a in c.get("alternatenames", []) if a]}
    for n in names:
        idx.setdefault((n, c["admin1code"]), (c["latitude"], c["longitude"]))
ALIASES = {"saint louis": "st. louis", "saint paul": "st. paul",
           "mississippi state": "starkville",   # campus address -> nearest city
           "university park": "state college"}
rows = []
for _, r in df.iterrows():
    city = str(r["city"]).strip().lower()
    key = (ALIASES.get(city, city), r["state"])
    lat, lon = idx.get(key, (None, None))
    rows.append({"unitid": r["unitid"], "city": r["city"], "state": r["state"], "lat": lat, "lon": lon})
out = pd.DataFrame(rows)
out.to_csv(ROOT / "data" / "processed" / "locations.csv", index=False)
miss = out[out.lat.isna()]
print(f"geocoded {len(out) - len(miss)}/{len(out)}")
print(miss[["city", "state"]].drop_duplicates().to_string())
