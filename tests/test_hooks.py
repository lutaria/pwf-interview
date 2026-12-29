"""Optional integration checks using a reviewed, standalone PWF hook directory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BRIDGE = Path(__file__).resolve().parents[1] / "skills/pwf-interview/scripts/plan.py"
HOOKS = os.getenv("PWF_TEST_HOOKS")
EVENTS = {
    "SessionStart": ("run_sh.py", "session-start.sh"),
    "UserPromptSubmit": ("run_sh.py", "user-prompt-submit.sh"),
    "PreToolUse": ("pre_tool_use.py",),
    "PostToolUse": ("post_tool_use.py",),
    "PermissionRequest": ("permission_request.py",),
    "PreCompact": ("run_sh.py", "pre-compact.sh"),
    "Stop": ("stop.py",),
}


@unittest.skipUnless(HOOKS, "Set PWF_TEST_HOOKS to a reviewed PWF hook directory")
class HooksTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "project"
        self.root.mkdir()
        self.env = {k: os.environ[k] for k in ("HOME", "PATH", "PWF_SKILL_DIR", "CODEX_HOME") if k in os.environ}
        self.env.update({"LANG": "en_US.UTF-8", "XDG_CACHE_HOME": temp.name})
        self.hooks = Path(HOOKS).resolve(strict=True)

    def event(self, name):
        script, *args = EVENTS[name]
        payload = {"cwd": str(self.root), "hook_event_name": name, "session_id": self.root.parent.name,
                   "tool_name": "apply_patch", "stop_hook_active": False}
        result = subprocess.run([sys.executable, "-EsB", "-X", "utf8", str(self.hooks / script), *args],
                                input=json.dumps(payload), text=True, capture_output=True,
                                env=self.env, cwd=self.root, check=True, timeout=15)
        self.assertFalse(result.stderr, result.stderr)
        return json.loads(result.stdout) if result.stdout.strip() else {}

    def test_no_spurious_plan_in_empty_project(self):
        for event in EVENTS:
            with self.subTest(event=event):
                self.assertFalse(self.event(event))
        self.assertEqual(list(self.root.iterdir()), [])

    def test_resume_and_handoff(self):
        output = subprocess.check_output([sys.executable, "-IB", str(BRIDGE), "--new", "Morning report"],
                                         cwd=self.root, env=self.env, text=True, timeout=30)
        task = Path(json.loads(output)["directory"])
        plan = task / "task_plan.md"
        question = "Choose the deadline for the morning report"
        text = plan.read_text()
        section, tail = text.split("## Next Step", 1)
        plan.write_text(section + "## Next Step\n" + question + "\n\n## " + tail.split("## ", 1)[1])
        with (task / "progress.md").open("a") as log:
            log.write("\nBatch interview paused.\n")

        for event in ("SessionStart", "UserPromptSubmit", "PreToolUse"):
            context = self.event(event)["hookSpecificOutput"]
            self.assertEqual(context["hookEventName"], event)
            self.assertIn(question, context["additionalContext"])
            if event != "PreToolUse":
                self.assertIn("Batch interview paused", context["additionalContext"])
        self.assertIn("progress.md", self.event("PostToolUse")["hookSpecificOutput"]["additionalContext"])
        self.assertIn("task_plan.md", self.event("PermissionRequest")["systemMessage"])
        self.assertIn("progress.md", self.event("PreCompact")["systemMessage"])
        result = self.event("Stop")
        self.assertNotIn("decision", result)
        self.assertIn("systemMessage", result)
        self.env["PLANNING_DISABLED"] = "1"
        self.assertFalse(self.event("SessionStart"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
