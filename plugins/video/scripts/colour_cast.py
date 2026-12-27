#!/usr/bin/env python3
"""Measure colour cast: mean R-G and B-G (0-255) in shadows, mids, highlights. needs numpy. usage: colour_cast.py FILE [seconds ...]"""
import subprocess, sys
import numpy as np
f, times = sys.argv[1], sys.argv[2:] or ["1", "3"]
for t in times:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-i", f, "-frames:v", "1", "-vf", "scale=360:640", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float); y = a @ [.2126, .7152, .0722]
    sat = (a.max(1) - a.min(1)) / (a.max(1) + 1)
    out = [f"{t}s sat {sat.mean():.2f} black {np.percentile(y,1):.0f} white {np.percentile(y,99):.0f}"]
    for n, lo, hi in (("shadow", 0, 33), ("mid", 33, 66), ("high", 66, 99)):
        m = (y >= np.percentile(y, lo)) & (y <= np.percentile(y, hi)) & (sat < .45); p = a[m].mean(0)
        out.append(f"{n} R-G {p[0]-p[1]:+.0f} B-G {p[2]-p[1]:+.0f}")
    print(" | ".join(out))
