#!/usr/bin/env python3
"""Generate a run of talking clips and listen to each one against its script. Retries up to --tries, then stops.

usage: chain.py REEL_DIR --start FRAME.png [--refs IMG ...] [--chains 1,2/3,4] [--language English] [--notes FILE] [--res 360p] [--tries 3]

Reads REEL_DIR/prompts/s1.txt, s2.txt ... Every double-quoted string is a spoken line.
Clips in one chain extend each other and keep the same voice. A new chain restarts from the last frame of the one before.
A verified clip is marked raw/sN.ok and never regenerated. Failed takes are kept as raw/sN_failK.mp4.
"""
import argparse, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gemini

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("reel"); ap.add_argument("--start", required=True); ap.add_argument("--refs", nargs="*", default=[])
ap.add_argument("--chains", default="1"); ap.add_argument("--language", default="English"); ap.add_argument("--notes")
ap.add_argument("--res", default="360p"); ap.add_argument("--tries", type=int, default=3)
a = ap.parse_args()
start, refs = os.path.abspath(a.start), [os.path.abspath(r) for r in a.refs]
notes = open(a.notes, encoding="utf-8").read() if a.notes else ""
os.chdir(a.reel); os.makedirs("raw", exist_ok=True)


def take(i, extra, said_before):
    out, prompt = f"raw/s{i}.mp4", f"prompts/s{i}.txt"
    if os.path.exists(f"raw/s{i}.ok"):
        return
    script = " ".join(re.findall(r'"([^"]+)"', open(prompt, encoding="utf-8").read()))
    for t in range(1, a.tries + 1):
        if subprocess.run([sys.executable, f"{HERE}/clip.py", out, prompt, "--res", a.res, *extra]).returncode:
            sys.exit(f"s{i}: generation stopped, see the message above")
        v = gemini.heard(out, script, a.language, notes, said_before) if script else {"match": True, "heard": ""}
        print(f"s{i} take {t}: match={v.get('match')} heard={v.get('heard')} {v.get('problem') or ''}", flush=True)
        if v.get("match"):
            open(f"raw/s{i}.ok", "w", encoding="utf-8").write(v.get("heard", ""))
            return
        n = 1
        while os.path.exists(f"raw/s{i}_fail{n}.mp4"):
            n += 1
        os.replace(out, f"raw/s{i}_fail{n}.mp4"); os.replace(f"raw/s{i}.json", f"raw/s{i}_fail{n}.json")
    sys.exit(f"s{i}: no clean take in {a.tries}. Fix the prompt before trying again.")


seed = [start] + refs
for k, group in enumerate(a.chains.split("/")):
    prev = None
    for i in group.split(","):
        if prev:
            meta = json.load(open(f"{prev}.json"))
            take(i, ["--prev", meta["id"]] + (["--image", *refs] if refs else []), gemini.seconds(f"{prev}.mp4"))
        else:
            take(i, ["--image", *seed], 0)
        prev = f"raw/s{i}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", f"{prev}.mp4", "-frames:v", "1", "-update", "1", f"{prev}_last.png"], check=True)
    seed = [f"{prev}_last.png"] + refs
print("all clips verified")
