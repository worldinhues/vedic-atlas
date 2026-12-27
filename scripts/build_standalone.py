"""Build one self-contained HTML file from docs/ (page + map_data.json + geo.json).

Usage: py -I -X utf8 scripts/build_standalone.py docs docs/vedic-atlas.html
The result opens straight from disk (double-click, email attachment) with no server.
"""
import json
import sys
from pathlib import Path

web, out = Path(sys.argv[1]), Path(sys.argv[2])
html = (web / "index.html").read_text(encoding="utf-8")


def embed(name):
    # Compact JSON; escape "</" so the data can never close the <script> tag.
    data = json.loads((web / name).read_text(encoding="utf-8"))
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


LOAD = ('[D, G] = await Promise.all([getJSON("map_data.json", n => { a = n; show(); }), '
        'getJSON("geo.json", n => { b = n; show(); })]);')
if html.count(LOAD) != 1:
    sys.exit("data-loading line not found in index.html; update build_standalone.py")
html = html.replace(LOAD, "D = window.__ATLAS_DATA__; G = window.__ATLAS_GEO__;")

data_tag = ("<script>window.__ATLAS_DATA__=" + embed("map_data.json") +
            ";window.__ATLAS_GEO__=" + embed("geo.json") + ";</script>\n")
marker = "<script>"
i = html.index(marker)  # first script tag = the page's own code
html = html[:i] + data_tag + html[i:]

out.write_text(html, encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size / 1024:.0f} KB)")
