# Reviewing skill changes

The required **SkillSpector** check reads the committed files of each
changed skill. It scans the entire directory, including surviving files after a
deletion. The catalog, archive and fully deleted skills are skipped.

## New skills and manual checks

New directories, renamed skills, new nested manifests and manual dispatches
must pass the strict installation gate from the comparison commit. The scan
must succeed, cover the whole skill, return SAFE at 0–20 and contain no
HIGH or CRITICAL findings. Links and unsupported file types are rejected.
The local installer always uses the strict policy.

## Existing skills

The baseline comes from the PR base commit. Topic pushes compare against
the merge base with the default branch, so repeated pushes cannot turn a
new skill into an existing one. Default-branch pushes compare against the
previous commit supplied by GitHub. Updating the base after merge moves
the baseline forward. There is no author-supplied ignore list.

The workflow scans both trees with the same pinned scanner and static
options. It blocks a change for any of the following reasons.

- A CRITICAL finding remains, even if unchanged. Review and remediate it.
  A high aggregate score alone is distinct from a CRITICAL issue.
- A finding appears, changes evidence, severity or confidence, or occurs
  more times. Comparison uses the rule, relative file and match fingerprint
  (reported evidence text when no fingerprint is available).
- The score increases or the recommendation gets worse.
- Coverage drops, becomes incomplete, or gains a new inspection gap by
  file, phase, outcome or reason.
- The scanner fails, returns an unusable report or suppresses findings.

A baseline pass means no detected regression. It does not certify the old
skill for installation. Both scans use static analysis without LLM calls or
live OSV lookups. The workflow prints counts and decisions without source
snippets. Review changes to this policy independently.

## Reproduction

Run from a clean checkout with Python 3.13 and SkillSpector 2.14.0 on PATH.
Replace the base below with the PR base SHA for an exact comparison.

```bash
BASE_SHA="$(git merge-base HEAD origin/master)" python3 -I scripts/skill_ci.py
./install.sh --check skills/example
```

The second command is always strict. To inspect one skill on GitHub, use
**Actions → Skill security → Run workflow** and specify its directory name.
The workflow neither installs nor deploys skills.
