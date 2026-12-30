"""Integration checks with isolated homes and a simulated scanner."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
SCANNER = '''#!/usr/bin/env python3
import json, sys
from pathlib import Path
assert "--no-llm" in sys.argv and "--fail-on-incomplete" in sys.argv
target = Path(sys.argv[2])
mode = (target / "SKILL.md").read_text()
if mode == "error":
    sys.exit(2)
if mode == "broken":
    print("{")
    sys.exit(0)
if mode == "mutate":
    (target / "SKILL.md").write_text("changed")
print(json.dumps({
    "execution_successful": mode != "failure",
    "analysis_completeness": {"is_complete": mode != "partial"},
    "risk_assessment": {"recommendation": "CAUTION" if mode == "warn" else "SAFE",
                        "score": 51 if mode == "danger" else 0, "max_issue_severity": "NONE"},
    "issues": [{"severity": "HIGH"}] if mode == "high" else []
}))
'''


class GateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / "home"
        self.repo = self.base / "repo"
        self.source = self.base / "candidate"
        self.dest = self.repo / "skills/candidate"
        self.link = self.home / ".agents/skills/candidate"
        for directory in (self.home, self.source, self.dest.parent, self.repo / "scripts"):
            directory.mkdir(parents=True)
        for name in ("install.sh", "scripts/skill_gate.py", "scripts/sync-agents-skills.sh",
                     "scripts/agent-skill-install"):
            shutil.copy2(REPO / name, self.repo / name)
        self.scanner = self.base / "skillspector"
        self.scanner.write_text(SCANNER)
        self.scanner.chmod(0o755)
        (self.source / "SKILL.md").write_text("valid")

    def invoke(self, *args, script="install.sh"):
        return subprocess.run(["bash", str(self.repo / script), *args], capture_output=True,
                              env={"PATH": f"{self.base}:{os.environ['PATH']}", "HOME": str(self.home)})

    def test_import(self):
        result = self.invoke(self.source, script="scripts/agent-skill-install")
        self.assertEqual(result.returncode, 0, result.stderr)
        for root in (".agents", ".codex", ".cursor", ".claude", ".config/opencode",
                     ".gemini/antigravity", ".gemini/antigravity-ide", ".gemini/config"):
            self.assertTrue((self.home / root / "skills/candidate").samefile(self.dest))
        self.assertFalse((self.home / ".codegpt/skills/candidate").exists())
        self.assertNotEqual(self.invoke("--add", self.source).returncode, 0)

    def test_rejections_leave_no_copy(self):
        for mode in ("warn", "partial", "high", "failure", "danger", "broken", "mutate", "error"):
            with self.subTest(mode=mode):
                (self.source / "SKILL.md").write_text(mode)
                self.assertNotEqual(self.invoke("--add", self.source).returncode, 0)
                self.assertFalse(self.dest.exists())
                self.assertFalse(self.link.is_symlink())

    def test_refuse_symlink(self):
        (self.source / "outside").symlink_to(self.home)
        self.assertNotEqual(self.invoke("--add", self.source).returncode, 0)
        self.assertFalse(self.dest.exists())

    def test_no_scanner_or_bad_name(self):
        self.scanner.unlink()
        # Supply a PATH containing only Python, even if SkillSpector is installed.
        (self.base / "python3").symlink_to(shutil.which("python3"))
        result = subprocess.run([shutil.which("python3"), "-I", self.repo / "scripts/skill_gate.py",
                                 "--add", self.source], env={"PATH": str(self.base), "HOME": str(self.home)},
                                capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.dest.exists())
        self.assertNotEqual(self.invoke("--name", "../candidate").returncode, 0)

    def test_conflict_never_replaces_local_content(self):
        self.link.mkdir(parents=True)
        original = self.link / "SKILL.md"
        original.write_text("local")
        self.assertNotEqual(self.invoke("--add", self.source).returncode, 0)
        self.assertEqual(original.read_text(), "local")
        self.assertFalse(self.dest.exists())

    def test_bulk_and_sync(self):
        (self.source / "SKILL.md").write_text("partial")
        self.source.rename(self.dest)
        unrelated = self.link.parent / "local"
        unrelated.mkdir(parents=True)
        for script in ("install.sh", "scripts/sync-agents-skills.sh"):
            self.assertNotEqual(self.invoke(script=script).returncode, 0)
            self.assertFalse(self.link.is_symlink())
            self.assertTrue(unrelated.is_dir())
        (self.dest / "SKILL.md").write_text("valid")
        self.assertEqual(self.invoke().returncode, 0)
        self.assertTrue(self.link.samefile(self.dest))
        self.assertTrue(unrelated.is_dir())


if __name__ == "__main__":
    unittest.main()
