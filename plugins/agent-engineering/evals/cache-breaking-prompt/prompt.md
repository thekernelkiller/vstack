---
tags: [context, cost]
runs: 2
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---
Our Slack bot agent costs $2000 a month. The system prompt is large and we rebuild it with fresh tool descriptions and the current time on every message. Every new tool also means editing five files. What would you fix first and why?
