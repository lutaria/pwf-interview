"""Resolve, validate, or initialize a named interview via an installed PWF."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


FILES = ("task_plan.md", "findings.md", "progress.md")
TOOLS = ("resolve-plan-dir.sh", "init-session.sh", "check-complete.sh")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def installed_skill():
    home = Path.home()
    override = os.getenv("PWF_SKILL_DIR")
    candidates = [Path(override)] if override else [
        home / ".agents/skills/planning-with-files",
        Path(os.getenv("CODEX_HOME") or home / ".codex") / "skills/planning-with-files",
    ]
    for path in candidates:
        if path.is_absolute() and (path / "SKILL.md").is_file():
            require(all((path / "scripts" / tool).is_file() for tool in TOOLS),
                    "Incomplete PWF installation: " + str(path))
            return path.resolve()
    raise ValueError("Install planning-with-files or set PWF_SKILL_DIR to its trusted absolute directory.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--new", metavar="TITLE", help="Create a saved interview in an empty workspace")
    parser.add_argument("--separate", action="store_true", help="Allow a distinct new task alongside an existing plan")
    args = parser.parse_args()
    require(not args.separate or args.new, "--separate requires --new TITLE.")
    require(os.getenv("PLANNING_DISABLED") != "1", "Planning is disabled for this process.")
    root = Path(os.getenv("PWF_PLAN_ROOT") or Path.cwd())
    require(root.is_absolute() and root.is_dir() and root.resolve() == root,
            "Use a physical, absolute project directory for PWF_PLAN_ROOT.")
    skill = installed_skill()
    plans = root / ".planning"
    require(not plans.is_symlink() and (not plans.exists() or plans.is_dir()),
            "The planning directory must be a real directory in the project.")
    env = dict(os.environ, PWF_SKILL_DIR=str(skill), PATH="/usr/bin:/bin")
    pin = env.get("PLAN_ID", "")

    def run(tool, *arguments):
        proc = subprocess.run(["/bin/sh", str(skill / "scripts" / tool), *arguments],
                              cwd=root, env=env, capture_output=True, text=True)
        require(proc.returncode == 0, (proc.stderr or proc.stdout or tool + " failed").strip())
        return proc.stdout.rstrip("\n")

    def selected():
        if not env.get("PLAN_ID"):
            ambiguous = run(TOOLS[0], "--check-ambiguity")
            require(not ambiguous, "Multiple plans. Select the task with PLAN_ID.")
        answer = run(TOOLS[0])
        if answer:
            path = Path(answer)
            require(path.parent == plans and not path.is_symlink() and path.is_dir()
                    and (not env.get("PLAN_ID") or env["PLAN_ID"] == path.name),
                    "PWF returned an unexpected task directory.")
            return path
        require(not env.get("PLAN_ID"), "PWF could not resolve the requested PLAN_ID.")
        pointer = plans / ".active_plan"
        require(not (pointer.is_symlink() or pointer.exists() or any(plans.glob("*/task_plan.md"))),
                "Unresolved PWF selection. Inspect the saved plans before continuing.")
        if any((root / name).exists() or (root / name).is_symlink() for name in FILES):
            return root
        return None

    def validate(path):
        for name in FILES:
            item = path / name
            require(item.is_file() and not item.is_symlink() and item.stat().st_nlink == 1,
                    "Missing, linked or nonregular PWF file: " + str(item))
        run(TOOLS[2], "--validate", str(path / FILES[0]))

    folder = selected()
    if folder:
        validate(folder)
    if args.new is not None:
        title = args.new.strip()
        require(title and not title.startswith("-") and title.isprintable(), "Use a single plain task title.")
        require(not pin, "PLAN_ID is already set. Preserve the bound task.")
        require(folder is None or args.separate, "A plan already exists. Resume it or explicitly use --separate.")
        # The initializer owns slug generation and publishes .active_plan.
        output = run(TOOLS[1], title)
        ids = [line.partition("=")[2] for line in output.splitlines() if line.startswith("PLAN_ID=")]
        require(len(ids) == 1 and ids[0], "Inspect the initialized task before retrying. No unique ID returned.")
        env["PLAN_ID"] = ids[0]
        folder = selected()
        validate(folder)
    print(json.dumps({
        "state": "ready" if folder else "empty", "skill": str(skill / "SKILL.md"),
        "root": str(root), "directory": str(folder) if folder else None,
        "PLAN_ID": folder.name if folder and folder != root else None,
    }, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
