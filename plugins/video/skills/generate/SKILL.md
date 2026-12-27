---
name: generate
description: Generate the clips, narration, stills and music for a planned reel with Gemini - verifies every spoken line against the script, keeps failed takes, and logs tokens. Costs money, so it states the plan and waits for a yes. Use for "generate the clips", "make the voice-over", "run the shots", "extend this clip".
---

# Generate

Needs `GEMINI_API_KEY`, `ffmpeg` and `python3`. If the key is missing, name it and stop. Model names are settings, listed at the top of `${CLAUDE_PLUGIN_ROOT}/scripts/gemini.py`.

1. **Ready?** The script is approved and every prompt prints `clean` (see `/video:direct`). If not, go back.
2. **Ask before spending.** Say how many clips, how many seconds and at most how many tries. Look up the current price on the provider's page. Wait for a yes and a ceiling.
3. **Stills.** `still.py OUT.png PROMPT.txt --image REF.png`. Show the user the starting frame before any video is made from it: every fault in it carries through.
4. **Clips.** `chain.py REEL_DIR --start FRAME.png --refs FACE.png --chains 1,2/3 --language English`, at 360p first. Each take is listened to and compared with the script. Verified clips are never made again.
5. **Narration and music.** `sound.py narrate` with a voice and style; `sound.py music`.
6. **Stopped after its tries?** Do not raise the limit. Listen to the kept `raw/sN_failK.mp4`, find the cause in `${CLAUDE_PLUGIN_ROOT}/references/prompting.md`, fix the prompt and explain the change. A near miss can be better by ear than by the checker: let the user decide.
7. **Report** clips kept, takes rejected with the reason for each, and tokens from `spend.jsonl`.

Run the scripts as `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>" ...`; each prints its usage with `--help`. Pass `--notes` a file of pronunciation rules for the language, such as `${CLAUDE_PLUGIN_ROOT}/references/marathi-hindi.md`.
