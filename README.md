# PWF Interview

A Codex skill for working out requirements and software designs with the person who will use them. Interview one decision at a time or collect independent questions in a batch. Resume the conversation from an existing [Planning with Files](https://github.com/OthmanAdi/planning-with-files) task.

## 快速使用

在项目的普通 Codex 会话里输入 `$pwf-interview`，从列表中选择 **PWF Interview**，再描述你希望解决的问题。默认逐题讨论，随时可以改成批量提问。

```text
$pwf-interview 帮我设计离线报表导出。逐个问题跟我确认，把方案保存到 PWF，先不实施。
```

- **批量提问** — “先查现有实现，把剩余的独立问题一次问完。”
- **恢复访谈** — “继续上次的报表导出方案，先读计划，已确认的选择不用再问。”
- **只讨论** — “这次只在聊天里讨论，不写文件。”
- **交给实施** — 确认方案后，明确要求按照同一个 PWF 任务实施并验证。

## What a round looks like

Suppose a report must be ready at 08:00. The existing export job sometimes runs late. A useful first question is “If today's figures are incomplete at 08:00, should the dashboard show yesterday's dated report or wait for fresh data?” That answer affects scheduling, what the reader sees and which failure case to test.

The skill records an unanswered choice in `task_plan.md`, research and design tradeoffs in `findings.md`, and the last checkpoint in `progress.md`. After an interruption it reloads those files before probing the next decision. No second brief or background service is required.

## Install on macOS or Linux, including WSL

Use Python 3.9 or newer and a personal installation of Planning with Files. Follow [PWF's Codex setup](https://github.com/OthmanAdi/planning-with-files/blob/v3.37.1/docs/codex.md) on the machine running Codex. For automatic context and progress reminders, review and enable the upstream hooks once. This skill never installs hooks or changes trust settings.

From this checkout, use a fresh destination. The commands below leave an existing installation alone.

```sh
git clone https://github.com/lutaria/pwf-interview.git
cd pwf-interview
dest="$HOME/.agents/skills/pwf-interview"
mkdir -p "$HOME/.agents/skills"
mkdir "$dest" && cp -R skills/pwf-interview/. "$dest/"
```

Open a new Codex chat in the project and type `$pwf-interview`. The existing `/plan` command and `$planning-with-files` remain independent. Use a writable session to save plans. A chat-only interview also works without file access.

## Storage and verification

The [bridge](skills/pwf-interview/scripts/plan.py) locates PWF in the personal skills directory or Codex home. Set `PWF_SKILL_DIR` to a trusted absolute PWF directory for another installation. It calls the existing resolver, initializer and validator. It writes only when called with `--new`. PWF controls task IDs and the `.planning/<id>/` layout.

- For concurrent tasks set `PLAN_ID` in the host environment before starting the chat. A shell variable set in one tool call cannot affect the host's hooks.
- `PWF_PLAN_ROOT` selects an existing physical project directory. When several tasks exist, the bridge asks for an explicit selection.
- Review the plan before starting implementation. A valid file format alone says nothing about whether the proposed work is complete.
- Keep secrets out of planning records. Hook previews may enter the model context. Avoid committing private plans.

From the checkout, exercise the bridge in temporary projects with a real PWF installation. The second command runs the seven upstream hook handlers directly. Use only a hook directory you trust.

```sh
python3 -IB tests/test_plan.py
PWF_TEST_HOOKS="$HOME/.codex/hooks" python3 -IB tests/test_hooks.py
```

These checks cover selection, isolation, persistence, validation and hook output. They do not run a language model or change Codex settings. Tested with PWF 3.32.1 on WSL and 3.37.1 on macOS.

## Design

[Interview rules](skills/pwf-interview/references/interview.md) and the [software guide](skills/pwf-interview/references/disciplines/software.md) are independently written adaptations of the interview and technical walkthrough methods in OpenAI's Plan workflow. The official Plan plugin is optional. Planning with Files remains a separate upstream dependency.
