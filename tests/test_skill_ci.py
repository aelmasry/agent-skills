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


if __name__ == "__main__":
    unittest.main()
