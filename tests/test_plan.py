"""Exercise the bridge against a real PWF installation in disposable projects."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


BRIDGE = Path(__file__).resolve().parents[1] / "skills/pwf-interview/scripts/plan.py"
CLEAN = {k: v for k, v in os.environ.items()
         if k not in {"PLAN_ID", "PWF_PLAN_ROOT", "PLANNING_DISABLED", "PWF_SESSION_ID"}}


class PlanTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "project with spaces"
        self.root.mkdir()

    def call(self, *args, fail=False, **overrides):
        result = subprocess.run([sys.executable, "-IB", str(BRIDGE), *args],
                                cwd=self.root, env=dict(CLEAN, **overrides),
                                capture_output=True, text=True, timeout=30)
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_inspect_and_missing_dependency_have_no_side_effects(self):
        self.assertEqual(self.call()["state"], "empty")
        self.call("--new", "Test", fail=True, PWF_SKILL_DIR=str(self.root / "missing"))
        self.call("--new", "Test", fail=True, PLANNING_DISABLED="1")
        self.call("--new", "--gated", fail=True)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_resume_keeps_decisions_and_checkpoints(self):
        state = self.call("--new", "\N{OUTBOX TRAY}")
        task = Path(state["directory"])
        self.assertEqual(task, self.root / ".planning" / state["PLAN_ID"])
        self.assertTrue(state["PLAN_ID"])
        additions = {"task_plan.md": "## Key Questions\n- Delivery deadline?",
                     "findings.md": "The existing job finishes by 07:45.",
                     "progress.md": "Batch round paused. Awaiting a deadline."}
        for name, addition in additions.items():
            with (task / name).open("a", encoding="utf-8") as f:
                f.write("\n" + addition + "\n")
        before = {name: (task / name).read_bytes() for name in additions}
        self.assertEqual(self.call(), state)
        self.call("--new", "Other", fail=True)
        self.assertEqual(self.call(PLAN_ID=state["PLAN_ID"]), state)
        self.assertEqual(before, {name: (task / name).read_bytes() for name in additions})

    def test_multiple_plans_require_binding(self):
        a = self.call("--new", "Alpha")
        b = self.call("--new", "Bravo", "--separate")
        self.assertNotEqual(a["PLAN_ID"], b["PLAN_ID"])
        self.call(fail=True)
        self.call(PLAN_ID="missing", fail=True)
        for item in (a, b):
            self.assertEqual(self.call(PLAN_ID=item["PLAN_ID"]), item)
        self.call("--new", "Charlie", "--separate", PLAN_ID=a["PLAN_ID"], fail=True)

    def test_root_pin_applies_to_the_initializer_too(self):
        target = self.root.parent / "target"
        target.mkdir()
        self.call("--new", "Test", fail=True, PWF_PLAN_ROOT="../target")
        state = self.call("--new", "Test", PWF_PLAN_ROOT=str(target))
        self.assertEqual(Path(state["directory"]).parent, target / ".planning")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_legacy_and_invalid_files(self):
        state = self.call("--new", "Example")
        skill = Path(state["skill"]).parent
        with tempfile.TemporaryDirectory() as tmp:
            self.root = Path(tmp).resolve()
            subprocess.run(["/bin/sh", str(skill / "scripts/init-session.sh")],
                           cwd=self.root, env=CLEAN, check=True, capture_output=True)
            self.assertIsNone(self.call()["PLAN_ID"])
            task = self.root / "task_plan.md"
            task.write_text("no phases")
            self.call(fail=True)
            self.assertEqual(task.read_text(), "no phases")

    def test_reject_linked_plan_files_and_directory(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        link = self.root / ".planning"
        link.symlink_to(outside, target_is_directory=True)
        self.call("--new", "Test", fail=True)
        self.assertEqual(list(outside.iterdir()), [])
        link.unlink()
        folder = Path(self.call("--new", "Test")["directory"])
        item = folder / "progress.md"
        item.unlink()
        item.symlink_to(folder / "findings.md")
        self.call(fail=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
