"""Cut Natural Earth layers down to the Indian subcontinent for the map page.

Usage: py -I -X utf8 scripts/build_geo.py <geo_raw_dir> <out_json>
Output: {"bbox":[w,s,e,n], "land":[ring...], "lakes":[ring...], "borders":[line...],
         "rivers":[{"n":name,"r":scalerank,"c":[line...]}]}   (coordinates as [lon,lat])
"""
import json
import sys
from pathlib import Path

W, S, E, N = 58.0, 5.0, 98.0, 40.0
M = 3.0  # margin so shapes run off the edge cleanly


def inside(p):
    return W - M <= p[0] <= E + M and S - M <= p[1] <= N + M


def thin(pts, tol=0.04):
    out = [pts[0]]
    for p in pts[1:-1]:
        if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) >= tol:
            out.append(p)
    out.append(pts[-1])
    return [[round(x, 2), round(y, 2)] for x, y in out]


def lines(geom):
    t, c = geom["type"], geom["coordinates"]
    if t == "LineString":
        return [c]
    if t == "MultiLineString":
        return c
    if t == "Polygon":
        return c
    if t == "MultiPolygon":
        return [r for poly in c for r in poly]
    return []


def clip_line(pts):
    """Split a line into the runs that are inside the box."""
    runs, cur = [], []
    for p in pts:
        if inside(p):
            cur.append(p)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return [r for r in runs if len(r) > 1]


def main():
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    load = lambda n: json.loads((raw / n).read_text(encoding="utf-8"))
    res = {"bbox": [W, S, E, N], "land": [], "lakes": [], "borders": [], "rivers": []}
    for f in load("ne_50m_land.geojson")["features"]:
        for ring in lines(f["geometry"]):
            if any(inside(p) for p in ring) and len(ring) > 8:
                res["land"].append(thin(ring, 0.03))
    for f in load("ne_50m_lakes.geojson")["features"]:
        for ring in lines(f["geometry"]):
            if all(inside(p) for p in ring):
                res["lakes"].append(thin(ring, 0.03))
    for f in load("ne_50m_admin_0_boundary_lines_land.geojson")["features"]:
        for ln in lines(f["geometry"]):
            res["borders"] += [thin(r, 0.05) for r in clip_line(ln)]
    for f in load("ne_10m_rivers_lake_centerlines.geojson")["features"]:
        pr = f["properties"]
        runs = [thin(r, 0.03) for ln in lines(f["geometry"]) for r in clip_line(ln)]
        if runs:
            res["rivers"].append({"n": pr.get("name") or "", "r": pr.get("scalerank", 9), "c": runs})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, separators=(",", ":")), encoding="utf-8")
    print(len(res["land"]), "land rings;", len(res["rivers"]), "rivers;", out.stat().st_size, "bytes")
    print(sorted({r["n"] for r in res["rivers"]}))


if __name__ == "__main__":
    main()
