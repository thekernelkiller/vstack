---
name: replies
description: Find and answer replies to cold outreach for one company - check the sending inbox for new replies, recommend the next action, draft a short reply in chat and build a one-page PDF tailored to the prospect. Use when the user pastes a reply ("they asked for details", "make a one-pager"), or asks "any new replies?".
---

# Answer replies

Read the Replies section of `${CLAUDE_PLUGIN_ROOT}/playbook/sending.md`, then the company's `company.md`, `clients.md`, and the prospect's ICP section in `ICP.md`.

1. **Find replies** (when asked to check): read new replies in this company's campaigns through the sending tool's connector. Sort them: positive, question, not now, not interested, wrong person (note the referral), out of office, unsubscribe. List them with the next action for each. Positive ones first; speed matters.
2. **For each positive reply:** find the lead's row and the sequence we sent (`writer/drafts.jsonl`) so the reply follows on from what they read. Research the prospect briefly.
3. **One-pager:** copy `${CLAUDE_PLUGIN_ROOT}/templates/one-pager.html` to `companies/<slug>/replies/<company-slug>/one-pager.html` and fill it per the playbook, with the brand colours from `company.md` and proof only from `clients.md`. Export to `<Us> x <Them>.pdf` with headless Chrome (`--headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=5000 --print-to-pdf=...`). Confirm one page; render a PNG into `scratch/` and look at it. Send the PDF to the user.
4. **Reply in chat**: to the person who replied, short, answering exactly what they asked, naming the attachments, asking for a 30-minute call, with the signature. Say which inbox to send from (the one the thread came from) and anything the user must add.
5. Write the outcome (positive reply, meeting booked) into the lead's `Notes` so `/outreach:review` can count it.

Never send the reply yourself.
