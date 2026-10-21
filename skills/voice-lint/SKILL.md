---
name: voice-lint
description: >-
  Local style linter for Ali's LinkedIn drafts (posts, comments, replies, DMs,
  profile sections). Strips invisible characters and em dashes, flags stock
  buzzwords and formula sentence shapes, and scores the draft on five checks.
  Use as the last step before Ali pastes anything, or when he asks "does this
  sound generic / like AI?". Enforces personal-brand voice rules; it is not a
  detector-evasion tool.
---

# Voice Lint

Adapted from `li-human` in [avi691/linkedin-agent-skill](https://github.com/avi691/linkedin-agent-skill)
(MIT). Scripts are unchanged; `slop.json` is tuned for architecture writing.

Why this exists: `personal-brand` already says *no em dashes, no filler, no
buzzword salad*. This skill checks those rules with a script instead of by eye.

## Run it (Python 3, standard library only, nothing leaves the machine)

```bash
cd <this skill folder>
python3 humanize.py draft.txt --report            # show what would change
python3 humanize.py draft.txt -o clean.txt --report
python3 detect.py draft.txt clean.txt             # before / after score
```

## What it does

| Pass | Automatic? | Notes |
|------|-----------|-------|
| Invisible chars (zero-width, NBSP, BOM, tags) | yes | Always safe |
| Typography: em dash, curly quotes, ellipsis, bullets | yes | Matches the no-em-dash rule |
| Buzzword swaps from `slop.json` | yes, **review the report** | Revert any swap that changes a technical meaning |
| Structural tells: "not just X, it's Y", triads, "The result?", hashtag walls, "Thoughts?" | **flag only** | Rewrite by hand, keep the meaning |

## Five checks (0-100, higher = more like Ali, less like a template)

BURSTINESS (sentence length varies) · SPECIFICITY (numbers, names, concrete
detail) · SLOP DENSITY · FINGERPRINT (typography) · VOICE (contractions,
first person, no staged reveals).

Score = 60% mean + 40% weakest check. PASS = 70+ with no check under 55.

## Order of operations

1. Run `humanize.py --report`. Read the swaps; undo any that break meaning.
2. Rewrite flagged structural lines by hand.
3. Run `detect.py before after`. Fix the weakest check. Two rounds is normal;
   more than that means the draft needs a new angle, not more passes.
4. Show Ali the cleaned text **and** the score. Never the score alone.

## Rules

- Low SPECIFICITY means a real number or detail is missing. Ask Ali for it,
  or leave `[confirm before posting]`. Never invent one to raise the score.
- Do not claim the text is "undetectable" or will pass any external AI
  detector. These are local heuristics only.
- `slop.json` is Ali's to edit. If a word he really uses gets swapped, remove
  it from the file.

## Used by

`social-content-system` (Step 4), `linkedin-optimizer` (rewrites),
`linkedin-engagement` (comments, replies, DMs).
