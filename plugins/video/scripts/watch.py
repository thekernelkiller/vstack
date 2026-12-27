#!/usr/bin/env python3
"""Listen to or review a finished clip.

usage: watch.py transcript FILE [--start S] [--end S] [--repeat N] [--language English]   what is really said, stumbles included
       watch.py review FILE                                                               a harsh editor's notes with timestamps
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("mode", choices=["transcript", "review"]); ap.add_argument("file"); ap.add_argument("--start", type=float); ap.add_argument("--end", type=float)
ap.add_argument("--repeat", type=int, default=1); ap.add_argument("--language", default="English")
a = ap.parse_args()
if a.mode == "transcript":
    part, q = gemini.sound_part(a.file, a.start, a.end), (f"Transcribe this {a.language} speech exactly as spoken, with every stumble, repeated or stray word and "
        "every speaker. One phrase per line, each prefixed with start-end in seconds to one decimal. Output only that.")
else:
    part, q = gemini.file_part(a.file), ("You are a harsh short-form video editor. Review this reel concisely with timestamps: (1) speech clarity over music, stray or "
        "gibberish speech, abrupt audio cuts; (2) visual glitches, faces, hands, seams; (3) captions against what is said, typos, overlap; "
        "(4) the single most important fix. Max 140 words.")
for _ in range(a.repeat):
    print(gemini.generate(gemini.CHECK, [part, {"text": q}])[-1]["text"].strip())
