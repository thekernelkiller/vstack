---
name: review
description: Review a clip or finished reel before it is published - speech against script, stumbles, faces and hands, captions, facts, colour cast - and turn each fault into a fix. Use for "review this reel", "is this take usable", "check the video", "what's wrong with this clip".
---

# Review

Judge what is on the screen, not the prompt.

1. **Speech.** `watch.py transcript FILE --repeat 2` and compare with the script word by word. Look at the first and last word first: those go missing most. (Small paid call; needs `GEMINI_API_KEY`.)
2. **Picture.** Pull a frame every second with `ffmpeg` and open them. Look for hands, teeth, faces that drift, clothes that change, a second copy of the lead, invented text.
3. **Captions.** They match what is said, are spelled correctly, and stay on screen long enough to read.
4. **Facts.** Every claim said or shown is in `facts.md` as verified. One that is not blocks publishing.
5. **Colour.** `colour_cast.py FILE 2 5 8` for a yellow or green cast.
6. **Second opinion.** `watch.py review FILE` for an outside editor's notes. Check each note against the frames; it is sometimes wrong.

Give a verdict (publish, fix in the edit, or retake), then the faults in order of how much a viewer would mind, each with a time, its cause and its fix. Wrong words always mean a retake. A visual fault under two seconds can often be covered by a cutaway.

Remind the user to label AI-generated video where the platform asks for it. Never publish: the user does that.
