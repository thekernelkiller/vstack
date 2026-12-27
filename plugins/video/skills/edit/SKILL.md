---
name: edit
description: Assemble a finished vertical reel from clips - trims, narration, ducked music, captions in any script, split-screen and card layouts, loudness set for social. Runs locally and is free. Use for "edit the reel", "add captions", "put the clips together", "make the split-screen version".
---

# Edit

Everything here runs locally with `ffmpeg`. Captions need macOS; cards need Chrome (`CHROME` sets its path).

1. **Choose the cut.** Watch the verified clips in `raw/`. Every cut has a reason: let speech carry across it, keep one bed of background sound, and do not punch in on every cut.
2. **Write the spec** as JSON next to the clips. `assemble.py` lists every key at the top of the file. A small one:
   ```json
   {"video": "raw/s1.mp4", "out": "final.mp4", "duration": 11,
    "captions": [{"text": "The bus is late again", "start": 1, "end": 4, "y": 1450}]}
   ```
3. **Captions** match what is really said, not the script: get times from `watch.py transcript` (a small paid call) or by ear. One phrase at a time, clear of the bottom fifth where the app draws its buttons.
4. **Other layouts:** `split_screen.py` puts a panel above a talking host; `cards.py` turns HTML into panels.
5. **Build** with `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/assemble.py" spec.json`.
6. **Look at it.** Pull a frame from each shot and each caption with `ffmpeg` and open them. Check hands, faces, spelling, and text inside the frame. Then hand over to `/video:review`.
