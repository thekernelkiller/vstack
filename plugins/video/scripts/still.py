#!/usr/bin/env python3
"""Generate a reference still. usage: still.py OUT.png PROMPT.txt [--ar 9:16] [--image IMG ...]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("out"); ap.add_argument("prompt"); ap.add_argument("--ar", default="9:16"); ap.add_argument("--image", nargs="*", default=[])
a = ap.parse_args()
parts = [gemini.file_part(p) for p in a.image] + [{"text": open(a.prompt, encoding="utf-8").read()}]
open(a.out, "wb").write(gemini.media(gemini.generate(gemini.IMAGE, parts, responseModalities=["IMAGE"], imageConfig={"aspectRatio": a.ar})))
print("wrote", a.out)
