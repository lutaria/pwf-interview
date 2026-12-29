# PWF Interview

[English](README.md) · **简体中文**

PWF Interview 是一个用于需求访谈和软件设计的 Codex 技能。它会和你逐步确认影响方案的关键问题，把结论随时写入 [Planning with Files（PWF）](https://github.com/OthmanAdi/planning-with-files) 管理的三个文件。下次打开新会话时，可以从上次没问完的地方继续。

## 试一次访谈

在普通 Codex 会话里选择 `$pwf-interview`，然后描述你想实现的目标。技能会使用你的语言，默认一次问一个问题。

```text
$pwf-interview 帮我设计每日报表导出功能，报表每天早上 08:00 前要能看到。
把方案保存到 PWF，先交给我评审，暂不实施。
```

假设现有导出任务偶尔会延迟，有个问题会直接影响设计。**“如果到了 08:00 当天的数据还不完整，用户应该先看到标注日期的上一份完整报表，还是等当天的数据准备好？”**

如果你选择先展示上一份完整报表，系统就需要保留这份报表，并在页面上清楚标明日期。验收时还要模拟当天导出延迟，检查用户在 08:00 实际看到的内容。

| 想做什么 | 可以这样说 |
| --- | --- |
| 改成批量提问 | “先查现有代码，再把剩下互不依赖的问题一次问完。” |
| 在新会话中继续 | “$pwf-interview 继续上次的报表导出方案，从第一个待确认的决定开始。” |
| 只讨论，不保存 | “这次只在聊天里讨论，不写文件。” |
| 评审通过后实施 | “沿用同一个 PWF 任务，按照确认的方案实施并验证。” |

## 安装

要保存访谈记录，请在 macOS 或 Linux（包括 WSL）上准备 Python 3.9 或更高版本，并按 [PWF 的 Codex 安装指南](https://github.com/OthmanAdi/planning-with-files/blob/v3.37.1/docs/codex.md) 完成个人安装。两个技能都要装在运行 Codex 的环境里。如果你远程连接 WSL，请在 WSL 内安装。

PWF Interview 复用已启用的 PWF Hooks。如果需要自动恢复上下文和提醒进度，请在首次配置 PWF 时检查并启用这些 Hooks。安装本技能会保留现有的 Hooks 注册和信任设置。

首次安装时，在终端运行以下命令。如果目标目录已经存在，复制步骤会跳过，原有安装会保留。

```sh
git clone https://github.com/lutaria/pwf-interview.git
cd pwf-interview
dest="$HOME/.agents/skills/pwf-interview"
mkdir -p "$HOME/.agents/skills"
mkdir "$dest" && cp -R skills/pwf-interview/. "$dest/"
```

在项目中新建一个 Codex 会话，选择 **PWF Interview**。要保存方案，请使用有写入权限的会话。官方 Plan 插件为可选项，`/plan` 和 `$planning-with-files` 仍可单独使用。

## 如何保存和恢复访谈

继续访谈时，技能会先读取选定的 PWF 任务。你改变决定后，它会更新方案中受影响的部分。进入实施阶段后，仍然沿用同一个任务。

| PWF 文件 | 访谈中记录的内容 |
| --- | --- |
| `task_plan.md` | 目标、下一个待确认的问题、已确认的决定及原因 |
| `findings.md` | 需求、调研依据、候选方案和取舍 |
| `progress.md` | 访谈模式、最近一次进展、下次从哪里继续 |

[Python 辅助脚本](skills/pwf-interview/scripts/plan.py) 调用 PWF 自带的脚本选择、初始化和校验计划。只有传入 `--new` 时才会新建计划。任务 ID 和 `.planning/<id>/` 目录由 PWF 管理。

- 项目中有多个计划时，请明确选择任务。并行工作时，在启动 Codex 前为相应进程设置环境变量 `PLAN_ID`，确保 Hooks 也读取同一个任务。
- 如需指定项目根目录，把 `PWF_PLAN_ROOT` 设为实际目录的绝对路径。如果 PWF 安装在其他位置，把 `PWF_SKILL_DIR` 设为可信的 PWF 技能目录绝对路径。
- Hooks 可能将文件摘要带入模型上下文。请勿在计划中写入密钥等敏感信息。提交项目文件前，检查是否包含私人计划。

## 验证安装

在克隆的仓库根目录中运行以下命令。测试会创建临时项目，使用实际安装的 PWF。第二条命令会直接执行上游的七个 Hook 处理程序，请使用你信任的 Hooks 目录。

```sh
python3 -IB tests/test_plan.py
PWF_TEST_HOOKS="$HOME/.codex/hooks" python3 -IB tests/test_hooks.py
```

测试覆盖计划选择、任务隔离、记录保存与恢复、格式校验和 Hooks 输出。测试不会调用语言模型或更改 Codex 设置。全部八项测试均已在 macOS 和 WSL 的 PWF 3.37.1 上通过，也在 WSL 的 PWF 3.32.1 上通过。

## 设计说明

[访谈指南](skills/pwf-interview/references/interview.md) 介绍了如何选择下一个问题，以及何时结束访谈。[软件设计指南](skills/pwf-interview/references/disciplines/software.md) 介绍了如何用相同的成功场景和故障场景比较不同方案。两份指南均参考 OpenAI Plan 工作流中的方法独立编写。
