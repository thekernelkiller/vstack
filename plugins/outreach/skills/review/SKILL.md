---
name: review
description: Measure what one company's campaigns produced and feed it back into the system - reply, positive-reply and bounce rates by ICP, lead source, buying signal, email status and hook, written into notes.md with proposed changes. Use weekly, or for "how are the campaigns doing", "what's working", "which ICP replies best".
---

# Review results

Read the company's `notes.md` (earlier reviews), `ICP.md` and `outreach.json`.

1. **Pull** from the sending tool's connector, this company's campaigns only: per campaign the leads contacted, replied, bounced; and the replied and bounced leads by email.
2. **Join** by email to `leads/<ICP>.csv` (Source, Signal, Email status, Tier, Notes) and `writer/drafts.jsonl` (hook specific or generic, the client named in email 2). Positive replies and meetings come from the lead's `Notes`; ask the user about any reply not yet classified.
3. **Count**, per ICP and then by source, signal (any vs none), email status, and hook: contacted, bounce rate, reply rate, positive reply rate, meetings. Show counts beside every rate.
4. **Judge carefully.** A difference on fewer than about 100 contacted leads per group is noise; say so instead of calling a winner.
5. **Write** a dated section into `notes.md`: the table, and what changed since the last review.
6. **Propose** at most three changes, each with its numbers: shift sourcing toward an ICP or source; tighten or widen a fit rule; promote a signal to its own campaign; drop a status that bounces; new proof to add to `clients.md`. The user decides; route approved changes to `/outreach:onboard`, `/outreach:list` or `/outreach:send`.
