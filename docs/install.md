# 安装与试用 · Installation

[中文首页](../README.md) · [English overview](../README.en.md) · [场景示范 / Sample](before-after.md)

## 1　选择包 / Pick one

| 文件 / Artifact | 用途 / Purpose |
|---|---|
| scene-to-shot-kit-1.0.0-rc.2.zip | 完整工程，含试装、自动测试和打包器。Full source with demo, tests and packaging. |
| scene-to-shot-1.0.0-rc.2.zip | 仅技能目录，含指南、脚本和案例。Skill folder only, including guides, scripts and examples. |
| SHA256SUMS | 两个 ZIP 的校验值。Checksums for both archives. |

解压前可把本机 SHA-256 与校验单同名行比对。若两个包都在同一目录，在 macOS 上可运行以下命令。校验值只能确认字节相符，来源仍需自己核对。

Compare the SHA-256 of each download with its entry in the checksum list. With both ZIPs and the list together, use this on macOS, or use `sha256sum -c SHA256SUMS` on Linux. A matching digest checks integrity. Verify the source separately.

~~~bash
shasum -a 256 -c SHA256SUMS
~~~

## 选择使用方式 / Choose a workflow

| 使用方式 / Workflow | 操作 / How to start |
|---|---|
| 本地工具 / Standalone tools | 在完整项目根目录运行 `python3 -B scene-to-shot/scripts/plan.py scene-to-shot/examples/plan.json --json`。只需 Python 3.9+。No AI client or API key required. |
| Codex | 按下方第 2 或 3 节安装到项目，再按第 4 节检查。Follow sections 2 or 3, then check discovery in section 4. |
| Gemini CLI | 支持项目内的 `.agents/skills/`。用户级目录为 `~/.agents/skills/scene-to-shot/`，可能被多个客户端读到。选择一个范围，运行 `gemini skills list`。Choose one scope and check the list. A user install can affect multiple clients. |
| Claude Code | 按客户端文档将完整技能目录放在项目的 `.claude/skills/scene-to-shot/`，用 `/scene-to-shot` 调用。Project path per client documentation. Not tested here. |
| 其他助手 / Other assistants | 如支持文件读取，指定 [SKILL.md](../scene-to-shot/SKILL.md) 并保留相邻目录。Point the assistant at the entry file and keep its supporting folders accessible. |

不同客户端的安装目录、调用方式和脚本权限可能不同。只选一种安装方式，先检查同名技能。Only install in a scope you trust. Check for an existing copy first. Reading a skill and running its scripts can require different permissions.

## 2　演示与项目安装 / Try the full kit

在解压后有 README.md 和 tools 的目录运行。先试第一行。第二行示范把技能安装到已存在的相邻项目，请把路径换成自己的项目。第三行从已安装副本核算示例。项目不能位于工具包内部。

Run from the extracted folder containing README.md and tools. The first command uses temporary storage. For a persistent install, replace the example path in the next two commands with an existing project outside the kit. Python 3.9+ is sufficient. On Windows use `py -3` if needed.

~~~bash
python3 -B tools/demo.py
python3 -B tools/demo.py --project "../My Film"
python3 -B "../My Film/.agents/skills/scene-to-shot/scripts/plan.py" "../My Film/.agents/skills/scene-to-shot/examples/plan.json" --json
~~~

第一行应显示 PASS 和 CAUGHT，第二行最后显示 READY。第三行应得 720 帧、30 秒、3300.00 元和空的 issues。若项目已在团队仓库内，请先考虑这份项目内安装是否要由团队共享。

Expect PASS and CAUGHT, then READY on installation. The installed planner returns 720 frames, 30 seconds, 3300.00 CNY and an empty issues array. Project installs sit inside your project and may be visible to its version control.

## 3　精简单包 / Manual alternative

仅用单包时，解压后将整个 scene-to-shot 文件夹放进目标项目的 .agents/skills/。最终目录应如下。不要把整套工程复制进去。已有同名安装先检查本地修改，保留备份。

For the smaller ZIP, copy the extracted scene-to-shot folder into .agents/skills/ in your project. Keep this layout and check for an existing version before copying.

~~~text
My Film/
└── .agents/
    └── skills/
        └── scene-to-shot/
            ├── SKILL.md
            ├── LICENSE
            ├── agents/
            ├── examples/
            ├── references/
            ├── scripts/
            └── templates/
~~~

## 4　Codex 项目验证 / Check discovery in Codex

用 Codex 打开目标项目，在技能选择器里找 scene-to-shot，输入下列一条请求。若未显示，检查是否多套了一层目录、项目是否可信、同名技能是否重复或被禁用，必要时重启客户端。不要为陌生项目放宽信任设置。

Open the target project in Codex, look for scene-to-shot in the skill picker and try one of these prompts. If absent, check folder nesting, duplicate names, disabled skills and project trust. Restart if needed. Only trust projects you recognize.

> 用 $scene-to-shot 读随附的《送修单》，只用一个机位拍，怎么让观众仍然看清交接发生了？

> Use $scene-to-shot to stage the included repair shop scene from a single camera position. How will the audience know who opens up tomorrow? Answer in English.

检查回答有没有指出钥匙落点、签字视线和看不清时的备选方案。创作输出随模型变化。The response should address the key, a clear view of the signature and a fallback if the writing is illegible. Creative wording varies by model.

### 本机验收记录 / Local discovery check

在独立的临时项目用 Codex CLI 0.177.4 查询技能清单。安装前匹配 0 个，安装后匹配 1 个，作用域 repo、状态 enabled，移出目录后恢复 0 个。此检查覆盖项目发现和撤回。模型是否会自动选中技能需按实际请求另测。

A clean project check with Codex CLI 0.177.4 returned zero matches before installation, one enabled repo skill after installation and zero after moving the folder out. This checks discovery and removal. Automatic model selection depends on the request and was not tested here.

另用 Gemini CLI 0.55.1 在隔离的临时用户目录离线检查。放入技能前、放入后、移出后，`gemini skills list` 中启用的 scene-to-shot 数量依次为 0、1、0。只核验发现与移除，没有调用生成模型。

Gemini CLI 0.55.1 listed zero, one and zero enabled copies of scene-to-shot before, during and after a temporary user installation in an isolated home directory. This offline check covered discovery and removal only.

## 5　升级与撤回 / Update or undo

安装器遇到同名目录会停止。先把旧版整个移到技能搜索范围外的备份位置，再装新版。若要撤回，把刚装的目录移出搜索范围，再按原路径放回备份。安装中断时也先检查残留目录。无需删除上层 .agents 或其他技能。

The installer refuses to replace a named directory. Move the existing folder to a backup outside skill search paths before upgrading. To roll back, move the new folder aside and restore the backup to its original path. Inspect partial folders after interruptions. Leave sibling skills and their parent directories intact.
