# Profile scoring rubric (100 points)

Adapted from `li-profile/rubric.json` in
[avi691/linkedin-agent-skill](https://github.com/avi691/linkedin-agent-skill) (MIT).
Re-weighted for Ali: recruiter search first, consulting second. Facts from
`ali-career-profile` only.

Score honestly. First passes usually land 30-50. A generous score is useless.

| # | Item | Pts | Full marks |
|---|------|-----|-----------|
| 1 | Headline | 12 | Primary searchable title first (one lane), one factual differentiator, domain/outcome. Uses the ~220 chars. Not a stack of equal titles. |
| 2 | About: first 2 lines | 10 | Visible before "see more". Carry the lane keywords and a claim or number. No question, no "passionate", no third person, no opening with own name. |
| 3 | About: body | 10 | 7-step shape (hook, role, proof, value, human, specialties, CTA). One resume-true number. Under ~1,400 chars. Matches the CV. |
| 4 | Current role | 10 | One line of scope + 2-3 outcome bullets with resume-true metrics. Duties are not outcomes. |
| 5 | Experience depth | 8 | Last two roles detailed; roles older than ~10 years one line each. Dates/titles match the CV. |
| 6 | Featured | 8 | 2-3 items: best article/post, a proof asset (repo / architecture write-up), a contact or services path. Nothing stale. |
| 7 | Skills | 6 | Top 3 pinned = the 3 Ali wants to be hired for; defensible in an interview; endorsed. |
| 8 | Recommendations | 8 | 3+ in the last two years naming specific outcomes, not character. |
| 9 | Activity | 10 | A post or real comment in the last 7 days. |
| 10 | Banner | 6 | One line of positioning + one way to reach Ali. Not default, not stock skyline. |
| 11 | Photo | 6 | Face ~60% of frame, recent, clean background. |
| 12 | Contact | 6 | Custom URL, working email/site (alisalem.me), same identity as GitHub/site. |

## Output

```
PROFILE SCORE  {n}/100

  headline            x/12   {one-line reason}
  about first 2 lines x/10   ...
  ...
```

Then fix in order of **points lost**. After rewrites, re-score and show the
delta honestly. Name what a rewrite cannot fix (recommendations, banner,
photo, activity history).
