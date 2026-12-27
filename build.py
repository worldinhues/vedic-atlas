"""Rebuild everything from the sources, in order.

    py -I -X utf8 build.py          # download missing texts, re-extract, rebuild the site
    py -I -X utf8 build.py --gif    # ...and re-record docs/atlas.gif (needs Edge/Chrome + Pillow)

Edit data/gazetteer.csv, data/exclusions.csv or data/chronology.csv, then run this.
"""
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
py = [sys.executable, "-I", "-X", "utf8"]


def run(script, *args):
    print(f"\n== {script} {' '.join(args)}")
    subprocess.run(py + [str(root / "scripts" / script), *args], check=True, cwd=root)


run("download_sources.py", "data")
run("parse_texts.py", "data/raw", "data/processed/verses.csv")
run("parse_later.py", "data/raw/later", "data/processed/verses_later.csv")
run("extract_locations.py", ".")
shutil.copy(root / "outputs" / "map_data.json", root / "docs" / "map_data.json")
run("build_geo.py", "data/raw/geo", "docs/geo.json")
run("build_standalone.py", "docs", "docs/vedic-atlas.html")
if "--gif" in sys.argv:
    run("make_gif.py", "docs", "docs/atlas.gif")
print("\nDone. Preview: py -I -m http.server 8765 --directory docs  ->  http://localhost:8765")
