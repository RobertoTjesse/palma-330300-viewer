"""Classify the OSM barri polygons into Palma's official districts (IBESTAT).

- Geometric classification: each barri is put in the district whose polygon
  contains its representative point (data/districts.json = the 5 districts).
- Name classification: an OSM barri whose name matches an official barri
  (data/barris_cataleg.json, IBESTAT CL_BARRIOS_ES53) exactly (normalised)
  gets `official_name` and `barri_code`.

Writes back data/barris.json (backup kept as data/barris.osm.json).
"""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    for a in ("es ", "el ", "la ", "sa ", "so ", "ses ", "son ", "can ", "ca'n ", "s'"):
        if s.startswith(a):
            s = s[len(a):]
    for ch in ("·", ".", "-", "  "):
        s = s.replace(ch, " ")
    return " ".join(s.split())


# district name keyword -> IBESTAT district code
KEY2CODE = {"centre": "07040_D01_CENTRE", "ponent": "07040_D02_PONENT",
            "nord": "07040_D03_NORD", "llevant": "07040_D04_LLEVANT",
            "platja": "07040_D05_PLATJA_PALMA"}


def main() -> None:
    bpath = DATA / "barris.json"
    orig = json.loads(bpath.read_text())
    if not (DATA / "barris.osm.json").exists():
        (DATA / "barris.osm.json").write_text(json.dumps(orig))

    cat = json.loads((DATA / "barris_cataleg.json").read_text())
    cat_dist = {d["code"]: d["name_ca"] for d in cat["districts"]}
    catalog_by_norm = {norm(b["name_ca"]): b for b in cat["barris"]}

    barris_g = gpd.read_file(bpath)
    district_g = gpd.read_file(DATA / "districts.json")
    district_g["dcode"] = district_g["name"].apply(
        lambda n: next((KEY2CODE[k] for k in KEY2CODE if k in n.lower()), None))

    pts = gpd.GeoDataFrame(geometry=barris_g.representative_point(), crs=barris_g.crs)
    joined = gpd.sjoin(pts, district_g[["dcode", "geometry"]], how="left", predicate="within")
    joined = joined[~joined.index.duplicated(keep="first")]
    dcode_by_idx = joined["dcode"]

    n_dist = n_off = 0
    for i, feat in enumerate(orig["features"]):
        p = feat["properties"]
        dc = dcode_by_idx.get(i)
        if isinstance(dc, str) and dc in cat_dist:
            p["district_code"] = dc
            p["district"] = cat_dist[dc]
            n_dist += 1
        else:
            p["district_code"] = None
            p["district"] = None
        m = catalog_by_norm.get(norm(p.get("name")))
        if m:
            p["official_name"] = m["name_ca"]
            p["barri_code"] = m["code"]
            n_off += 1
        else:
            p["official_name"] = None
            p["barri_code"] = None

    bpath.write_text(json.dumps(orig, ensure_ascii=False))
    print(f"barris: {len(orig['features'])}  district-classified: {n_dist}  official-name-matched: {n_off}")
    from collections import Counter
    print("by district:", Counter(f["properties"]["district"] for f in orig["features"]))
    print("official matches:", [f["properties"]["official_name"] for f in orig["features"]
                                if f["properties"]["official_name"]])


if __name__ == "__main__":
    main()
