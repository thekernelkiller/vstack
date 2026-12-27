# Sending, deliverability and replies

## Capacity

About 20 to 25 cold emails per inbox per day stayed out of spam in my runs. Each lead gets 4 emails, so 25 inboxes at 22 a day carry about 3,000 new leads a month. Asking for more than the inboxes can carry burns the domains.

## Domains and warm-up

- Never send from the main domain.
- Every sending domain needs SPF, MX, DMARC and exactly one DKIM record matching the key the mail host generated. Check public DNS before saying it is right.
- Warm up 2 to 3 weeks before cold volume, keep warm-up on, and ramp only with the user's OK.

## Campaigns

Touch only the campaigns and senders listed in the active company's `outreach.json`.

- One campaign per ICP. Subject and four bodies as custom variables; waits of 3, 5 and 7 days; no subject on 2 to 4.
- Stop on reply, for the whole company. Plain text, no open tracking. Include an opt-out wherever the law requires one.
- Pause at 5% bounces, and pause a lead whose copy field is empty.
- Round-robin senders, weekdays, in the prospect's business hours.
- Limits often sit in two places, the campaign and each sender. Check both. Save, re-open and confirm.
- Preview one email for a real lead before launch.

## Uploads

Before: no catch-all addresses, no duplicates, nobody excluded or already uploaded, no empty copy fields. Tell the user how many leads go to which campaign and get a yes. The first time with a new tool, send a small batch and check it. After: confirm the campaign's count rose and log the emails at once.

Never launch a campaign without the user's go-ahead. Never handle their passwords.

## Bounces

Check daily in the first weeks. When a campaign pauses, match its bounced leads to their email status before resuming. Removing leads is a deletion: confirm first.

## Replies

Early positive replies nearly all asked for the same thing: "send details". They wanted a short, clear picture before a meeting.

**The reply** (drafted in chat, sent by the user): thank them; two or three sentences on what we would do for their business, following the emails they read; mention the one-pager; ask for a 30-minute call; signature. Ask the user for anything missing instead of inventing it.

**The one-pager:** one A4 page per prospect from `templates/one-pager.html`.
1. Our name, and "Prepared for <Company>".
2. A plain headline about their outcome.
3. Two or three real things about them, then "This note sets out what we would do".
4. Who we are, with named clients.
5. What we would do, in 3 or 4 numbered cards.
6. It works with the systems they already use.
7. Up to 4 named clients close to them, no unapproved numbers.
8. The next step and a contact.

Facts about the prospect come from their site or cited press. Leave out figures that sources disagree on. Confirm it is one page, render it and look at it before sending.
