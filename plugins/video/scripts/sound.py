#!/usr/bin/env python3
"""Narration and music.

usage: sound.py narrate SCRIPT.json OUT_DIR --voice NAME --style "calm, brisk" [--language English] [--notes FILE] [--tries 4]
       sound.py music OUT.mp3 PROMPT.txt
SCRIPT.json is [["id", "line"], ...]. Each line is spoken, trimmed, listened to and retried until it matches the script.
"""
import argparse, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sp = ap.add_subparsers(dest="cmd", required=True)
n = sp.add_parser("narrate"); n.add_argument("script"); n.add_argument("out"); n.add_argument("--voice", required=True); n.add_argument("--style", required=True)
n.add_argument("--language", default="English"); n.add_argument("--notes"); n.add_argument("--tries", type=int, default=4)
m = sp.add_parser("music"); m.add_argument("out"); m.add_argument("prompt")
a = ap.parse_args()
if a.cmd == "music":
    open(a.out, "wb").write(gemini.media(gemini.generate(gemini.MUSIC, [{"text": open(a.prompt, encoding="utf-8").read()}])))
    sys.exit(print("wrote", a.out))
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
os.makedirs(a.out, exist_ok=True)
notes, timing = open(a.notes, encoding="utf-8").read() if a.notes else "", {}
for key, line in json.load(open(a.script, encoding="utf-8")):
    wav, raw = f"{a.out}/{key}.wav", f"{a.out}/{key}.raw.wav"
    for t in range(1, a.tries + 1):
        if os.path.exists(wav):
            break
        voice = {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": a.voice}}}
        open(raw, "wb").write(gemini.media(gemini.generate(gemini.SPEECH, [{"text": f"[{a.style}] {line}"}], responseModalities=["AUDIO"], speechConfig=voice)))
        v = gemini.heard(raw, line, a.language, notes)
        print(key, t, v.get("match"), v.get("problem") or "", flush=True)
        if v.get("match"):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", TRIM, wav], check=True)
    if not os.path.exists(wav):
        sys.exit(f"{key}: no clean take in {a.tries}")
    timing[key] = gemini.seconds(wav)
json.dump(timing, open(f"{a.out}/timing.json", "w"), indent=1)
print("total", round(sum(timing.values()), 1), "s")
