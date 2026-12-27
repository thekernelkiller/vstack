# Prompting video models for clips people keep

Written from 24 rejected takes while making short talking films with Gemini Omni. 23 of the 24 were my prompt or my scoring, not the model. The aim is that every take is built to be the one you keep: when one fails, diagnose the prompt, do not re-roll it.

## Why takes were rejected

One take can appear under more than one cause.

| Cause | Takes | Fix | Caught by the free check |
|---|---|---|---|
| Line written formally; the actor naturally contracts it | 10 | Write every line the way it is really said | No, read it aloud |
| Line too long for its slot | 5 | Fit the line to the time first | `too-fast` |
| People asked to speak together | 3 | One speaker per line | `spoken-together` |
| "..." inside a line caused stumbles | 3 | Full stops and commas; pauses go in the timecodes | `ellipsis` |
| A short opening line after a pause was dropped | 3 | Merge a short opener into the next sentence | No |
| Short words repeated close together were doubled | 3 | Give each sentence its own slot; add "each word said once" | No |
| Two lines opening with the same word swapped | 2 | Vary the openings | `same-opening` |
| Speech ran to the end and lost its last words | 2 | End speech 2 seconds early and hold in silence | `no-silent-tail` |
| Words in a second script or language | 1 | Write them in the script the speaker would use | No |
| Safety block | 1 | Neutral wording | No |

Later work added two more: one sentence split across two slots failed 3 times out of 3 (`split-sentence`), and images attached without saying what they are leave the model to guess (`unbound-images`).

## The rules

1. **One idea per clip.** Name the single beat it has to land.
2. **Final words before generating.** Speech errors cannot be edited out; they need a new take.
3. **Fit the time.** Allow words ÷ 2.6 + 2 seconds for a first clip and words ÷ 2.2 + 3 for an extension. First clips run 3 to 15 seconds, extensions 3 to 10, 30 in total.
4. **Nobody speaks in the last 2 seconds.** End on a silent hold.
5. **Same voice, same chain.** Voices do not carry over to a new chain. Give each speaker their own chain and cut between them.
6. **Bind every image in words:** which is the starting frame, which are character references. At most two characters get references.
7. **One camera move per shot.**
8. **Direct actions, not adjectives.** Give each line a physical action, a volume and a pace, and make neighbouring lines contrast.
9. **Be exact about words, timing and binding.** Keep the place short; the model fills in the world.
10. **Say what you want.** Present tense, with a few short negatives at the end.

## Template

```text
@duration=11
Use the first image as the starting frame. Use the second image as a character reference for MAYA, not as a literal frame.

Vertical 9:16 short film, photoreal, bright overcast light, neutral white balance. A busy bus stop, traffic behind. Handheld with one slow push-in.

They speak English with accurate lip-sync. Each word is said once, in this order, and nothing else is said.

[0-1s] MAYA checks her watch. Nobody speaks.
[1-4s] MAYA throws up her hands, loud: "The bus is late again, of course."
[4-5s] ARUN arrives out of breath. Nobody speaks.
[5-9s] ARUN, fast and irritated: "They closed the whole road for a parade nobody asked for."
[9-11s] MAYA stares at him. Nobody speaks.

Audio: constant traffic. No music. No subtitles. No on-screen text.
```

For an extension, start with "Extend this video. The shot continues unbroken." Timecodes restart at 0. Mention again anyone who has been out of frame.

## Getting rid of the AI look

- It starts in the prompt. "Warm light" gives a yellow cast; "bright overcast, neutral white balance, whites truly white" does not. Measure with `colour_cast.py` on something grey.
- Deadpan, eyes off camera, off-centre framing and a messy real place read as filmed. Wide eyes, a centred pose and a spotless set read as generated.
- Repeat every visible extra's clothes in each prompt, or they change between clips.
- After two restarts from a last frame, skin turns painterly and no blur fixes it. Restart from a clean frame of an early take.
- After a cut inside a clip, check every person: extras can turn into a copy of the lead.
- Never put very small and very large subjects in one clip. Film them apart and cut.
