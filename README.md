# PWF Interview

**English** · [Simplified Chinese](README.zh-CN.md)

PWF Interview is a Codex skill that turns open questions about requirements and software design into a plan you can review. It saves decisions as you go in the three files managed by [Planning with Files (PWF)](https://github.com/OthmanAdi/planning-with-files). Start a new chat and pick up at the next unanswered question.

## Try an interview

In a regular Codex chat, select `$pwf-interview` and describe the outcome you want. The skill follows your language and asks one question at a time by default.

```text
$pwf-interview Design a daily report export that must be ready by 08:00.
Save the plan in PWF and stop for review before implementing anything.
```

Suppose the export sometimes runs late. A question that changes the design is **“If today's data is incomplete at 08:00, should readers see yesterday's report with its date, or wait for today's figures?”**

If you choose the last complete report, the design needs a saved copy and a visible date. The plan should also include a test that delays today's export and checks what readers see at 08:00.

| To do this | Tell Codex |
| --- | --- |
| Ask in batches | “Check the existing code, then ask the remaining independent questions together.” |
| Resume in a new chat | “$pwf-interview Resume the report export plan. Start with the first open decision.” |
| Discuss without saving | “Keep this interview in chat. Don't write files.” |
| Hand off an approved plan | “Use the same PWF task to implement the agreed design and run the checks.” |

## Install

For saved interviews, use Python 3.9 or later and a personal installation of PWF on macOS or Linux, including WSL. Follow [PWF's Codex setup](https://github.com/OthmanAdi/planning-with-files/blob/v3.37.1/docs/codex.md) on the machine running Codex. For a remote WSL session, install both skills inside WSL.

PWF Interview reuses the PWF hooks you have enabled. Review and enable them once if you want automatic reminders. Installing this skill leaves hook registrations and trust settings unchanged.

For a first install, run these commands in a terminal. The copy step skips an existing installation.

```sh
git clone https://github.com/lutaria/pwf-interview.git
cd pwf-interview
dest="$HOME/.agents/skills/pwf-interview"
mkdir -p "$HOME/.agents/skills"
mkdir "$dest" && cp -R skills/pwf-interview/. "$dest/"
```

Open a new Codex chat in your project and select **PWF Interview**. Use a writable session to save a plan. The official Plan plugin is optional. You can still use `/plan` and `$planning-with-files` independently.

## How a saved interview works

The skill reads the selected PWF task before asking more questions. When a decision changes, it updates the affected parts of the plan. The same task carries through to implementation.

| PWF file | What the interview records |
| --- | --- |
| `task_plan.md` | Goal, next question, confirmed decisions and reasons |
| `findings.md` | Requirements, evidence, design alternatives and tradeoffs |
| `progress.md` | Interview mode, last checkpoint and where to resume |

The [Python helper](skills/pwf-interview/scripts/plan.py) calls PWF's own scripts to select, initialize and validate plans. It creates a plan only with `--new`. PWF assigns the task ID and manages `.planning/<id>/`.

- If multiple plans exist, choose one explicitly. For concurrent sessions, set `PLAN_ID` in the host environment before starting Codex so the hooks use the same task.
- To use a different project root, set `PWF_PLAN_ROOT` to its absolute, physical directory path. To use a custom PWF installation, set `PWF_SKILL_DIR` to its trusted absolute path.
- Keep secrets out of the files. Hook previews can enter the model context. Review private plans before committing project files.

## Verify the installation

Run these commands from the cloned repository. The tests use temporary projects and a real PWF installation. The second command runs all seven upstream hook handlers directly, so use a hook directory you trust.

```sh
python3 -IB tests/test_plan.py
PWF_TEST_HOOKS="$HOME/.codex/hooks" python3 -IB tests/test_hooks.py
```

The tests cover plan selection, isolation, persistence, validation and hook output. They run without a language model and leave Codex settings unchanged. All eight tests passed with PWF 3.37.1 on macOS and WSL. The suite also passed with PWF 3.32.1 on WSL.

## Design notes

The [interview guide](skills/pwf-interview/references/interview.md) explains how to choose the next question and when to stop. The [software design guide](skills/pwf-interview/references/disciplines/software.md) shows how to compare alternatives using the same success and failure cases. Both are independently written adaptations of methods from OpenAI's Plan workflow.
