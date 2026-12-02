"""Tests for skills/reset/reset.py: preview, fingerprint-gated apply, backups."""

import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "reset" / "reset.py"

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("griller_reset", str(SCRIPT))
reset = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reset)

ORIGINALS = {
    "profile.md": b"# Profile\n## Preferences\nLevel: Experienced\n",
    "progress.md": b"# Progress\n## Pending decision\nD-003 outlier rule\n",
    "analysis-map.md": b"# Analysis map\n## Data\nn = 48 participants\n",
    "decisions.md": b"# Decisions\n### D-001 Unit of analysis\nStatus: confirmatory\n",
}
LEARNING = ("profile.md", "progress.md", "analysis-map.md")


class ResetTestCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="griller-reset-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.project = self.root / "sleep study"
        self.project.mkdir()
        (self.project / ".git").mkdir()

    def make_state(self, where=None, notes=ORIGINALS):
        state = (where or self.project) / ".research-griller"
        state.mkdir()
        for name, data in notes.items():
            (state / name).write_bytes(data)
        return state

    def tree(self):
        return sorted(
            (str(p.relative_to(self.root)), p.read_bytes() if p.is_file() and not p.is_symlink() else b"")
            for p in self.root.rglob("*")
        )

    def cli(self, *args):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT)] + list(args),
            capture_output=True, text=True, timeout=20,
        )
        return result.returncode, json.loads(result.stdout) if result.stdout else None, result.stderr


class PreviewTests(ResetTestCase):
    def test_no_state_directory(self):
        before = self.tree()
        result = reset.preview(str(self.project))
        self.assertEqual(result["status"], "no_state")
        self.assertEqual(before, self.tree())

    def test_preview_lists_files_keeps_decisions_and_changes_nothing(self):
        state = self.make_state()
        before = self.tree()
        result = reset.preview(str(self.project))
        self.assertEqual(result["status"], "preview")
        self.assertEqual(result["state_dir"], str(state))
        self.assertEqual(result["project"], str(self.project))
        self.assertEqual(result["will_remove"], list(LEARNING))
        self.assertEqual(result["decision_log"], "kept")
        self.assertFalse(result["include_decisions"])
        self.assertIn("decisions.md) is not included", result["summary"])
        self.assertRegex(result["fingerprint"], r"^[0-9a-f]{64}$")
        self.assertEqual(before, self.tree())
        self.assertFalse((state / "backups").exists())

    def test_preview_with_flag_says_decision_log_included(self):
        self.make_state()
        result = reset.preview(str(self.project), include_decisions=True)
        self.assertEqual(result["will_remove"], list(LEARNING) + ["decisions.md"])
        self.assertEqual(result["decision_log"], "removed")
        self.assertIn("decisions.md) is included", result["summary"])

    def test_fingerprint_is_stable_and_depends_on_scope(self):
        self.make_state()
        a = reset.preview(str(self.project))["fingerprint"]
        b = reset.preview(str(self.project))["fingerprint"]
        c = reset.preview(str(self.project), include_decisions=True)["fingerprint"]
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_nested_directory_finds_state_at_git_root(self):
        state = self.make_state()
        nested = self.project / "notebooks"
        nested.mkdir()
        self.assertEqual(reset.preview(str(nested))["state_dir"], str(state))

    def test_state_above_git_root_is_not_found(self):
        self.make_state(where=self.root)
        self.assertEqual(reset.preview(str(self.project))["status"], "no_state")

    def test_relative_or_missing_cwd_rejected(self):
        with self.assertRaises(reset.ResetError):
            reset.preview("relative/path")
        with self.assertRaises(reset.ResetError):
            reset.preview(str(self.root / "missing"))


class ApplyTests(ResetTestCase):
    def confirm(self, include_decisions=False):
        fp = reset.preview(str(self.project), include_decisions)["fingerprint"]
        return reset.apply(str(self.project), fp, include_decisions)

    def test_default_apply_keeps_decision_log_and_backs_up_everything(self):
        state = self.make_state()
        result = self.confirm()
        self.assertEqual(result["status"], "reset")
        self.assertEqual(result["removed"], list(LEARNING))
        self.assertEqual(result["decision_log"], "kept")
        for name in LEARNING:
            self.assertFalse((state / name).exists(), name)
        self.assertEqual((state / "decisions.md").read_bytes(), ORIGINALS["decisions.md"])

        backup = Path(result["backup"])
        self.assertEqual(backup.parent, state / "backups")
        self.assertRegex(backup.name, r"^reset-\d{8}T\d{6}Z-")
        self.assertEqual(
            {p.name: p.read_bytes() for p in backup.iterdir()}, ORIGINALS
        )
        self.assertEqual(result["backed_up"], sorted(ORIGINALS))

    def test_flag_removes_decision_log_after_backing_it_up(self):
        state = self.make_state()
        result = self.confirm(include_decisions=True)
        self.assertEqual(result["decision_log"], "removed")
        self.assertIn("decisions.md", result["removed"])
        for name in ORIGINALS:
            self.assertFalse((state / name).exists(), name)
        backup = Path(result["backup"])
        self.assertEqual((backup / "decisions.md").read_bytes(), ORIGINALS["decisions.md"])
        self.assertTrue(state.is_dir())

    def test_default_fingerprint_cannot_authorize_removing_decisions(self):
        state = self.make_state()
        fp = reset.preview(str(self.project))["fingerprint"]
        before = self.tree()
        with self.assertRaisesRegex(reset.ResetError, "Fingerprint does not match"):
            reset.apply(str(self.project), fp, include_decisions=True)
        self.assertEqual(before, self.tree())
        self.assertFalse((state / "backups").exists())

    def test_notes_changed_after_preview_rejected_without_writes(self):
        state = self.make_state()
        fp = reset.preview(str(self.project))["fingerprint"]
        (state / "progress.md").write_bytes(b"## Pending decision\nD-005 new\n")
        before = self.tree()
        with self.assertRaisesRegex(reset.ResetError, "Fingerprint does not match"):
            reset.apply(str(self.project), fp)
        self.assertEqual(before, self.tree())

    def test_decision_log_change_also_invalidates_fingerprint(self):
        state = self.make_state()
        fp = reset.preview(str(self.project))["fingerprint"]
        with (state / "decisions.md").open("ab") as handle:
            handle.write(b"### D-002 Exclusion rule\n")
        with self.assertRaises(reset.ResetError):
            reset.apply(str(self.project), fp)

    def test_fingerprint_from_another_project_rejected(self):
        self.make_state()
        other = self.root / "other study"
        other.mkdir()
        (other / ".git").mkdir()
        other_state = self.make_state(where=other)
        fp = reset.preview(str(self.project))["fingerprint"]
        before = self.tree()
        with self.assertRaises(reset.ResetError):
            reset.apply(str(other), fp)
        self.assertEqual(before, self.tree())
        self.assertFalse((other_state / "backups").exists())

    def test_garbage_fingerprint_rejected(self):
        self.make_state()
        before = self.tree()
        for bad in ("", "0" * 64, "not-a-fingerprint"):
            with self.subTest(bad=bad), self.assertRaises(reset.ResetError):
                reset.apply(str(self.project), bad)
        self.assertEqual(before, self.tree())

    def test_missing_files_are_handled(self):
        state = self.make_state(notes={"profile.md": b"p\n", "decisions.md": b"d\n"})
        preview = reset.preview(str(self.project))
        self.assertEqual(preview["will_remove"], ["profile.md"])
        self.assertEqual(preview["not_present"], ["progress.md", "analysis-map.md"])
        result = reset.apply(str(self.project), preview["fingerprint"])
        self.assertEqual(result["removed"], ["profile.md"])
        self.assertEqual((state / "decisions.md").read_bytes(), b"d\n")

    def test_nothing_to_reset_writes_nothing(self):
        state = self.make_state(notes={"decisions.md": b"d\n"})
        preview = reset.preview(str(self.project))
        self.assertEqual(preview["will_remove"], [])
        result = reset.apply(str(self.project), preview["fingerprint"])
        self.assertEqual(result["status"], "nothing_to_reset")
        self.assertFalse((state / "backups").exists())

    def test_repeated_resets_keep_separate_backups(self):
        state = self.make_state()
        first = Path(self.confirm()["backup"])
        (state / "profile.md").write_bytes(b"second profile\n")
        second = Path(self.confirm()["backup"])
        self.assertNotEqual(first, second)
        self.assertEqual((first / "profile.md").read_bytes(), ORIGINALS["profile.md"])
        self.assertEqual((second / "profile.md").read_bytes(), b"second profile\n")


class SymlinkTests(ResetTestCase):
    def test_symlinked_state_directory_rejected(self):
        real = self.root / "real-state"
        real.mkdir()
        for name, data in ORIGINALS.items():
            (real / name).write_bytes(data)
        (self.project / ".research-griller").symlink_to(real, target_is_directory=True)
        before = self.tree()
        with self.assertRaisesRegex(reset.ResetError, "symlink"):
            reset.preview(str(self.project))
        with self.assertRaisesRegex(reset.ResetError, "symlink"):
            reset.apply(str(self.project), "0" * 64)
        self.assertEqual(before, self.tree())

    def test_symlinked_note_rejected(self):
        state = self.make_state(notes={k: v for k, v in ORIGINALS.items() if k != "profile.md"})
        outside = self.root / "outside.md"
        outside.write_bytes(b"outside\n")
        (state / "profile.md").symlink_to(outside)
        with self.assertRaisesRegex(reset.ResetError, "symlink"):
            reset.preview(str(self.project))
        self.assertEqual(outside.read_bytes(), b"outside\n")

    def test_symlinked_backups_directory_rejected_before_changes(self):
        state = self.make_state()
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        (state / "backups").symlink_to(elsewhere, target_is_directory=True)
        fp = reset.preview(str(self.project))["fingerprint"]
        with self.assertRaisesRegex(reset.ResetError, "real directory"):
            reset.apply(str(self.project), fp)
        for name, data in ORIGINALS.items():
            self.assertEqual((state / name).read_bytes(), data)
        self.assertEqual(list(elsewhere.iterdir()), [])


class CommandLineTests(ResetTestCase):
    def test_preview_then_apply_end_to_end(self):
        state = self.make_state()
        code, preview, err = self.cli("preview", "--cwd", str(self.project))
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(preview["decision_log"], "kept")
        code, result, err = self.cli(
            "apply", "--cwd", str(self.project), "--fingerprint", preview["fingerprint"]
        )
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(result["status"], "reset")
        self.assertTrue((state / "decisions.md").exists())
        self.assertFalse((state / "profile.md").exists())

    def test_apply_requires_fingerprint(self):
        self.make_state()
        before = self.tree()
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "apply", "--cwd", str(self.project)],
            capture_output=True, text=True, timeout=20,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--fingerprint", result.stderr)
        self.assertEqual(before, self.tree())

    def test_mismatch_reports_error_json(self):
        self.make_state()
        code, result, _ = self.cli(
            "apply", "--cwd", str(self.project), "--fingerprint", "f" * 64
        )
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "error")
        self.assertIn("preview again", result["message"])

    def test_include_decisions_flag_end_to_end(self):
        state = self.make_state()
        _, preview, _ = self.cli("preview", "--cwd", str(self.project), "--include-decisions")
        self.assertEqual(preview["decision_log"], "removed")
        code, result, _ = self.cli(
            "apply", "--cwd", str(self.project), "--include-decisions",
            "--fingerprint", preview["fingerprint"],
        )
        self.assertEqual(code, 0)
        self.assertFalse((state / "decisions.md").exists())
        self.assertTrue((Path(result["backup"]) / "decisions.md").exists())


if __name__ == "__main__":
    unittest.main()
