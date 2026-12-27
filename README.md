# vstack

Claude Code plugins I built for my own work, cleaned up so anyone can use them: cold outreach, AI video, and agent engineering.

They share three habits. Scripts check whatever a script can check, so the model is never trusted to grade itself. Anything that spends money or reaches another person waits for your yes. Every plugin ships with its own evals.

## Install

```
/plugin marketplace add thekernelkiller/vstack
/plugin install outreach@vstack
/plugin install video@vstack
/plugin install agent-engineering@vstack
```

## outreach

Finds the right people, researches each one, writes four short emails, and stops for your approval at every stage that matters. A batch of leads goes to several writer subagents at once, and each email is then checked by a script: invented numbers, missing sources, length, links and stock AI phrases.

| Skill | What it does |
|---|---|
| `/outreach:run` | Reads where a company stands and says what is next |
| `/outreach:onboard` | Interviews you and sets up who to target, the offer and the proof |
| `/outreach:list` | Builds and hand-reviews the lead list, then finds verified emails |
| `/outreach:write` | Pilots the copy with you, then runs writer subagents in parallel |
| `/outreach:send` | Checks domains, prepares campaigns, uploads what you approve |
| `/outreach:replies` | Drafts the reply and a one-page PDF for the prospect |
| `/outreach:review` | Measures what worked and proposes changes |

Needs `python3`. Connect your own sending tool and people search. The [playbook](plugins/outreach/playbook) has the reasoning and the numbers I measured.

## video

Short AI films with speech. I rejected 24 takes before I understood why, and 23 of them came down to how I wrote the prompt or scored the take. The causes a script can spot are now a free check that runs before you pay for a clip.

| Skill | What it does |
|---|---|
| `/video:direct` | Turns an idea into a checked script, shot list and prompts |
| `/video:generate` | Makes the clips and narration, listens to each, keeps what matches the script |
| `/video:edit` | Cuts, captions, music and layouts, on your own machine |
| `/video:review` | Finds what a viewer would notice, with the fix for each |

Needs `ffmpeg` and `python3`. Generation needs your own `GEMINI_API_KEY`. Captions need macOS. Start with [why takes fail](plugins/video/references/prompting.md).

## agent-engineering

| Skill | What it does |
|---|---|
| `/agent-engineering:agent-engineering` | Designs a new agent or audits an existing one: loop, tools, context, prompts, safety |

## Evals

Free tests, no model calls:

```bash
python3 -m unittest discover plugins/outreach/tests
python3 -m unittest discover plugins/video/tests
```

Model evals. Each case runs with and without the plugin, so you can see whether the plugin is what made the difference. These use your Claude account:

```bash
claude plugin eval plugins/outreach
```

| Plugin | What the cases test |
|---|---|
| outreach | No invented facts or sender experience, refusing a competitor, blocking unverified addresses, not calling a winner on tiny samples |
| video | Naming the cause of a failed take, writing a sendable prompt, cutting a claim with no source |
| agent-engineering | Approval before side effects, keeping a first agent simple, spotting a prompt that breaks caching |

The failure examples in the video tests are recreated from my notes, not the original prompts.

## License

[MIT](LICENSE)
