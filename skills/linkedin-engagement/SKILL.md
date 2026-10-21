---
name: linkedin-engagement
description: >-
  Drafts Ali's LinkedIn interactions in four modes: comments on other people's
  posts, replies under his own posts, connection invites and DMs, and inbox
  triage (including recruiter messages). Use when Ali pastes a post, a comment
  thread, a message, or asks who or how to reach out. Writes text only; Ali
  posts and sends everything himself. Not for writing posts
  (social-content-system) or profile copy (linkedin-optimizer).
---

# LinkedIn Engagement

Adapted from `li-comment`, `li-reply`, `li-dm`, `li-inbox` in
[avi691/linkedin-agent-skill](https://github.com/avi691/linkedin-agent-skill) (MIT).
Voice: `personal-brand`. Facts: `ali-career-profile`. Follow `DISCUSSION-MODE.md`.

## Hard rules (all modes)

- Text only. Never log in, scrape, auto-post, auto-comment or auto-message.
  Ali pastes the input (text or screenshot) and sends the output by hand.
- Never invent a number, a mutual connection, a shared past, or having read
  something Ali has not read.
- No confidential Seddiqi / employer detail.
- Run every draft through `voice-lint` before showing it.
- Default: 2 options max, then one question.

## Mode 1 — Comment on someone's post

Pick the type from what the post actually is. Never default to praise.

| Type | When |
|------|------|
| Add a datum | You can support the claim with a real number from Ali's work |
| Missing case | Post is right but incomplete: "This holds until {condition}..." |
| Respectful disagree | Real agreement first, then the fork |
| Extend one line | Quote the best sentence, build on it |
| Real question | Post skipped the hard part; one specific question |
| Receipt | Ali has done this; what happened, two sentences |
| Correction | Factual error; brief, kind, sure |
| Reframe | Right facts, wrong frame |
| One-liner | Under 12 words, must be true or sharp |

Rules: 2-4 sentences, one idea. Never open with "Great post", "Love this",
"So true", or the author's name plus "!". No emoji opener. Never restate the
post. If the comment could sit under any post on the topic, rewrite it.

Batch: Ali can paste 5-10 posts for one round; one comment each. Don't comment
on the same 3 people every day.

Best targets for Ali: architecture / production-AI posts by Gulf tech leaders,
hiring managers, and peers. Comment early (before ~20 comments).

## Mode 2 — Replies under Ali's own post

Triage first, print the counts:

| Bucket | Gets |
|--------|------|
| OPPORTUNITY (recruiter, hiring manager, potential client) | Real answer in public + one-line open door |
| SUBSTANCE (data, disagreement, extension) | The longest replies |
| PEER (name worth being seen next to) | A reply that gives them something |
| SUPPORT ("great post", tags) | Like + 3-8 words at most |
| NOISE (pitches, bad faith) | Nothing |

Answer the actual question in the reply, not "DM me". Match their length.
To a critic: concede the true part in their words, then hold the line once.
Reply within the first hour when possible.

## Mode 3 — Connection invite and DM

Ask once, batched: who (name, role, company), the specific reason to reach
out now (their post, a launch, a talk, a mutual), and what Ali wants (a
conversation, referral, role, client). No specific reason → say so and stop.

- **Invite note:** under 200 characters, show the count. One specific
  reference + one line of who Ali is + no ask.
- **First DM** (a day after accept): 2-4 sentences, continue from the note,
  give something first, one small ask. No calendar link in message one.
- **Follow-ups:** two only. +4 days with something new (never "just
  bumping"). +10 days close the loop and stop.
- Ceiling: 20 invites/day (LinkedIn throttles above that). Quality beats volume.

## Mode 4 — Inbox triage

Print counts first, then drafts only for buckets that get replies.

| Bucket | Action |
|--------|--------|
| RECRUITER | Real role → ask what the message left out: level, comp band, on-site/hybrid, **direct hire or outsourced/contract**. Check fit with `ali-career-profile` targets. Not a fit → one polite line. |
| CLIENT LEAD | Answer the question for free; if it fits, one sentence offer. Score real gigs with `freelance-hunt`. |
| PEER | Reply this week, keep it human |
| ASK (advice, intro, "pick your brain") | Cheap and specific → do it. Otherwise decline warmly in one sentence and give the one answer anyway |
| SPAM / sequence | Archive. Name the tell: no-specifics invite, "quick question" minutes after accept, calendar link in message one, bump exactly 4 days later |

Declines are short, warm and final.

## Related

`personal-brand` (voice) · `voice-lint` (final check) · `freelance-hunt`
(score a client lead) · `cv-jd-matcher` (a recruiter role worth pursuing) ·
`content-matrix` Step 5 (weekly engage list)
