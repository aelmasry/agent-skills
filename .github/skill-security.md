# Reviewing skill changes

The **SkillSpector** check runs on branch pushes and pull requests. It compares
the checked-out commit with the previous push or PR base. A new branch uses
its merge base with the default branch. Any changed file under an active
skill selects the whole directory, including remaining files after deletions.
The archive, catalog and fully deleted skills are skipped.

The workflow uses the installation gate from the comparison commit and
SkillSpector 2.14.0 with Python 3.13. The static scan does not run skill
scripts, call a model, publish an artifact or install the candidate.
The gate uses local OSV mode without provisioned snapshots, so CI does not
provide full CVE coverage. Review dependency versions separately.

A nonzero scan exit, missing manifest, symlink, incomplete coverage, rating
other than SAFE, score above 20, or any HIGH or CRITICAL issue fails the check.
A blocked result needs source review. Run the following from the repo root
to reproduce the check and get details locally.

```bash
./install.sh --check skills/example
```

After the workflow reaches the default branch, use **Actions → Skill security →
Run workflow** to check a single folder by name. To require a passing check
before merging, configure **SkillSpector** as a required status check for
the protected branch. Review workflow and policy edits separately.
This workflow has read-only repository access. It does not deploy to agent
directories or prevent a direct push. Use the local installer to check a
candidate before creating global links.
