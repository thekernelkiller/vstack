#!/usr/bin/env python3
"""Render HTML cards to PNG with headless Chrome. usage: cards.py CARDS.json OUT_DIR
CARDS.json: {"css": "...", "width": 1080, "height": 740, "cards": {"name": {"html": "...", "height": optional}}}"""
import json, os, subprocess, sys, tempfile
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
spec = json.load(open(sys.argv[1])); out = os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
prof = tempfile.mkdtemp()
for name, c in spec["cards"].items():
    w, h = c.get("width", spec["width"]), c.get("height", spec["height"])
    page = f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden}}{spec["css"]}</style>{c["html"]}'
    f = os.path.join(prof, name + ".html"); open(f, "w").write(page)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=5000", f"--user-data-dir={prof}/u", "--force-device-scale-factor=1",
                    f"--window-size={w},{h}", f"--screenshot={out}/{name}.png", "file://" + f], check=True, capture_output=True)
    print(name)
