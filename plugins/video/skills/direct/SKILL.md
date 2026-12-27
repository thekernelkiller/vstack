---
name: direct
description: Turn an idea or script into a shot plan and clip prompts that work first time - one idea per reel, checked facts, spoken lines fitted to time, timecoded prompts, and a free check before anything is paid for. Use for "plan a reel", "write the video prompts", "turn this script into a video", "why does this prompt keep failing".
---

# Direct the reel

Read `${CLAUDE_PLUGIN_ROOT}/references/prompting.md` first. Work in one folder per reel: `script.md`, `facts.md`, `prompts/s1.txt` and so on.

1. **One idea.** Write in one sentence what the viewer should remember. Cut anything that does not serve it. Every action on screen moves the story or explains the subject.
2. **Facts.** Put every factual claim into `facts.md` with a status (verified, or a character's opinion) and a source link. A claim you cannot source leaves the script. Tell the user which ones left.
3. **Script.** Write lines the way people really say them. Read each aloud. Vary how neighbouring lines open.
4. **Shots.** Split the script into clips, one beat each, and group them into chains by speaker. Show the user the script and the shot list, with the expected number of paid clips, and get a yes.
5. **Prompts.** One file per clip, in the reference's template. For every line give an action, a volume and a pace.
6. **Check** each file, and fix the prompt until it prints `clean`:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lint_prompt.py" prompts/s1.txt --images 2` (add `--extends` for a clip that extends another).
   The check cannot hear. Look yourself for formal wording, a very short opening line, and short words repeated close together.

When asked why a prompt or take failed: name the cause from the reference's table, quote the part of the prompt responsible, and give the corrected prompt. Do not suggest generating again unchanged.

Real people need their own consent before you use their face or voice. Do not put words in the mouth of a real public figure.
