---
name: list
description: Build or grow one company's lead list - source people who fit its ICPs, confirm company fit, hand-review, find and verify emails through the waterfall, capture buying signals, run row checks, dedupe, and write leads into companies/<slug>/leads/<ICP>.csv. Use for "build the list", "find more leads", "add leads for <ICP>", "verify emails", "try this source".
---

# Build the list

Read `${CLAUDE_PLUGIN_ROOT}/playbook/list.md`, then the company's `CLAUDE.md`, `ICP.md`, `outreach.json`, `sources/README.md` and `notes.md`. Run the script as `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pipeline.py" -w companies/<slug> ...`.

The order never changes: **people who fit → company check → hand review → paid email lookup → row checks → list.**

1. **Plan.** Target count per ICP (from the task, or about 5 reviewed candidates per sendable lead). Pick sources: people search, `sources/` files, client lookalikes, official registers for thin ICPs. A new source gets a 10-per-ICP sample first, scored and written into `notes.md`; drop it if the sample is mostly noise. Anything that costs money: give the cost at full volume and wait for a budget.
2. **Pull and filter.** Pull with the ICP's filters. Keep every person pulled in `sources/` with kept or rejected and the reason. Apply Out rules and title rules by script. Confirm each company's size and industry; trust only name-overlapping matches. Dedupe against `leads/`, `sent/uploaded.txt`, `writer/disqualified.tsv` and the exclusions.
3. **Hand review** every remaining company by ICP, using the playbook's reject list. Fix small errors in place. Record approved and rejected counts with reasons.
4. **Signals.** For approved leads, record any buying signal from `ICP.md` that the source already shows (registration date, recent expansion, hiring) in `Signal`, with a few words and the date. Do not run separate paid research for signals unless the user asks.
5. **Emails.** Run the finders in the order the playbook gives, each one only on the previous one's misses, in the background with retries, saving as results arrive. Label `Email status` with source and grade. Never mark catch-all or valid-risky as sendable.
6. **Row checks**, then append to `leads/<ICP>.csv` (schema from `pipeline.py schema`). If the company keeps a shared Sheet, update its tab in place so the link stays, and keep it identical to the CSV; archive a tab before replacing its contents.
7. **Check and report.** Read a sample of new rows in every ICP and say how many. Run `status`. Report added per ICP, rejected and why, emails found per finder, money spent, what is still running, what was not checked. Write hit rates and costs into `notes.md`.
