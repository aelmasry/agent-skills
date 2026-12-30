"""Apply the existing install gate to changed skill trees, without installing them."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def validate(name):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", name) or name == "references":
        raise ValueError("Invalid skill directory name")
    return name


def targets(base, selected):
    root = ROOT / "skills"
    if root.is_symlink():
        raise ValueError("Refusing a redirected skills directory")
    if selected:
        return [validate(selected)]
    changes = git("diff", "--name-only", "-z", "--no-renames", base, "HEAD", "--", "skills")
    result = set()
    for raw in changes.split(b"\0"):
        if not raw or raw == b"skills/README.md":
            continue
        parts = Path(os.fsdecode(raw)).parts
        if len(parts) < 2:
            raise ValueError("Expected skills to be a directory")
        name = parts[1]
        if name == "_archive":
            continue
        path = root / name
        if path.is_symlink():
            raise ValueError("Refusing a linked skill root")
        if path.exists():  # A fully deleted skill has nothing left to inspect.
            result.add(validate(name))
    return sorted(result)


def comparison():
    branch = os.environ.get("DEFAULT_BRANCH", "master")
    base = os.environ.get("BASE_SHA", "")
    if base and base != "0" * 40:
        if not re.fullmatch("[0-9a-f]{40}", base):
            raise ValueError("Invalid comparison revision")
        return base
    # New branch pushes use the fork point. Dispatch uses the default branch's policy.
    return git("merge-base", "HEAD", f"refs/remotes/origin/{branch}").decode().strip()


def main():
    base = comparison()
    names = targets(base, os.environ.get("SELECTED_SKILL", ""))
    print(f"Selected {len(names)} skill(s)", flush=True)
    if not names:
        return 0
    blocked = 0
    with tempfile.TemporaryDirectory() as tmp:
        # A candidate cannot relax the installation policy in the same diff.
        gate = Path(tmp) / "skill_gate.py"
        gate.write_bytes(git("show", f"{base}:scripts/skill_gate.py"))
        for name in names:
            path = ROOT / "skills" / name
            result = subprocess.run(
                [sys.executable, "-I", str(gate), "--check", str(path)],
                cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=1250, check=False,
            )
            # Never stream candidate-controlled text or source excerpts to Actions.
            if result.returncode:
                blocked += 1
                print(f"BLOCK {name} (exit {result.returncode}). Run ./install.sh --check skills/{name} locally.")
            else:
                print(f"PASS {name}")
    return int(blocked > 0)


if __name__ == "__main__":
    sys.exit(main())
