# The stages

The same eight stages for every company. Each has a skill, an output, and a gate you sign off before the next stage scales.

| # | Stage | Skill | Output | Gate |
|---|---|---|---|---|
| 1 | Onboard | `/outreach:onboard` | `companies/<slug>/` filled in | You approve `ICP.md`, `company.md`, `clients.md` |
| 2 | Signals | `/outreach:onboard` | The "why now" signals per ICP and how to detect each | You approve |
| 3 | Pilot list | `/outreach:list` | About 25 reviewed, verified leads per ICP | You approve a sample |
| 4 | Pilot copy | `/outreach:write` | 8 sequences, 3 approved per ICP, style locked | You approve |
| 5 | Sending setup | `/outreach:send` | Domains authenticated, inboxes warmed 2 to 3 weeks | You approve each launch |
| 6 | Scale | `list`, `write`, `send` | 2 to 3 sending days of written leads ahead | You approve every upload |
| 7 | Replies | `/outreach:replies` | A reply draft and a one-page PDF, same day | You send |
| 8 | Review | `/outreach:review` | Results by ICP, source, signal and hook in `notes.md` | You decide what changes |

`/outreach:run` reads a company's state and says which stage is next. Do not skip a gate: scaling before the copy is approved wastes the list.

## Rules that never bend

1. **Right people first, emails second.** Filter, check the company, review by hand, and only then pay to look up an email.
2. **Never send to catch-all or risky addresses.** Only the statuses in `outreach.json` → `email_status.send`.
3. **One true fact, with its source.** No fact found means a plain industry email, never an invented one.
4. **Proof is real.** Only clients in `clients.md`, only numbers marked Measured.
5. **Volume follows the inboxes.** New leads a month = inboxes × emails per inbox per day × 22 ÷ 4.
6. **Nobody is loaded twice.** Log every upload; dedupe every list against the log, the disqualified leads and the exclusions.
7. **Follow the law where the recipient is** (CAN-SPAM, GDPR, PECR and local equivalents), and honour every opt-out at once.

## Who gets emailed first

Within an ICP: leads with a live buying signal, then tier A, then tier B. When a signal changes the message as well as the order, and 100 or more leads have it, give it its own campaign.

## Rhythm

- **Daily while sending:** new replies and bounce rates. Over 5% bounces, stop and find the cause.
- **Weekly:** `/outreach:review`, then top up the priority ICPs.
