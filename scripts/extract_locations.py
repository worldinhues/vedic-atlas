"""Find place names from data/gazetteer.csv in the Saṃhitās and the later Vedic texts.

Usage: py -I -X utf8 scripts/extract_locations.py <project_dir>

Reads  data/processed/verses.csv (four Saṃhitās) and data/processed/verses_later.csv
Writes to <project_dir>/outputs:
  location_mentions.csv   one row per (unit, place) with context
  locations_by_veda.csv   place x Saṃhitā counts (the four Vedas only)
  locations_by_text.csv   place x every text counts
  locations_by_book.csv   place x text x book counts
  region_by_layer.csv     mentions per chronological layer x region
  map_data.json           everything the map page needs
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

csv.field_size_limit(10 ** 8)
LETTERS = "a-zA-ZāīūṛṝḷḹṅñṭḍṇśṣṃḥḻĀĪŪṚṜḶṄÑṬḌṆŚṢṂḤ"
LEFT = rf"(?<![{LETTERS}])"
SAMHITA_ID = {"Rigveda": "RV", "Samaveda": "SV", "Atharvaveda": "AV", "Yajurveda": "MS"}
TEXT_ORDER = ["RV", "SV", "MS", "AV", "PB", "SB", "KB", "SA", "ChU", "GB", "KaU", "SvU", "AsvSS", "SSS",
              "VaitS", "AsvGS", "SGS", "JGS", "KausS", "MGS", "VGS", "ApDS", "GDS", "BDS", "VDS"]


def load_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def build_layer_lookup(chron):
    by = defaultdict(list)
    for c in chron:
        by[c["text_id"]].append(c)

    def layer_for(tid, book, hymn):
        for c in by[tid]:
            if c["book"] and c["book"] != str(book):
                continue
            if c["hymn_from"]:
                try:
                    h = int(str(hymn).split(".")[0])
                except ValueError:
                    continue
                if not (int(c["hymn_from"]) <= h <= int(c["hymn_to"])):
                    continue
            return c
        return None
    return layer_for


def main():
    root = Path(sys.argv[1])
    verses = load_csv(root / "data/processed/verses.csv")
    for v in verses:
        v["text_id"] = SAMHITA_ID[v["veda"]]
        v["genre"] = "Saṃhitā"
    later_p = root / "data/processed/verses_later.csv"
    if later_p.exists():
        verses += load_csv(later_p)
    gaz = load_csv(root / "data/gazetteer.csv")
    chron = load_csv(root / "data/chronology.csv")
    # exclusions.csv: action 'exclude' drops a match, 'indirect' keeps it flagged (e.g. a
    # derived adjective rather than the name). place_id '*' = every place in that passage;
    # a ref like 'KausS *' = the whole text.
    ex_rows = load_csv(root / "data/exclusions.csv")
    drop = [e for e in ex_rows if e.get("action", "exclude") == "exclude"]
    excl = {(e["place_id"], e["ref"]) for e in drop}
    excl_text = {(e["place_id"], e["ref"][:-2]) for e in drop if e["ref"].endswith(" *")}
    indirect = {(e["place_id"], e["ref"]): e["reason"] for e in ex_rows if e.get("action") == "indirect"}

    def excluded(pid, ref, tid):
        return any(k in excl for k in ((pid, ref), ("*", ref))) or \
            any(k in excl_text for k in ((pid, tid), ("*", tid)))
    layer_for = build_layer_lookup(chron)
    out = root / "outputs"
    out.mkdir(exist_ok=True)

    text_name = {}
    units = Counter()
    pats = [(g, re.compile(LEFT + "(?:" + g["pattern"] + ")")) for g in gaz]
    mentions = []
    for v in verses:
        text_name.setdefault(v["text_id"], v["text"])
        lay = layer_for(v["text_id"], v["book"], v["hymn"])
        if lay:
            units[(lay["rank"], lay["layer"])] += 1
        txt = v["sanskrit"].lower()
        for g, p in pats:
            if excluded(g["id"], v["ref"], v["text_id"]):
                continue
            ms = list(p.finditer(txt))
            if not ms:
                continue
            m = ms[0]
            a, b = max(0, m.start() - 50), min(len(txt), m.end() + 50)
            mentions.append({
                "veda": v["veda"], "text_id": v["text_id"], "text": v["text"], "genre": v["genre"],
                "ref": v["ref"], "book": v["book"], "hymn": v["hymn"], "verse": v["verse"],
                "layer_rank": lay["rank"] if lay else "", "layer": lay["layer"] if lay else "",
                "approx_date_bce": lay["approx_date_bce"] if lay else "",
                "place_id": g["id"], "place": g["name"], "modern": g["modern_identification"],
                "type": g["type"], "region": g["region"], "confidence": g["confidence"],
                "lat": g["lat"], "lon": g["lon"],
                "indirect": indirect.get((g["id"], v["ref"]), ""),
                "forms": ";".join(sorted({x.group(0) for x in ms})), "n_in_unit": len(ms),
                "context": ("…" if a else "") + txt[a:b] + ("…" if b < len(txt) else ""),
            })
    missing = sorted({v["text_id"] for v in verses if not layer_for(v["text_id"], v["book"], v["hymn"])})
    if missing:
        print("WARNING: no chronology layer for some units of", missing)

    def write(name, rows, fields):
        with open(out / name, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)

    write("location_mentions.csv", mentions, list(mentions[0].keys()))

    def crosstab(name, keys, keyname, subset):
        by = defaultdict(Counter)
        refs = defaultdict(lambda: defaultdict(list))
        for m in subset:
            by[m["place_id"]][m[keyname]] += 1
            refs[m["place_id"]][m[keyname]].append(m["ref"])
        rows = []
        for g in gaz:
            c = by[g["id"]]
            row = {"place": g["name"], "modern": g["modern_identification"], "type": g["type"],
                   "region": g["region"], "confidence": g["confidence"]}
            for k in keys:
                row[k] = c[k]
            row["total"] = sum(c.values())
            row["example_refs"] = " | ".join(", ".join(refs[g["id"]][k][:5]) for k in keys if refs[g["id"]][k])
            rows.append(row)
        rows.sort(key=lambda r: (r["region"], -r["total"]))
        write(name, rows, list(rows[0].keys()))

    crosstab("locations_by_veda.csv", ["Rigveda", "Samaveda", "Yajurveda", "Atharvaveda"], "veda",
             [m for m in mentions if m["genre"] == "Saṃhitā"])
    crosstab("locations_by_text.csv", [t for t in TEXT_ORDER if t in text_name], "text_id", mentions)

    bk = Counter((m["text_id"], m["book"], m["layer"], m["place"], m["region"]) for m in mentions)
    rows = [dict(text_id=k[0], book=k[1], layer=k[2], place=k[3], region=k[4], mentions=n)
            for k, n in sorted(bk.items(), key=lambda x: (TEXT_ORDER.index(x[0][0]) if x[0][0] in TEXT_ORDER else 99,
                                                          str(x[0][1]).zfill(3), x[0][3]))]
    write("locations_by_book.csv", rows, list(rows[0].keys()))

    regions = sorted({g["region"] for g in gaz if not g["region"].startswith("9")})
    rows = []
    for variant, keep in (("all places", lambda m: True),
                          ("excluding low-confidence (Sindhu, Sarasvatī, …) and indirect",
                           lambda m: m["confidence"] != "low" and not m["indirect"])):
        cnt = Counter((m["layer_rank"], m["layer"], m["region"]) for m in mentions
                      if keep(m) and not m["region"].startswith("9"))
        for (rank, layer), n in sorted(units.items(), key=lambda x: (int(x[0][0]), x[0][1])):
            row = {"variant": variant, "rank": rank, "layer": layer, "units": n}
            for r in regions:
                row[r] = cnt[(rank, layer, r)]
            row["total_mentions"] = sum(cnt[(rank, layer, r)] for r in regions)
            rows.append(row)
    write("region_by_layer.csv", rows, list(rows[0].keys()))

    # ---- map data -------------------------------------------------------------------
    layers = {}
    for c in chron:
        r = int(c["rank"])
        L = layers.setdefault(r, {"rank": r, "labels": [], "date": c["approx_date_bce"], "texts": []})
        if c["layer"] not in L["labels"]:
            L["labels"].append(c["layer"])
        if c["text_id"] not in L["texts"]:
            L["texts"].append(c["text_id"])
    for (rank, layer), n in units.items():
        layers[int(rank)].setdefault("units", 0)
        layers[int(rank)]["units"] += n
    data = {
        "places": [{k: g[k] for k in ("id", "name", "modern_identification", "type", "region",
                                      "confidence", "note")} | {"lat": float(g["lat"]) if g["lat"] else None,
                                                                "lon": float(g["lon"]) if g["lon"] else None}
                   for g in gaz],
        "layers": [layers[k] for k in sorted(layers)],
        "texts": {t: {"name": text_name[t], **next({"genre": v["genre"], "veda": v["veda"]}
                                                   for v in verses if v["text_id"] == t)} for t in text_name},
        "mentions": [[m["place_id"], int(m["layer_rank"]), m["text_id"], m["ref"], m["context"]]
                     + ([m["indirect"]] if m["indirect"] else [])
                     for m in mentions if m["layer_rank"]],
    }
    (out / "map_data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(mentions)} place mentions in {len({m['ref'] for m in mentions})} units; "
          f"{len(verses)} units in {len(text_name)} texts")


if __name__ == "__main__":
    main()
