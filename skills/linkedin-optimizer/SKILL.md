---
name: linkedin-optimizer
description: >-
  Optimizes LinkedIn for recruiter and client discoverability — Headline, About,
  Experience, Skills, Featured — plus a light visibility plan and freelance
  consulting CTA. Use when the user asks to improve LinkedIn profile, branding,
  recruiter search visibility, Open to Work / Services positioning, or inbound
  freelance discovery.
---

# LinkedIn Optimizer

Follow repo `DISCUSSION-MODE.md`. Until Ali asks to rewrite: score table
([references/profile-rubric.md](references/profile-rubric.md)), two Headline
options, one question. Do not emit a full About + Experience
pack or a content calendar unsolicited.

## Goal

Improve **recruiter and client discoverability** for:

- AI Engineering
- Solutions / Software Architecture
- Backend Engineering
- Technical Leadership
- **Jobs + clients inbound** (FT/PT recruiters and consulting — CTA matches `target-profile.md`)

Optimize for reputation and relevance — not vanity likes.

## Inputs required

| Required | Optional |
|----------|----------|
| Current Headline + About (paste) | Full Experience sections |
| Target lane (AI / Arch / Backend) | Skills list / Featured |
| | Master resume for fact alignment |

## Workflow

1. **Score + audit** — Score all 12 items with [references/profile-rubric.md](references/profile-rubric.md) (100 pts, honest; first passes land 30–50), then check details against [visibility-checklist.md](visibility-checklist.md). Fix order = most points lost first.
2. **Keywords** — Recruiter-searchable phrases from [keyword-clusters-ai-arch.md](../cv-jd-matcher/keyword-clusters-ai-arch.md) (truthful only)
3. **Rewrite sections** — Copy-ready Headline (2 options), About, current-role bullets, Top 3 Skills to pin. Method: [references/section-rewrite.md](references/section-rewrite.md). Run every rewrite through `voice-lint` before showing it.
3b. **Re-score** — Score again and show the delta honestly (e.g. 46 → 78). Name what copy cannot fix: recommendations, banner, photo, activity.
4. **Featured strategy** — 2–3 high-signal items (case study, repo, article, cert)
5. **Freelance signal** — Clear consulting CTA if freelance-first (Services + About last line)
6. **Visibility plan** — Max **2 posts/week**; topic seeds only here. If Ali asks for a week calendar, hand off to `content-matrix` Step 5. Drafts are `social-content-system`.

## Rewrite method (when asked)

Details: [references/section-rewrite.md](references/section-rewrite.md)

- **Headline A (search):** `[Primary title] | [Specialty] | [Outcome or domain]`
- **Headline B (consulting):** `[What you do] | [Who you help] [result]` — still one searchable role noun
- **About:** 7-step (hook → role → proof → value → human → specialties → CTA). First two lines = keywords. Hook is a claim or number, not a question.
- **Experience:** `action verb + specific metric` when the metric is resume-true; otherwise concrete scope, never invented numbers

## Non-negotiable rules

- Align LinkedIn with resume facts — no contradictions
- One primary lane in Headline (not three equal titles)
- No buzzword salad ("passionate", "guru", "disruptor")
- Prefer production AI + architecture language over demo hype
- Do not promise view/interview multipliers as facts

## Output format (full rewrite, when asked)

In discussion: items 1–5 plus Headline ×2 only. Full pack after Ali asks.

```
0. Profile score table (before → after)
1. Overall assessment
2. Strengths
3. Weaknesses
4. Missing keywords (vs stated goal)
5. Recruiter / client search recommendations
6. Improved sections (Headline ×2, About, Experience, Skills, Featured)
7. Visibility plan (2 posts/week max — topics only unless asked to draft)
8. Freelance CTA / Services suggestion (if relevant)
9. What changed and why
```

## Absorbed references (Phase-1 merge)

- [references/rs-linkedin-playbook.md](references/rs-linkedin-playbook.md) — searchability playbook
- [references/branding-standards/](references/branding-standards/) — resume / LinkedIn / writing standards
- [references/keyword-reference.md](references/keyword-reference.md) — keyword bank
- [references/branding-workflows.md](references/branding-workflows.md) — branding workflows
- [references/section-rewrite.md](references/section-rewrite.md) — Headline / About / Experience formulas
- [references/profile-rubric.md](references/profile-rubric.md) — 100-point score (adapted from avi691/linkedin-agent-skill `li-profile`, MIT)

## Related skills (canonical career path)

- `ali-career-profile` — facts + honesty
- `voice-lint` — final style check on every rewrite
- `linkedin-engagement` — comments, replies, DMs, recruiter inbox
- `personal-brand` — voice (do not override)
- `content-matrix` — week/month angles, not profile copy
- `social-content-system` — post drafts
- `cv-jd-matcher` — when a job JD needs a tailored CV
- `freelance-hunt` — scoring a specific gig after inbound
- `build-tailored-resume` — DOCX for applications
- `rs-interview-prep-generator` — STAR packs
