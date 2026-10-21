---
name: social-content-system
description: Produces LinkedIn posts, Instagram carousels/Reel scripts, and cross-posted derivatives from a single source idea, following Ali's personal-brand voice. Use when the user asks to write a post, turn an idea/article/experience into content, or repurpose one piece of content across platforms. For a month of headlines use content-matrix first. For graphics after a draft use social-visuals. Always load personal-brand skill first if not already active in context.
---

# Social Content Production System

Requires `personal-brand` context (voice, positioning, audience, pillars).
If that skill hasn't been applied yet in this conversation, apply it first.

Need 32 headlines / a month of angles first? Use `content-matrix`, then come
back here with one cell. Need a graphic after the draft? Use `social-visuals`.

## Discussion default

Follow repo `DISCUSSION-MODE.md`. Mentor, not a document generator.

Until Ali says draft / نفّذ / go:

- Offer **2–3** hook formulas (names + one-line angle each), then **one** question
- Do not dump the 20-formula catalog or a full post
- Do not write Instagram/Reel unless asked

## Workflow: one idea → multi-platform output

### Step 1 — Capture the source idea
Ask Ali for the raw material if not given: a technical insight, a bug fixed,
an architecture decision, a tool built, an observation. Real and specific,
not abstract. If the idea is thin ("post about AI"), ask one batched
question: what happened, to whom, what did it cost or return.

### Step 1b — Long source (article, talk, transcript, README)
Extract, don't summarize. List counts first: claims, numbers, stories,
mechanisms, mistakes, quotable lines. Fewer than 4 items = thin source; say
so. Each extract becomes one standalone post (never "as I said in my
video"), each with a different hook formula. Draft one at a time on request,
not four at once. Still max 2 posts/week (`content-matrix` Step 5).

### Step 2 — Check against brand fit
Before writing anything, verify:
- Does this match one of the 4 content pillars?
- Is every claim in it something Ali can actually back up?
- Does it avoid confidential client/employer specifics?
If any check fails, say so and ask how to adjust before drafting.

### Step 2b — Pick a hook formula
Use [references/hook-formulas.md](references/hook-formulas.md) (F1–F25).
Shortlist 2–3 different formulas that fit the pillar and the goal
(comments / saves / likes), say which one you'd ship in one sentence, and
check the formula's **Trap** before drafting.

Rules for every LinkedIn hook:
- Line 1 is a statement or a number, never a question
- Prefer a truthful number or named fact in the first 1–2 lines
- Pay off teasers within 2 lines; no clickbait or "what nobody tells you"
- Skip F6 (comment-gate) unless Ali explicitly wants a lead magnet

### Step 3 — Draft platform-native versions (not one post copy-pasted)

**LinkedIn** (primary platform for this audience):
- First-person, insight-led, one clear point per post (two ideas = two posts)
- Shape: line 1 hook alone (survives ~140-char mobile cut) → line 2 pays
  off line 1, not setup → short 1–3 line paragraphs → one line that
  reframes (the turn) → close with one specific question OR one instruction
- Fill the chosen formula skeleton; keep Ali's voice from `personal-brand`
- 150–300 words (~900–1,800 chars), short paragraphs, max 3 relevant
  hashtags at the bottom
- No links in the body; link goes in the first comment (say so to Ali)
- End with a genuine question or a stated trade-off, not "thoughts?" filler
- Present as: formula used, hook, body, gap flags

**Instagram** (secondary, visual-first):
- LinkedIn document carousel only when the idea has sequence (steps,
  framework, before/after), not one claim cut into slides: 8–12 slides,
  cover ≤6 words, one idea per slide (≤25 words), numbered, recap slide,
  one CTA. Visuals → `social-visuals`.
- Carousel: 5-8 slides, one idea per slide, slide 1 = hook, last slide =
  takeaway or soft CTA. Write slide-by-slide copy, not paragraphs.
- Reel script: hook (0-3s) → problem → build/reveal → payoff, written for
  15-30s delivery, spoken language not written language
- Caption: short, supports the visual, doesn't repeat it word-for-word

**Derivative (optional, only if asked):** 2-3 shorter variants for repost/
Threads/X — same core insight, different framing, not the same sentence
truncated.

### Step 4 — Score before presenting
For each draft, self-check:
- Would this post make sense from a random anonymous account, or does it
  clearly sound like Ali specifically? (If the former, rewrite — too generic.)
- Is the hook earning attention honestly or through exaggeration?
- Is there a single unnecessary sentence? Cut it.
- Run `voice-lint` (humanize.py --report, then detect.py). Review word
  swaps, rewrite flagged structures by hand, show Ali the text + score.

### Step 5 — Present with the gap flagged
Always show drafts with any open question flagged inline, e.g.
"[confirm this number before posting]" — never invent stats/data to
fill gaps.

### Step 6 — Optional visual
If Ali wants a graphic, carousel images, or a quote card, hand off to
`social-visuals` with this draft. Do not invent image prompts here.

## What this skill does NOT do
- Does not publish anything — output is draft text/scripts only
- Does not fabricate engagement hooks based on fake urgency or false claims
- Does not promise to beat AI detectors (`voice-lint` is a style check
  against Ali's own voice rules, nothing more)
- Does not repost the same sentence structure across platforms — every
  platform gets native-feeling content
- Does not generate a 32-cell idea grid or a 7-day calendar (`content-matrix`)
- Does not optimize the LinkedIn profile (`linkedin-optimizer`)
