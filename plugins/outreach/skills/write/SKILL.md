---
name: write
description: Write researched 4-email cold sequences for one company's leads - pilot and lock the style first, then batch leads to Haiku email-writer subagents that research, disqualify and write; rule-check every sequence, send failures back once, collect clean copy. Use for "write the emails", "write copy for <ICP>", "pilot the copy", "run the writer".
---

# Write the sequences

Read `${CLAUDE_PLUGIN_ROOT}/playbook/copy.md`, then the company's `CLAUDE.md`, `company.md`, `clients.md` and the ICP's section of `ICP.md`. Script: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pipeline.py" -w companies/<slug> ...`.

## Pilot (until `writer/examples/<ICP>.md` exists)

1. `batch --icp "<ICP>" --limit 1` per ICP, 8 leads in all, representative and sendable.
2. Write them with the `email-writer` agent. Show the user every sequence in full with its notes and hook.
3. Change only `company.md` (voice, entry offer), in the direction the user gives, keeping it short. Re-run the same leads and show versions side by side. Repeat until approved.
4. Save three approved sequences per ICP (lead, notes, hook, subject, four emails) to `writer/examples/<ICP>.md`. Note the lock date in the company's `CLAUDE.md`. From now the style changes only when the user asks.

## Scale

1. Once an ICP has 20+ sequences: `ngrams --icp "<ICP>"` before batching.
2. `batch --icp "<ICP>"`: about 10 sendable, unwritten leads per batch. Leads with a `Signal` come first.
3. One `email-writer` subagent per batch, several at once (`subagent_type: outreach:email-writer`, prompt: the batch file path). Never the browser or the `claude` CLI.
4. `check <batch ids>`; it writes `writer/runs/fix/<batch>.md`. Send each fix file back once. A lead failing twice is left out and reported.
5. Read a sample of each batch yourself. Many sequences sounding alike, or thin research (sales office only, group-level facts), goes to the user before upload.
6. `collect`: clean sequences to `writer/drafts.jsonl`, disqualified to `writer/disqualified.tsv`.
7. Report written, disqualified (common reasons), failed twice, thin research, per ICP; then `status`.

Do not rewrite collected sequences when the brief improves; new batches use it.
