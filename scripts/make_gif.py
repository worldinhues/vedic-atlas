"""Record docs/atlas.gif: one frame per layer, captured with headless Microsoft Edge.

Usage: py -I -X utf8 scripts/make_gif.py docs docs/atlas.gif
Needs Microsoft Edge (or Chrome: set BROWSER) and Pillow (py -m pip install pillow).
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

site, out = Path(sys.argv[1]), Path(sys.argv[2])
here = Path(__file__).parent
BROWSER = os.environ.get("BROWSER") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
LAYERS = 12
WIN = (1280, 1100)          # browser window
CROP = (40, 290, 1240, 1085)  # map + side panel, below the page heading
WIDTH = 900                 # GIF width in pixels

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    page = tmp / "atlas.html"  # single-file build: file:// pages cannot fetch the JSON files
    subprocess.run([sys.executable, "-I", "-X", "utf8", str(here / "build_standalone.py"), str(site), str(page)], check=True)
    frames = []
    for layer in range(1, LAYERS + 1):
        png = tmp / f"layer{layer:02d}.png"
        subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--user-data-dir={tmp / 'profile'}", f"--window-size={WIN[0]},{WIN[1]}",
                        "--virtual-time-budget=6000", f"--screenshot={png}",
                        page.as_uri() + f"#layer={layer}"],
                       check=True, capture_output=True)
        im = Image.open(png).convert("RGB").crop(CROP)
        im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
        frames.append(im.convert("P", palette=Image.ADAPTIVE, colors=128))
        print(f"layer {layer} captured")

durations = [1400] * (LAYERS - 1) + [3500]  # pause on the last layer before looping
frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)
print(f"wrote {out} ({out.stat().st_size / 1024:,.0f} KB)")
