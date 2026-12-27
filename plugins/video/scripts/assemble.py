#!/usr/bin/env python3
"""Assemble a finished reel from a spec JSON: video + VO lines + music + captions -> 1080x1920 mp4.

usage: assemble.py SPEC.json      (captions need macOS: they are drawn with CoreText so every script shapes correctly)
Spec keys (paths relative to the spec file):
  video          continuous generated clip (any res, 9:16)
  out            output mp4
  duration       final length in seconds
  video_gain     volume for the clip's own (diegetic) audio
  music, music_gain, music_offset   optional
  vo: [[wav, start, end_by]]   wav is time-stretched (<=1.25x) to finish by end_by
  vo_fx          optional extra ffmpeg audio filter for the voice
  captions: [{text, start, end, y, size, color, style, font, width}]
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CAPTION = os.path.join(HERE, "caption")
W, H = 1080, 1920


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


spec_path = sys.argv[1]
root = os.path.dirname(os.path.abspath(spec_path))
S = json.load(open(spec_path))
p = lambda x: os.path.join(root, x)
D = S["duration"]
os.makedirs(p("build"), exist_ok=True)

src = p(S["video"])
# Optional pre-pass: drop time ranges (jump cuts) and silence ranges of the clip's own audio.
if S.get("cuts") or S.get("video_mute"):
    keep = "+".join(f"between(t,{a},{b})" for a, b in S.get("cuts", []))
    sel_v = f"select='not({keep})',setpts=N/FRAME_RATE/TB" if keep else "null"
    sel_a = f"aselect='not({keep})',asetpts=N/SR/TB" if keep else "anull"
    mute = ",".join(f"volume=0:enable='between(t,{a},{b})'" for a, b in S.get("video_mute", [])) or "anull"
    pre = p("build/src.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", f"[0:v]{sel_v}[v];[0:a]{mute},{sel_a}[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "12", "-c:a", "aac", "-b:a", "192k", pre], check=True)
    src = pre
inputs = ["-i", src] + (["-i", p(S["music"])] if S.get("music") else ["-f", "lavfi", "-t", str(D), "-i", "anullsrc=r=48000:cl=stereo"])
fc = [f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps=30,trim=0:{D},setpts=PTS-STARTPTS,"
      f"eq=contrast=1.04:saturation=1.08,unsharp=5:5:0.6[v0]"]
n = 2

# Optional blur boxes (output pixels) to hide text the model burned into frames: [t0, t1, x, y, w, h]
blurs = S.get("blur", [])
if blurs:
    fc[-1] = fc[-1][:-len("[v0]")] + "[vb0]"
    for i, (t0, t1, x, y, w, h) in enumerate(blurs):
        out = "v0" if i == len(blurs) - 1 else f"vb{i + 1}"
        fc.append(f"[vb{i}]split[vs{i}a][vs{i}b];[vs{i}b]crop={w}:{h}:{x}:{y},boxblur=25:3[bl{i}];"
                  f"[vs{i}a][bl{i}]overlay={x}:{y}:enable='between(t,{t0},{t1})'[{out}]")

# Captions: each rendered to PNG, looped, faded, overlaid.
if S.get("captions") and not os.path.exists(CAPTION):
    subprocess.run(["swiftc", "-O", CAPTION + ".swift", "-o", CAPTION], check=True)
last = "v0"
for i, c in enumerate(S.get("captions", [])):
    png = p(f"build/cap{i}.png")
    subprocess.run([CAPTION, png, str(c.get("width", 960)), c["text"], c.get("font", "HelveticaNeue-Medium"),
                    str(c.get("size", 52)), c.get("color", "FFFFFF"), c.get("style", "pill")], check=True)
    st, en = c["start"], c["end"]
    inputs += ["-loop", "1", "-t", str(D), "-i", png]
    f = 0.18
    fc.append(f"[{n}:v]format=rgba,fade=t=in:st={st}:d={f}:alpha=1,fade=t=out:st={en - f}:d={f}:alpha=1"
              + (f",colorchannelmixer=aa={c['opacity']}" if "opacity" in c else "") + f"[c{i}]")
    x = c.get("x", "(W-w)/2")
    fc.append(f"[{last}][c{i}]overlay=x={x}:y={c['y']}:enable='between(t,{st},{en})'[o{i}]")
    last, n = f"o{i}", n + 1
fc.append(f"[{last}]format=yuv420p[vout]")

# Voice-over: place each line, stretching only if it overruns its slot.
# With no VO (host speaks on camera), the clip's own audio keys the music ducking instead.
if not S.get("vo"):
    fc.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{D},volume={S.get('video_gain', 1.0)},asplit=2[amb][vokey]")
    fc.append("anullsrc=r=48000:cl=stereo,atrim=0:0.1[vo]")
vo_labels = []
for i, (wav, st, end_by) in enumerate(S.get("vo", [])):
    inputs += ["-i", p(wav)]
    ln = dur(p(wav))
    tempo = min(max(ln / max(end_by - st, 0.1), 1.0), 1.25)
    fc.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,atempo={tempo:.3f},adelay={int(st * 1000)}|{int(st * 1000)}[vo{i}]")
    vo_labels.append(f"[vo{i}]")
    n += 1
if vo_labels:
    fc.append(f"{''.join(vo_labels)}amix=inputs={len(vo_labels)}:normalize=0,apad,atrim=0:{D}"
              + (f",{S['vo_fx']}" if S.get("vo_fx") else "") + ",asplit=2[vo][vokey]")
    fc.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{D},volume={S.get('video_gain', 0.5)}[amb]")
mo = S.get("music_offset", 0)
fc.append(f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={mo}:{mo + D},asetpts=PTS-STARTPTS,"
          f"volume={S.get('music_gain', 0.4)},afade=t=in:d=0.2,afade=t=out:st={D - 2.5}:d=2.5[mus]")
fc.append("[mus][vokey]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[musd]")
fc.append(f"[amb][musd][vo]amix=inputs=3:normalize=0,afade=t=out:st={D - 0.6}:d=0.6,"
          f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")

cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
       "-t", str(D), "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", p(S["out"])]
subprocess.run(cmd, check=True)
print("wrote", p(S["out"]))
