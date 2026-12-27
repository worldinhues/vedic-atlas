"""Download the Sanskrit texts (GRETIL) and map layers (Natural Earth) listed in data/sources.csv.

Usage: py -I -X utf8 scripts/download_sources.py data
Files land in data/raw/ (not committed to git: GRETIL texts carry their own terms of use).
Existing files are skipped; pass --force to download again.
"""
import csv
import sys
import time
import urllib.request
from pathlib import Path

data = Path(sys.argv[1])
force = "--force" in sys.argv
UA = {"User-Agent": "Mozilla/5.0 (vedic-atlas research script)"}

with open(data / "sources.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

failed = []
for row in rows:
    dest = data / row["file"]
    if dest.exists() and not force:
        print(f"have   {row['file']}")
        continue
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(urllib.request.Request(row["url"], headers=UA), timeout=300) as r:
            body = r.read()
        dest.write_bytes(body)
        print(f"got    {row['file']}  ({len(body) / 1024:,.0f} KB)")
        time.sleep(1)  # be gentle with GRETIL
    except Exception as e:  # keep going; report at the end
        failed.append(row["file"])
        print(f"FAILED {row['file']}: {e}")

if failed:
    sys.exit(f"{len(failed)} file(s) failed: {', '.join(failed)}")
