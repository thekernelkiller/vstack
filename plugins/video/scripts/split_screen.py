#!/usr/bin/env python3
"""Compose the split-screen format: timed top panel above a talking host. Captions/music are added after by assemble.py.

usage: split_screen.py SPEC.json
Spec (paths relative to the spec file):
  out            output mp4
  host: [{"src", "start", "end"}]   speech pieces, concatenated in order
  crop_y         y offset of the host crop inside a 1080x1920 frame
  top_h          top panel height (host fills the rest)
  top: [{"src", "dur", "kind": "card"|"clip"|"scroll", "y0", "y1"}]   played in order; total should equal host length
"""
import json, os, subprocess, sys

W, H, FPS = 1080, 1920, 30
spec_path = sys.argv[1]
root = os.path.dirname(os.path.abspath(spec_path))
S = json.load(open(spec_path))
p = lambda x: os.path.join(root, x)
TOP, BOT = S.get("top_h", 740), H - S.get("top_h", 740)
build = p("build"); os.makedirs(build, exist_ok=True)


def run(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


# Host: concat trimmed speech pieces, crop to the lower panel.
inp, parts = [], []
for i, h in enumerate(S["host"]):
    inp += ["-i", p(h["src"])]
    a, b = h["start"], h["end"]
    parts.append(f"[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}:flags=lanczos,crop={W}:{BOT}:0:{S.get('crop_y', 400)}[v{i}];"
                 f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse,aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
n = len(S["host"])
concat = "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
host = f"{build}/host.mp4"
run(*inp, "-filter_complex", ";".join(parts) + ";" + concat, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "14", "-c:a", "aac", "-b:a", "192k", host)
length = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", host]))

# Top panel: each item rendered to a clip, then concatenated.
segs = []
for i, t in enumerate(S["top"]):
    out = f"{build}/top{i}.mp4"; d = t["dur"]; frames = int(round(d * FPS)); src = p(t["src"]); k = t.get("kind", "card")
    if k == "clip":
        vf = f"scale={W}:{TOP}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{TOP},fps={FPS},setsar=1"
        run("-ss", str(t.get("ss", 0)), "-i", src, "-t", str(d), "-an", "-vf", vf, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out)
    elif k == "scroll":
        y0, y1 = t["y0"], t["y1"]
        vf = (f"crop={W}:{TOP}:0:'{y0}+({y1}-{y0})*min(1\\,(1-pow(1-min(1\\,t/{t.get('move', d)})\\,3)))',fps={FPS},setsar=1")
        run("-loop", "1", "-t", str(d), "-i", src, "-vf", vf, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out)
    else:
        vf = (f"scale={W * 2}:-1:flags=lanczos,zoompan=z='min(1+0.00045*on,1.06)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s={W}x{TOP}:fps={FPS},setsar=1")
        run("-i", src, "-vf", vf, "-frames:v", str(frames), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out)
    segs.append(out)
lst = f"{build}/top.txt"
open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
top = f"{build}/top.mp4"
run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", top)

# Stack.
run("-i", top, "-i", host, "-filter_complex",
    f"[0:v]tpad=stop_mode=clone:stop_duration=5,trim=0:{length},setpts=PTS-STARTPTS[t];[1:v]setpts=PTS-STARTPTS[h];[t][h]vstack=2[v]",
    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", p(S["out"]))
print("split:", p(S["out"]), round(length, 2), "s")
