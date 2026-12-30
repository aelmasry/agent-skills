#!/usr/bin/env python3
"""Scan before publishing any new global skill link."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
AGENTS = {
    "cursor": ".cursor/skills", "claude": ".claude/skills",
    "agents": ".agents/skills", "codex": ".codex/skills",
    "opencode": ".config/opencode/skills", "antigravity": ".gemini/antigravity/skills",
    "antigravity_ide": ".gemini/antigravity-ide/skills", "gemini": ".gemini/config/skills",
    "codegpt": ".codegpt/skills",
}


def fingerprint(path):
    if path.is_symlink() or not (path / "SKILL.md").is_file():
        raise ValueError("expected a real skill directory with SKILL.md")
    digest = hashlib.sha256()
    for base, dirs, files in os.walk(path, onerror=raise_error):
        dirs.sort()
        for name in sorted(dirs + files):
            entry = Path(base) / name
            if entry.is_symlink() or not (entry.is_dir() or entry.is_file()):
                raise ValueError(f"unsupported link or special file: {entry}")
            digest.update(os.fsencode(entry.relative_to(path)) + b"\0")
            digest.update(str(entry.stat().st_mode).encode() + b"\0")
            if entry.is_file():
                with entry.open("rb") as stream:
                    digest.update(hashlib.file_digest(stream, "sha256").digest())
    return digest.digest()


def raise_error(error):
    raise error


def check(path):
    before = fingerprint(path)
    # Run outside the candidate directory and do not inherit model/tracing keys.
    env = {k: os.environ[k] for k in ("HOME", "PATH", "USERPROFILE", "SYSTEMROOT",
           "TEMP", "TMP", "SKILLSPECTOR_OSV_DB_PATH") if k in os.environ}
    with tempfile.TemporaryDirectory() as temp:
        env.setdefault("SKILLSPECTOR_OSV_DB_PATH", temp)
        result = subprocess.run(
            ["skillspector", "scan", str(path), "--no-llm", "--format", "json",
             "--fail-on-incomplete"], cwd=temp, env=env, stdout=subprocess.PIPE,
            timeout=1200, check=False)
    if result.returncode or not result.stdout:
        raise ValueError(f"scan failed or blocked (exit {result.returncode})")
    report = json.loads(result.stdout)
    risk = report["risk_assessment"]
    if (report["execution_successful"] is not True
            or report["analysis_completeness"]["is_complete"] is not True
            or risk["recommendation"] != "SAFE" or type(risk["score"]) is not int
            or not 0 <= risk["score"] <= 20 or not isinstance(report["issues"], list)
            or risk["max_issue_severity"] not in {"NONE", "LOW", "MEDIUM"}
            or any(i["severity"] not in {"LOW", "MEDIUM"} for i in report["issues"])):
        raise ValueError(f"manual review required: {risk}")
    if fingerprint(path) != before:
        raise ValueError("skill changed during scan")
    print(f"PASS {path.name} ({risk['score']}/100)")


def publish(path, agents, add=False):
    name = path.name
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) or name == "references":
        raise ValueError("invalid or reserved skill name")
    source = SKILLS / name
    if add and (source.exists() or source.is_symlink()):
        raise ValueError("skill already exists in repository")
    pending = []
    for agent in agents:
        if agent == "codegpt" and name not in {"browser-automation", "game-development"}:
            continue
        root = Path(os.getenv(agent.upper() + "_SKILLS_DIR") or Path.home() / AGENTS[agent])
        dest = root / name
        if dest.is_symlink() and dest.resolve() == source and source.is_dir() and not add:
            continue
        if dest.exists() or dest.is_symlink():
            if add:
                raise ValueError(f"refusing to overwrite {dest}")
            print(f"Preserved unrelated destination: {dest}", file=sys.stderr)
            continue
        if dest not in pending:
            pending.append(dest)
    if add:
        if path.resolve() in (ROOT, *ROOT.parents):
            raise ValueError("cannot stage an ancestor of the repository")
        fingerprint(path)
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            staged = Path(temp) / name
            shutil.copytree(path, staged, symlinks=True)
            check(staged)
            staged.rename(source)
    elif pending:
        check(source)
    for dest in pending:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.symlink_to(source, target_is_directory=True)
        print(f"Linked {dest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--add", type=Path, help="import an external local skill directory")
    mode.add_argument("--check", type=Path, help="scan only")
    mode.add_argument("--name", help="publish one existing repo skill")
    mode.add_argument("--sync", action="store_true", help="Claude and shared agents only")
    args = parser.parse_args()
    if args.name is not None and (not args.name or Path(args.name).name != args.name):
        parser.error("expected a single directory name")
    selected = args.add or args.check or (SKILLS / args.name if args.name else None)
    paths = [selected.absolute()] if selected else sorted(
        p for p in SKILLS.iterdir() if p.is_dir() and not p.name.startswith((".", "_")))
    agents = ("cursor", "claude", "agents", "codex", "codegpt")
    if args.sync:
        agents = ("claude", "agents")
    elif selected:
        agents = tuple(AGENTS)
    failed = False
    for path in paths:
        try:
            if args.check:
                check(path)
            else:
                publish(path, agents, bool(args.add))
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
            print(f"BLOCK {path.name}: {error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
