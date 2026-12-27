---
name: onboard
description: Set up a new company in this cold-outreach project, or revise an existing company's ICPs, buying signals, offer or proof. Researches first, then interviews the user to confirm, then writes companies/<slug>/. Use for "add a new company", "onboard X", "who should we target", "add an ICP", "improve the offer", "update the case studies".
---

# Onboard a company, or revise its strategy

Read `${CLAUDE_PLUGIN_ROOT}/playbook/list.md` (ICP section) and `${CLAUDE_PLUGIN_ROOT}/playbook/copy.md` (offer section) first.

## New company

1. **Research before asking.** Ask only for the website and whatever material exists (deck, case studies, client list). Read all of it. Draft answers so the interview is "confirm or correct".
2. **Interview**, rounds of at most 4 questions, showing your draft with each:
   - **Business:** what it sells in one sentence; solutions; which clients may be named and which results are measured and approved (default: none); who signs the emails, and what that person has really seen in this market.
   - **Market:** geography, size band and its proxy, the Out list adapted from the playbook, titles and cap per company.
   - **ICPs:** propose 3 to 8 from evidence (proof, visible pain, reachable buyer, pool size), each with companies, pain, pitch, buyer, client lookalikes. The user picks and names them; names are final.
   - **Signals:** for each ICP, 2 to 4 "why now" signals and where each can be detected (a register date, hiring, new sites, announcements). Mark which are guesses.
   - **Offer:** per ICP, the pain the buyer feels weekly that the company has solved for a named client, as what we can do for them; one or two Also angles; the entry offer (the smallest first step that proves value).
   - **Setup:** sending tool, sending domains and inbox count (warm-up starts now), time zone and hours, brand colours, approval points (default: pilot list sample, pilot copy, every launch).
   Never ask for keys in chat; name the variables for `companies/<slug>/.env`.
3. **Write** `companies/<slug>/` from `${CLAUDE_PLUGIN_ROOT}/templates/workspace/`: `ICP.md`, `company.md`, `clients.md` (Measured only where approved), `outreach.json`, `CLAUDE.md` (company rules with dates), empty `leads/<ICP>.csv` with the header from `pipeline.py schema`.
4. **Shared list (optional).** If the user wants a Google Sheet, create one tab per ICP titled exactly as the ICP and put the link in `outreach.json`.
5. Show `ICP.md`, `company.md` and `clients.md` for corrections. Next step: the pilot list (`/outreach:list`).

## Revising

- New proof (a client book, a case study): check every ICP's pains against it and propose additions. Do not invent pains the company cannot deliver.
- Data shows a segment buys that the rules exclude, or the reverse (`/outreach:review`): propose the change with the numbers.
- ICP changes apply to new searches; leave good existing rows alone. Renaming an ICP renames its lead file, Sheet tab and campaign together.
- Write only after the user approves. A locked writing style does not change because the offer did; new proof reaches the writer through `clients.md`.
