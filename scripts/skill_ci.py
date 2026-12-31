"""Enforce strict admission and compare existing skills with the trusted base."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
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
    if os.environ.get("GITHUB_EVENT_NAME") == "push" and os.environ.get("GITHUB_REF_NAME") != branch:
        base = ""  # An earlier topic-branch push must not become its own baseline.
    if base and base != "0" * 40:
        if not re.fullmatch("[0-9a-f]{40}", base):
            raise ValueError("Invalid comparison revision")
        return base
    # Topic branch pushes use the fork point. Dispatch uses the default branch's policy.
    return git("merge-base", "HEAD", f"refs/remotes/origin/{branch}").decode().strip()


def export_skill(revision, name, destination):
    """Read tracked blobs only. Never follow links, filters or archive attributes."""
    prefix = f"skills/{name}/"
    entries = git("ls-tree", "-rz", revision, "--", f"skills/{name}")
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        meta, raw = entry.split(b"\t", 1)
        mode, kind, oid = meta.split()
        path = os.fsdecode(raw)
        if (not path.startswith(prefix) or kind != b"blob" or mode not in (b"100644", b"100755")
                or ".." in path.split("/")):
            raise ValueError("unsupported skill entry")
        file = destination / path[len(prefix):]
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(git("cat-file", "blob", oid.decode("ascii")))
        file.chmod(int(mode, 8) & 0o777)


def scan(path):
    """Read the full, unsuppressed static report, including policy exit 1."""
    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            ["skillspector", "scan", str(path), "--no-llm", "--format", "json",
             "--fail-on-incomplete"], cwd=tmp, capture_output=True, timeout=1200,
            env={"PATH": os.environ["PATH"], "HOME": tmp, "SKILLSPECTOR_OSV_DB_PATH": tmp})
    if result.returncode not in (0, 1):
        raise ValueError("scanner failed")
    data = json.loads(result.stdout)
    if data["execution_successful"] is not True or data["suppressed_count"] != 0:
        raise ValueError("unsuccessful or suppressed report")
    risk = data["risk_assessment"]
    coverage = data["analysis_completeness"]
    if (type(risk["score"]) is not int or not 0 <= risk["score"] <= 100
            or not isinstance(data["issues"], list)
            or type(coverage["is_complete"]) is not bool
            or not 0 <= coverage["coverage_percent"] <= 100
            or coverage["execution_successful"] is not True):
        raise ValueError("unusable report")
    return data


def findings(report):
    """Count evidence by rule and file, independent of line shifts and issue UUIDs."""
    counts = Counter()
    for issue in report["issues"]:
        evidence = issue["match_fingerprint"] or issue["finding"]
        if not evidence or issue["severity"] not in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
            raise ValueError("invalid evidence")
        key = (issue["id"], issue["location"]["file"], evidence, issue["severity"], issue["confidence"])
        counts[key] += max(1, len(issue["occurrences"]))
    return counts


def gaps(coverage):
    return Counter((x.get("path"), x["phase"], x["reason_code"], x["outcome"])
                   for x in coverage["ledger_exceptions"])


def compare(previous, current):
    reasons = []
    old, new = (d["risk_assessment"] for d in (previous, current))
    if (new["max_issue_severity"] == "CRITICAL"
            or any(i["severity"] == "CRITICAL" for i in current["issues"])):
        reasons.append("CRITICAL requires review")
    if findings(current) - findings(previous):
        reasons.append("new or changed findings")
    order = ("SAFE", "CAUTION", "DO_NOT_INSTALL")
    if new["score"] > old["score"] or order.index(new["recommendation"]) > order.index(old["recommendation"]):
        reasons.append("risk increased")
    before, after = (d["analysis_completeness"] for d in (previous, current))
    if ((before["is_complete"] and not after["is_complete"])
            or after["coverage_percent"] < before["coverage_percent"]
            or gaps(after) - gaps(before)):
        reasons.append("coverage regressed")
    return reasons


def check_one(name, base, gate, manual):
    with tempfile.TemporaryDirectory() as tmp:
        prior = Path(tmp) / "before" / name
        candidate = Path(tmp) / "after" / name
        export_skill("HEAD", name, candidate)
        if not manual:
            export_skill(base, name, prior)
        # A new nested manifest must not inherit a parent skill's old warnings.
        manifests = {p.relative_to(candidate) for p in candidate.rglob("*")
                     if p.is_file() and p.name.lower() == "skill.md"}
        if (manual or not (prior / "SKILL.md").is_file()
                or not (candidate / "SKILL.md").is_file()
                or any(not (prior / path).is_file() for path in manifests)):
            result = subprocess.run(
                [sys.executable, "-I", str(gate), "--check", str(candidate)],
                cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1250)
            return ("BLOCK" if result.returncode else "PASS"), "strict installation policy"
        previous, current = scan(prior), scan(candidate)
        reasons = compare(previous, current)
        scores = [int(d["risk_assessment"]["score"]) for d in (previous, current)]
        return ("BLOCK" if reasons else "PASS"), (
            f"baseline {scores[0]} -> {scores[1]} | " + (", ".join(reasons) or "no regression"))


def main():
    base = comparison()
    selected = os.environ.get("SELECTED_SKILL", "")
    names = targets(base, selected)
    print(f"Selected {len(names)} skill(s)", flush=True)
    if not names:
        return 0
    blocked = 0
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=2) as pool:
        gate = Path(tmp) / "skill_gate.py"
        gate.write_bytes(git("show", f"{base}:scripts/skill_gate.py"))
        jobs = {pool.submit(check_one, name, base, gate, bool(selected)): name for name in names}
        for job in as_completed(jobs):
            try:
                status, detail = job.result()
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
                status, detail = "BLOCK", "scan or baseline unavailable"
            print(f"{status} {jobs[job]} | {detail}", flush=True)
            blocked += status == "BLOCK"
    return int(blocked > 0)


if __name__ == "__main__":
    sys.exit(main())
