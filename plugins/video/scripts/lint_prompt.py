#!/usr/bin/env python3
"""Check a clip prompt for the mistakes that ruined real takes, before paying for one. Free, no API call.

usage: lint_prompt.py PROMPT.txt [--images N] [--extends] [--json]

Prompt format:
  @duration=10                      first line, seconds
  [0-1s] MAYA looks up. Nobody speaks.
  [1-7s] MAYA, brisk and amused: "Every spoken word sits in double quotes."
  [7-10s] She holds a smile. Nobody speaks.
Exit code 1 when anything is found.
"""
import argparse, json, re, sys

WORDS_PER_SECOND = 3.0   # faster than this and words are dropped or slurred
SILENT_TAIL = 2.0        # speech in the last two seconds loses its last word
SLOT = re.compile(r"\[(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)s?\](.*?)(?=\[\d+(?:\.\d+)?\s*-|\Z)", re.S)


def lint(text, images=0, extends=False):
    found = []
    add = lambda rule, detail: found.append({"rule": rule, "detail": detail})
    m = re.match(r"@duration=(\d+(?:\.\d+)?)s?\s*\n", text.lstrip())
    duration = float(m[1]) if m else None
    low, high = 3, 10 if extends else 15
    if duration is None:
        add("no-duration", "First line must be @duration=N, or the clip length is left to chance.")
    elif not low <= duration <= high:
        add("bad-duration", f"{duration:g}s is outside {low} to {high}s for this kind of clip.")

    slots = [(float(a), float(b), body) for a, b, body in SLOT.findall(text)]
    quotes = re.findall(r'"([^"]+)"', text)
    if quotes and not slots:
        add("no-timecodes", "Speech without [start-end] slots runs out of order or finishes late.")
    end_before, openings = 0.0, {}
    for a, b, body in slots:
        at = f"[{a:g}-{b:g}s]"
        if a < end_before or b <= a:
            add("slot-order", f"{at} overlaps the slot before it, or ends before it starts.")
        end_before = max(end_before, b)
        lines = re.findall(r'"([^"]+)"', body)
        if len(lines) > 1:
            add("crowded-slot", f"{at} holds {len(lines)} lines. One speaker and one line per slot.")
        if lines and re.search(r"\b(together|in unison|both say|all say)\b", re.sub(r'"[^"]*"', "", body), re.I):
            add("spoken-together", f"{at} asks people to speak together. Give each line one speaker.")
        for line in lines:
            n = len(line.split())
            if n / max(b - a, 0.1) > WORDS_PER_SECOND:
                add("too-fast", f"{at} {n} words in {b - a:g}s. Allow at least {n / WORDS_PER_SECOND:.1f}s.")
            if "..." in line or "…" in line:
                add("ellipsis", f"{at} has an ellipsis, which causes stumbles. Put the pause in the timecodes.")
            if not re.search(r"[.!?।]\s*$", line):
                add("split-sentence", f"{at} does not end a sentence. A sentence split across slots stumbles at the join.")
            first = re.sub(r"\W", "", line.split()[0]).lower() if line.split() else ""
            if first and first in openings:
                add("same-opening", f"{at} opens with the same word as {openings[first]}. The two lines can swap or repeat.")
            openings.setdefault(first, at)
            if duration and b > duration - SILENT_TAIL:
                add("no-silent-tail", f"{at} speaks into the last {SILENT_TAIL:g}s. End by {duration - SILENT_TAIL:g}s and hold in silence.")
    if duration and end_before > duration:
        add("past-the-end", f"Slots run to {end_before:g}s but the clip is {duration:g}s.")
    if images and not re.search(r"(starting frame|character reference)", text, re.I):
        add("unbound-images", "Say in words which image is the starting frame and which are character references.")
    if not re.search(r"no (subtitles|captions|on-screen text)", text, re.I):
        add("burned-in-text", 'Add "No subtitles. No on-screen text.", or the model may draw its own.')
    return found


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt"); ap.add_argument("--images", type=int, default=0)
    ap.add_argument("--extends", action="store_true"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    found = lint(open(a.prompt, encoding="utf-8").read(), a.images, a.extends)
    if a.json:
        print(json.dumps(found, ensure_ascii=False, indent=1))
    else:
        print("\n".join(f"{f['rule']}: {f['detail']}" for f in found) or "clean")
    sys.exit(bool(found))
