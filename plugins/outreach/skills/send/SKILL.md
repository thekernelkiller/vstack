---
name: send
description: Set up and run sending for one company in the sending tool - check domains and DNS, plan volume and ramp, configure one campaign per ICP, export and upload written leads, log uploads, change sender limits, watch bounces. Use for "set up the campaigns", "upload the leads", "launch", "raise the limits", "bounce rate is high".
---

# Send

Read `${CLAUDE_PLUGIN_ROOT}/playbook/sending.md` and the catch-all rule in `${CLAUDE_PLUGIN_ROOT}/playbook/list.md`, then the company's `CLAUDE.md` and `outreach.json`. Use the connector for the tool named in `outreach.json`. **Touch only the campaigns and senders listed in this company's `outreach.json`.**

## Setup (once per company)

1. **Domains:** check SPF, MX, DMARC and exactly one DKIM per sending domain with `dig` (registrar nameservers and public DNS). Report what is wrong; the user changes DNS.
2. **Volume:** inboxes × per-inbox × 22 ÷ 4 = new leads a month. Write it into `outreach.json`. New inboxes: warm-up 2 to 3 weeks, then ramp with the user's OK.
3. **Campaigns:** one per ICP, named as in `outreach.json`, with the playbook's sequence, waits and settings. Add this company's senders, save, re-read to confirm. Preview one email with a real lead.
4. Do not start a campaign. Show the settings and ask for the go-ahead on each launch.

## Each upload

1. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pipeline.py" -w companies/<slug> export --icp "<ICP>"`. Check the CSV: no catch-all or valid-risky, no duplicates, nobody excluded or already uploaded, no empty copy fields.
2. Tell the user how many leads go to which campaign; get a yes.
3. Upload through the connector with the subject and four emails as the campaign's custom variables, skipping anyone already in the workspace. Until connector uploads are proven, send a small batch first and preview one lead.
4. Confirm the campaign's lead count rose, then `mark-uploaded <csv>` at once.

## Watching

- Bounce rate per campaign daily in the first weeks. A pause: pull its bounced leads, match them to `Email status`, report the cause with numbers before suggesting a fix.
- Changing sender limits, pausing, or removing leads: confirm first. Remove only uncontacted leads unless told otherwise.
