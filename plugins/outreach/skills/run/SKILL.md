---
name: run
description: Orchestrate cold outreach for one company in this project - read its state, say what is ready, blocked and next, and route the work to the right stage, thread or session. Use for "run outreach for <company>", "what's next", "status", "ramp up", "add more leads and write them".
---

# Run a company's outreach

1. **Company.** Pick the company the user named (`companies/<slug>/`); ask if unclear. Read its `CLAUDE.md`, `outreach.json`, `ICP.md`, `company.md`, `notes.md`. No folder yet: run `/outreach:onboard`.
2. **State.** `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pipeline.py" -w companies/<slug> status` gives leads, sendable, written and uploaded per ICP. Add the live picture from the sending tool's connector for this company's campaigns only: status, leads contacted, replies, bounce rate, sender limits.
3. **Report** in a few lines: what is ready, what is blocked, the next stage by `${CLAUDE_PLUGIN_ROOT}/playbook/stages.md`, and the one decision you need from the user.
4. **Route** the next stage to its skill. Long work (a list run, a writing wave) goes to its own thread or session with a brief: company folder, skill, concrete task with counts and ICPs, "report counts per ICP, what was checked and what was not". Reuse the same list-builder and writer thread for the same company rather than starting new ones. Check what a thread reports (files, `status`) before telling the user it is done.
5. **Keep the queue full.** New leads needed a month ≈ inboxes × per-inbox × 22 ÷ 4 (`outreach.json` → `sending`). When written-but-not-uploaded drops below 2 to 3 sending days, ask for more leads in the priority ICPs and the next writer batches.

Keep sending decisions, replies and anything needing sign-off with the user here.
