---
tags: [direct, prompt]
runs: 2
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---
Write the prompt for one video clip, ready to send. I have two images: a starting frame of the kitchen, and a portrait of NOOR.

NOOR says: "I burned the first one." Then OMAR says: "You burned the first four."
They speak English. Vertical. Start the prompt with a line like @duration=N in seconds, and give every action and line a timecode like [0-3s]. Reply with the prompt only.
