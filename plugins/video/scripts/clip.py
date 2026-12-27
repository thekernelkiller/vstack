#!/usr/bin/env python3
"""Generate or extend one clip. Costs money. Checks the prompt first and stops if the check finds anything.

usage: clip.py OUT.mp4 PROMPT.txt [--prev INTERACTION_ID] [--image IMG ...] [--video CLIP] [--res 360p] [--ar 9:16]
Writes OUT.mp4 and OUT.json (the interaction id an extension needs) and logs tokens to the ledger.
"""
import argparse, base64, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini
from lint_prompt import lint


def make(out, prompt_file, prev=None, images=(), video=None, res="360p", ar="9:16"):
    raw = open(prompt_file, encoding="utf-8").read().strip()
    found = lint(raw, len(images), bool(prev))
    if found:
        sys.exit("prompt not sent:\n" + "\n".join(f"  {f['rule']}: {f['detail']}" for f in found))
    head, text = raw.split("\n", 1)
    duration = re.sub(r"[^\d.]", "", head.split("=")[1])
    parts = []
    for kind, path in [("video", video)] * bool(video) + [("image", i) for i in images]:
        blob = gemini.file_part(path)["inline_data"]
        parts.append({"type": kind, "mime_type": blob["mime_type"], "data": blob["data"]})
    body = {"model": gemini.VIDEO, "input": parts + [{"type": "text", "text": text.strip()}],
            "response_format": {"type": "video", "aspect_ratio": ar, "resolution": res, "duration": f"{duration}s"}}
    if prev:
        body["previous_interaction_id"] = prev
    d = json.loads(gemini.request("POST", f"{gemini.BASE}/interactions", body))
    while d.get("status") not in ("completed", "failed", "cancelled", None):
        time.sleep(20)
        d = json.loads(gemini.request("GET", f"{gemini.BASE}/interactions/{d['id']}"))
    clips = [c for s in d.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "video"]
    usage = d.get("usage", {})
    with open(gemini.LEDGER, "a") as fh:
        fh.write(json.dumps({"time": time.strftime("%F %T"), "out": out, "model": gemini.VIDEO, "status": d.get("status"),
                             "input_tokens": usage.get("total_input_tokens"), "output_tokens": usage.get("total_output_tokens")}) + "\n")
    if not clips:
        sys.exit("no video: " + json.dumps(d)[:1500])
    v = clips[-1]
    data = base64.b64decode(v["data"]) if "data" in v else gemini.request(
        "GET", f"{gemini.BASE}/files/{v['uri'].rstrip('/').split('/')[-1]}:download?alt=media")
    open(out, "wb").write(data)
    json.dump({"id": d["id"], "prev": prev, "prompt": raw}, open(os.path.splitext(out)[0] + ".json", "w"), ensure_ascii=False, indent=1)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out"); ap.add_argument("prompt"); ap.add_argument("--prev"); ap.add_argument("--image", nargs="*", default=[])
    ap.add_argument("--video"); ap.add_argument("--res", default="360p"); ap.add_argument("--ar", default="9:16")
    a = ap.parse_args()
    make(a.out, a.prompt, a.prev, a.image, a.video, a.res, a.ar)
