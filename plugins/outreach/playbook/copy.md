# Offer, research and copy

## The offer

Two files feed every email:
- `company.md`: what the company is; per ICP, what we can do for them, as an outcome the buyer would say ("every enquiry called back in minutes"), not a technology; the entry offer; voice; signature.
- `clients.md`: one line per real client: the problem, what was built, and a **Measured** result only if someone measured it.

Only quote numbers marked Measured. Never invent clients, numbers, case studies or the sender's own experience; the checker rejects numbers with no source. Give no example figures either, even labelled as made up and even in a note to the user: say what to measure instead. With nothing to name yet, name no one.

What did not work: technology-first copy, feature lists, listing the prospect's own projects back to them, third-person pain ("Teams like yours often...").

## Research before writing

A model that searches and writes in one pass fills gaps with plausible claims ("congrats on the new campus"). One wrong fact does more harm than a plain email. So: research, then notes with sources, then write.

1. Read the homepage, then one or two useful pages. If the site fails, try the email's domain.
2. Search only if the site is not enough, at most 3 searches.
3. Disqualify instead of writing when the company cannot be confirmed, is not one of the ICP's types, sells what we sell, or has shut. In one ICP writers disqualified about 20% this way.
4. Write one or two facts with URLs. A generic hook is fine; an invented one is not.

A good fact is specific, current and tied to a pain we solve ("18 projects across two cities"). Flattery is not a fact.

## The sequence

Four emails, each under 75 words with the greeting. Emails 2 to 4 reply in the same thread. Gaps: 3, 5, 7 days.

| # | Job | Ask |
|---|---|---|
| 1 | One real detail, the pain, what we can do | Interest only. No meeting, no link |
| 2 | A named client in their space and what we did | Offer a one-page outline |
| 3 | A different problem, suited to their role | A short call |
| 4 | Close the loop | Who handles this, or should I leave it? |

Default voice, which `company.md` can override:
- First names, plain text, one person writing to another.
- State the pain plainly, or as a question. "I've seen..." only for something the sender has really seen, listed under Sender experience in `company.md`. Never "Teams like that often...".
- "We can...", never "We build...".
- One light detail about them, not a list.
- No em or en dashes, no hype, no jargon. No sign-off; the sending tool adds it.
- Subject 2 to 4 words: company plus topic.

## Locking the style

1. Pilot 8 leads. Do not run the list until the user approves a version.
2. A light prompt with room to think beat a prompt full of rules. Templates made every model sound robotic, and each extra round of rules made it worse.
3. Save three approved sequences per ICP as examples. From then on the style changes only when the user asks.
4. With the same light brief, the examples and research first, a small fast model matched the best one.

## Fresh wording

Spam filters flag word sequences repeated across inboxes, and my first big batch copied phrases from the examples into hundreds of emails. Examples lock tone, not words: no run of five or more words from the examples, the brief or another lead. Once an ICP has 20 sequences, `pipeline.py ngrams` lists the phrases to avoid.

## At scale

Parallel `email-writer` subagents, about 10 leads each, with only Read, WebFetch, WebSearch and Write. `pipeline.py check` tests every sequence; failures go back once; a lead that fails twice is left out. Read a sample of each batch yourself.
