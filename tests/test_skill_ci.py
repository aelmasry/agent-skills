"""Exercise path selection and a real offline SkillSpector invocation."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("skill_ci", ROOT / "scripts/skill_ci.py")
ci = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ci)


class SkillCI(unittest.TestCase):
    def test_nested_changes_deletions_and_archive(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(ci, "ROOT", Path(tmp)):
            (ci.ROOT / "skills/demo").mkdir(parents=True)
            changes = (b"skills/demo/SKILL.md\0skills/demo/scripts/old.py\0skills/removed/SKILL.md\0"
                       b"skills/_archive/old/SKILL.md\0skills/README.md\0")
            with patch.object(ci, "git", return_value=changes):
                self.assertEqual(ci.targets("base", ""), ["demo"])
            (ci.ROOT / "skills/link").symlink_to("demo")
            with patch.object(ci, "git", return_value=b"skills/link\0"):
                with self.assertRaises(ValueError):
                    ci.targets("base", "")

    def test_manual_selection(self):
        self.assertEqual(ci.targets("base", "example-1"), ["example-1"])
        for name in ("../other", "bad\nname", "_archive", "/tmp", ".git"):
            with self.assertRaises(ValueError):
                ci.targets("base", name)

    def test_scanner(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "count-words"
            skill.mkdir()
            (skill / "SKILL.md").write_text(
                "---\nname: count-words\ndescription: Count words in a paragraph.\n---\n"
                "# Count words\nReturn the number of words.\n"
            )
            cmd = [sys.executable, "-I", str(ROOT / "scripts/skill_gate.py"), "--check", str(skill)]
            subprocess.run(cmd, check=True)
            (skill / "link").symlink_to("SKILL.md")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)


def report():
    return {
        "risk_assessment": {"score": 60, "max_issue_severity": "HIGH",
                            "recommendation": "DO_NOT_INSTALL"},
        "analysis_completeness": {"is_complete": False, "coverage_percent": 90,
                                  "ledger_exceptions": [
                                      {"path": "a.py", "phase": "static", "reason_code": "limit",
                                       "outcome": "partial"}]},
        "issues": [{"severity": "HIGH", "id": "A1", "confidence": 0.85,
                    "match_fingerprint": "same", "finding": "example",
                    "occurrences": [{"start_line": 1}], "location": {"file": "a.py"}}],
    }


class BaselineTests(unittest.TestCase):
    def test_unchanged_or_improved(self):
        new = report()
        new["issues"][0]["occurrences"][0]["start_line"] = 20
        self.assertEqual(ci.compare(report(), new), [])
        new["issues"].clear()
        new["risk_assessment"].update(score=0, max_issue_severity="NONE", recommendation="SAFE")
        new["analysis_completeness"].update(is_complete=True, coverage_percent=100, ledger_exceptions=[])
        self.assertEqual(ci.compare(report(), new), [])

    def test_new_evidence_and_duplicates_even_at_lower_score(self):
        for field, value in (("match_fingerprint", "different"), ("id", "B2"),
                             ("occurrences", [{}, {}]), ("location", {"file": "b.py"}),
                             ("confidence", 1.0)):
            with self.subTest(field=field):
                new = report()
                new["risk_assessment"]["score"] = 50
                new["issues"][0][field] = value
                self.assertIn("new or changed findings", ci.compare(report(), new))

    def test_missing_fingerprint_uses_evidence(self):
        old, new = report(), report()
        old["issues"][0]["match_fingerprint"] = new["issues"][0]["match_fingerprint"] = None
        new["issues"][0]["finding"] = "different"
        self.assertTrue(ci.compare(old, new))

    def test_critical_always_blocks(self):
        old = report()
        old["issues"][0]["severity"] = "CRITICAL"
        self.assertIn("CRITICAL requires review", ci.compare(old, old))

    def test_risk_and_coverage(self):
        new = report()
        new["risk_assessment"]["score"] += 1
        self.assertIn("risk increased", ci.compare(report(), new))
        new = report()
        new["analysis_completeness"]["coverage_percent"] -= 1
        self.assertIn("coverage regressed", ci.compare(report(), new))
        new = report()
        new["analysis_completeness"]["ledger_exceptions"][0]["path"] = "other.py"
        self.assertIn("coverage regressed", ci.compare(report(), new))

    def test_no_suppression_or_scan_errors(self):
        with patch.object(ci.subprocess, "run") as run:
            run.return_value = subprocess.CompletedProcess([], 2, stdout=b"{}")
            with self.assertRaises(ValueError):
                ci.scan(Path("."))
            run.return_value = subprocess.CompletedProcess([], 0, stdout=b'{"execution_successful":true,"suppressed_count":1}')
            with self.assertRaises(ValueError):
                ci.scan(Path("."))

    def test_new_skill_and_nested_manifest_use_strict_gate(self):
        for nested in (False, True):
            def export(rev, name, path):
                if rev == "HEAD" or nested:
                    path.mkdir(parents=True)
                    (path / "SKILL.md").touch()
                if nested and rev == "HEAD":
                    (path / "sub").mkdir()
                    (path / "sub/SKILL.md").touch()

            with patch.object(ci, "export_skill", export), patch.object(ci.subprocess, "run") as run:
                run.return_value = subprocess.CompletedProcess([], 1)
                self.assertEqual(ci.check_one("demo", "base", "gate.py", False)[0], "BLOCK")
                self.assertIn("--check", run.call_args.args[0])

    def test_branch_pushes_use_fork_point(self):
        with patch.dict(ci.os.environ, {"GITHUB_EVENT_NAME": "push", "GITHUB_REF_NAME": "topic",
                                        "DEFAULT_BRANCH": "master", "BASE_SHA": "a" * 40}):
            with patch.object(ci, "git", return_value=b"base\n") as git:
                self.assertEqual(ci.comparison(), "base")
                git.assert_called_once_with("merge-base", "HEAD", "refs/remotes/origin/master")


if __name__ == "__main__":
    unittest.main()
