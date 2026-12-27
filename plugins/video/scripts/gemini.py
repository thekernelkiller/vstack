"""The one place this plugin reads its settings and talks to the Gemini API. Standard library only.

GEMINI_API_KEY        required
VSTACK_VIDEO_MODEL    video generation          (default gemini-omni-1.1-flash)
VSTACK_IMAGE_MODEL    reference stills          (default gemini-3.1-flash-image)
VSTACK_SPEECH_MODEL   narration                 (default gemini-3.8-flash-tts)
VSTACK_MUSIC_MODEL    music                     (default lyria-3.5)
VSTACK_CHECK_MODEL    listening and reviewing   (default gemini-3.8-flash)
VSTACK_LEDGER         token log, one JSON line per paid video call (default ./spend.jsonl)
"""
import base64, json, mimetypes, os, subprocess, sys, tempfile, time, urllib.error, urllib.request

BASE = "https://generativelanguage.googleapis.com/v1beta"
VIDEO = os.environ.get("VSTACK_VIDEO_MODEL", "gemini-omni-1.1-flash")
IMAGE = os.environ.get("VSTACK_IMAGE_MODEL", "gemini-3.1-flash-image")
SPEECH = os.environ.get("VSTACK_SPEECH_MODEL", "gemini-3.8-flash-tts")
MUSIC = os.environ.get("VSTACK_MUSIC_MODEL", "lyria-3.5")
CHECK = os.environ.get("VSTACK_CHECK_MODEL", "gemini-3.8-flash")
LEDGER = os.environ.get("VSTACK_LEDGER", "spend.jsonl")


def request(method, url, body=None, timeout=900):
    """Raw bytes back. Waits and retries on rate limits and server errors; exits on anything else."""
    key = os.environ.get("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY is not set")
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None,
                                 {"Content-Type": "application/json", "x-goog-api-key": key}, method=method)
    for attempt in range(8):
        try:
            return urllib.request.urlopen(req, timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 503):
                sys.exit(f"HTTP {e.code}: {e.read().decode()[:2000]}")
            time.sleep(15 * (attempt + 1))
    sys.exit("gave up after repeated 429/5xx")


def generate(model, parts, **config):
    """One generateContent call. Returns the response parts."""
    body = {"contents": [{"parts": parts}], **({"generationConfig": config} if config else {})}
    d = json.loads(request("POST", f"{BASE}/models/{model}:generateContent", body))
    candidate = (d.get("candidates") or [{}])[0]
    if "content" not in candidate:
        sys.exit("blocked or empty: " + json.dumps(d)[:800])
    return candidate["content"]["parts"]


def media(parts):
    for p in parts:
        if "inlineData" in p:
            return base64.b64decode(p["inlineData"]["data"])
    sys.exit("no media in response: " + json.dumps(parts)[:600])


def file_part(path):
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    return {"inline_data": {"mime_type": mime, "data": base64.b64encode(open(path, "rb").read()).decode()}}


def sound_part(path, start=None, end=None):
    """Only the sound of a clip, small and mono, so a check costs far less than sending video."""
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.wav")
        cut = (["-ss", str(start)] if start is not None else []) + (["-to", str(end)] if end is not None else [])
        subprocess.run(["ffmpeg", "-v", "error", "-y", *cut, "-i", path, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
        return {"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(open(wav, "rb").read()).decode()}}


def heard(path, script, language, notes="", start=None):
    """Compare what is actually spoken with the script. Returns {heard, match, problem}."""
    q = (f'Expected {language} line: "{script}"\nListen carefully. Return ONLY JSON: {{"heard": "verbatim transcript, in the '
         'same script as the expected line", "match": true/false, "problem": "..."}. match=true only if every sentence is spoken '
         "with the same words, clearly, with nothing invented, repeated or dropped. A stray word at the start or a final word cut "
         "off is a failure, and so is an accent that does not fit the language. Ignore digits against number words, spelling "
         "variants and natural contractions. " + notes)
    return json.loads(generate(CHECK, [sound_part(path, start), {"text": q}], responseMimeType="application/json")[-1]["text"])


def seconds(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))
