# The list: ICP, sourcing, review, emails

The numbers here come from two of my own runs: about 4,000 leads written for mid-market companies, and a pilot for small investment firms. Use them as starting points. Write what you measure into the company's `notes.md`, which overrides this file.

**List quality decides everything.** No copy rescues a bad list.

## ICP

`ICP.md` holds who we sell to, what we sell, In and Out rules, who to contact, one section per ICP, buying signals and scoring. ICP titles are used letter for letter as lead files and campaign names.

Choose ICPs by, in order: where the proof is; where the pain is operational and visible; where the buyer is reachable (owner-led and professionally managed firms reply, giants and tiny firms mostly do not); where the pool is big enough (get a people-search count first).

- **Size band follows the proof.** Staff count is the proxy, since revenue is rarely public.
- **Always out:** companies that build what we sell; government bodies and regulators; firms outside the geography; existing clients and anyone already contacted; titles that cannot buy.
- **Do not exclude a segment on instinct.** One I had ruled out turned out to buy.
- **Cap contacts per company:** 4 at mid-market in different roles, 2 at firms under 30 people.
- **Who signs:** founder, MD or CEO first, then COO, CIO, CTO, then the head who owns the pain.

## Sources

Score a new source on 10 contacts per ICP before using it: right title and right company, both. In my test of 80 contacts per source, the best people search got both right 31% of the time and a 195,000-row scraped dump 9%. Large dumps were not worth mining.

**Official registers** are the best source for regulated sectors: near-complete, and "registered in the last N years" is a ready-made signal. Treat them as lists of firms and then find the decision-maker. Do not bulk-email the published compliance contact. If a register blocks scripts, ask the user for a download; do not work around the block.

About 1 in 5 hand-reviewed candidates becomes a sendable lead. Keep everyone you pull in `sources/`, kept or rejected, with the reason: rejected rows come back when the rules change.

## Company check

Confirm each company's size, industry and type. Trust a match only when the returned name overlaps the source name. About half of people-search companies failed this check.

## Hand review, before anything paid

Paying to find emails for unreviewed contacts was the costliest mistake. Hand review kept about 40% of rows that had passed every automated filter. It rejects: people who changed jobs; the wrong industry; state-owned firms; tiny single units; startups that build in-house; foreign firms with a local name; a company name in the person field; titles that cannot buy; firms nobody can confirm. Fix small errors in place rather than dropping a good lead.

## Emails: finders in order

Run each finder only on the previous one's misses: free first, then paid per hit. Label every result with its source and grade, and map the grades you trust to `email_status.send` in `outreach.json`. In my runs the free finder returned a valid address for 44 to 49% of approved contacts. A paid one found about 20% of what was left. Several others returned other people's emails, so check a sample from any new finder. Never send a guessed pattern unverified.

**The catch-all rule.** Catch-all addresses bounced at about 18%, against 1.5% for verified ones. In one first week they were 31 of the first 36 bounces and paused half the campaigns. Never write for, export or upload them. The batch and export steps in `pipeline.py` both check.

## Row checks before a lead is added

1. The email domain matches the company website. When unsure, leave it out.
2. The email looks like the person's name; no role addresses.
3. The company is under its cap and nobody is repeated.

Then dedupe against the list, the upload log, the disqualified log and the exclusions.
