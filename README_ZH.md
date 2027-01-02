# Mainline Skill · 项目主线与开放长跑技能

[English](README.md) | **简体中文**

[![版本](https://img.shields.io/github/v/release/JinPLu/mainline-skill?label=%E7%89%88%E6%9C%AC&color=111827)](CHANGELOG_ZH.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![支持平台](https://img.shields.io/badge/%E6%94%AF%E6%8C%81%E5%B9%B3%E5%8F%B0-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity%20%C2%B7%20Cursor%20%C2%B7%20OpenCode-2563EB)](#快速开始)

**和前沿模型一起定清项目主线，再把开放空间的多小时与过夜探索干净交出去，不缩水、不跑偏、不堆弱模型脚手架。**

本仓库提供主线推进层的两个技能与极薄常驻底盘，支持 Claude Code、Codex、Antigravity、Cursor 与 OpenCode：

- **`mainline-discuss`** — 以锋利同事的方式同步讨论方向、贡献与路线取舍，把已定内容收在一屏可读的 `docs/project/MAINLINE.md` 中。
- **`mainline-run`** — 吸收原 `long-run`，承接开放空间的多小时与无人值守长跑（有无 `docs/project/MAINLINE.md` 均可使用）：出发前只读对齐、不可变 `TASK.md` 任务契约、启动即创建/续写并随产出落盘的增量 `MORNING_REPORT.md` 与底部 **Handoff** 接力、异步非阻塞同行 CLI 复核，以及离线启动预检脚本 `scripts/check_goal.py`。

## 整体架构：双仓四技能

本仓库与 [**Clear-Eyed Skills**](https://github.com/JinPLu/clear-eyed-skills) 共同构成“双仓四技能 + 薄全局底盘”协作体系：

```text
+-------------------------------------------------------------------------------+
|  Standing Global Policy (policy/global.md, <=220 words)                       |
|  Read-only review precedence | Primary-text paper checks | 4-skill router     |
+-------------------------------------------------------------------------------+
                                        |
                   +--------------------+--------------------+
                   v                                         v
+-------------------------------------+   +-------------------------------------+
|  Progress Layer (this repo)         |   |  Verification Layer                 |
|  mainline-skill                     |   |  clear-eyed-skills                  |
|                                     |   |                                     |
|  - mainline-discuss                 |   |  - clear-eyed-reading               |
|    Settle direction & trade-offs    |   |    2-min quick read, deep read &    |
|    (sole writer of MAINLINE.md)     |   |    primary-text paper audit         |
|                                     |   |                                     |
|  - mainline-run                     |   |  - clear-eyed-review                |
|    Open-space multi-hour/overnight  |   |    Strictly read-only PR, plan,     |
|    runs (with or without MAINLINE)  |   |    budget & project audit           |
+------------------+------------------+   +------------------+------------------+
                   | read/write (discuss only)               | read-only
                   +--------------------+--------------------+
                                        v
                docs/project/MAINLINE.md  (shared project memory)
```

| 仓库 | 技能 | 职责边界 | `docs/project/MAINLINE.md` 权限 |
| --- | --- | --- | --- |
| 本仓（推进层） | `mainline-discuss` | 同步定方向、锚贡献、做路线取舍并维护主线页 | 唯一维护者（读 / 写） |
| 本仓（推进层） | `mainline-run` | 开放空间多小时与过夜运行、交付 `MORNING_REPORT.md` | 只读（无该文件也可直接运行） |
| [Clear-Eyed Skills](https://github.com/JinPLu/clear-eyed-skills)（核验层） | `clear-eyed-reading` | 论文两分钟速读、按需复现级精读与一手原文近邻核验 | 只读 |
| [Clear-Eyed Skills](https://github.com/JinPLu/clear-eyed-skills)（核验层） | `clear-eyed-review` | 严格只读的代码、方案、预算与跨会话全局复查 | 只读 |

## 它能帮你做什么

- **面向前沿模型，去掉弱模型脚手架。** 依据 Anthropic、OpenAI 与 Google 官方指南精简：移除预设多步路线清单、固定转向次数、每轮硬填槽位、`MAINLINE.md` 字数行数硬卡导致的措辞折腾，以及单轮讨论自动拉起子代理，让强模型把注意力花在真实证据上。
- **你定目标，Agent 验证与权衡（`mainline-discuss`）。** 问题、洞见、贡献、已批下一步与否决原话只按你的话改；证据只更新对应实测条件下的判断状态，绝不跨条件乱判证伪。锚定真实瓶颈、先测最简免训练上限、通过 `clear-eyed-reading` 核查近邻论文一手原文，像锋利同事一样直接交流。
- **开放空间执行，不缩水、随时可交付（`mainline-run`）。** 吸收原 `long-run`，无论项目有没有 `docs/project/MAINLINE.md` 均可直接使用。出发前保持只读对齐，在**执行期不可变的 `TASK.md`** 中只锁死真实目标、完整分母标准、硬边界与无条件截止时间，把方法、实验顺序和证据驱动转向完全交给模型。执行一开始、展开探索前就先创建或续写 `MORNING_REPORT.md`，每次计算产出证据时把阶段结果与原始产物一并落盘，并在底部同步维护 **Handoff** 接力块；附带离线启动预检 `scripts/check_goal.py`（超 800 字符告警、≥4,000 字符报错）与精简宿主说明 `references/hosts.md`。
- **严格非阻塞的同行复核。** 单轮主线讨论从不自动拉起子代理。长跑中的隔离只读同行 CLI 复核（`references/peer-cli.md`）仅在可用、获准且在剩余窗口内异步执行时启用；遇到无头环境、无权限或超时则立即跳过，由执行者亲自核对原始文件并在晨报披露缺口，绝不卡死交付。
- **全局底盘兜底只读复查优先。** 即使在默认省略技能描述的宿主（如 Codex）上，混合“复查并修复/提交/启动”的请求本轮也会保持严格只读，等你下一轮确认后再动手。

## `docs/project/MAINLINE.md` 长什么样

方向待选和已选都用两张表收在一屏内，长记录分流到同目录 `DECISIONS.md`（超出一屏时 `doctor` 会给出非阻塞提示）：

> **主线**<br>
> **状态**：已选 2026-12-22：“就做这个，维护者缺的不是更多意见，是知道哪条该停下来。” · **模式**：研究
>
> **问题**：审查意见很多，维护者分不清哪条值得停下合并。<br>
> **洞察**：很多坏改动不是没人看见，而是有人提对了疑问，却没人把它当成停下的理由。
>
> | 贡献槽位 | 新做还是复用 | 谁用来做什么 | 公开指标（可运行？） |
> | --- | --- | --- | --- |
> | 评测基准 | **新**：关联疑问与回滚原因的样本 | 维护者验证提醒效果 | 固定提醒率下的召回率（未核） |
> | 运行框架 | 复用公开 PR 解析工具 | 研究者回放审查 | 40 个仓库的回滚率对比（已跑通） |
> | 数据基建 | 复用仓库历史 | 标注者核对原始讨论 | 事件匹配率（未核） |
> | 训练策略 | 复用现成模型，无新增训练 | 研究者跑基线 | 无需训练 |
> | 模型与接口 | 复用原生打分接口 | 维护者对照排序 | 接口回放（未核） |
>
> **近邻工作**：公开 PR 审查基准只评意见有用性，不测拦下回滚的召回率（已核原文）。<br>
> **什么算好想法**：“我在意的是维护者真正头疼的事，不是能不能刷出一个干净的数。”
>
> | 判断（最要紧的在前） | 状态 | 证据与条件 | 倒了会怎样 |
> | --- | --- | --- | --- |
> | 审查时提的疑问，说中了后来回滚的原因 | 未验 | 还没有 | 洞察不成立 |
> | 有疑问的改动更常被回滚 | 成立 | 40 个公开仓库中为两倍 | 疑问只是噪声 |
> | 这不是改动大小或仓库造成的 | 未验 | 还没有 | 改为研究大改动 |
>
> **下一步** — **到手**：100 个回滚改动的判读表 · **判断与判据**：验第一条，对上一半以上继续 · **锁死范围**：含逻辑与安全类疑问 · **花费**：两人半天，不用 GPU。
>
> **已排除**：只做命名类意见（“代码审查能缩小到‘命名’吗？”）。

## 快速开始

在 Codex 中可用 `$mainline-discuss` / `$mainline-run`，在 OpenCode 中可用 `@mainline-discuss` / `@mainline-run`，在 Claude Code 或 Antigravity 中可用 `/mainline-discuss` / `/mainline-run` 直接指定技能。[Codex CLI](https://learn.chatgpt.com/docs/build-skills) 默认不在初始目录展示技能描述。

只需要 `bash` 和 `python3`，无其他依赖。

```sh
git clone https://github.com/JinPLu/mainline-skill.git
cd mainline-skill
./install.sh claude codex    # 也可以是 agy、cursor、opencode 或 all
```

使用示例：

```text
# 方向讨论
/mainline-discuss 读一下项目记录和现有结果，告诉我真正卡住的瓶颈是什么，再比较目前几条候选路线

# 过夜开放空间长跑（有无 docs/project/MAINLINE.md 均可）
/mainline-run 对齐今晚到明早七点的过夜运行，锁死全分母标准并起草 TASK.md
```

### 从旧版 `mainline` / `long-run` 升级

原单个 `mainline` 技能已拆分为 `mainline-discuss` 与 `mainline-run`，原 `long-run` 已并入 `mainline-run`。

```sh
git pull && ./install.sh refresh
```

- 安装或执行 `refresh` 时，安装器会自动安全清理经校验未改动的旧版受管 `mainline`（匹配 `.mainline-sha256`、本地发布标签或受管软链）与 `long-run`（匹配 `.long-run-files.json` 或受管软链）目录。
- 任何带本地修改或未标记的旧目录都会原样保留（并由 `./install.sh doctor` 提示），同目录的 `clear-eyed-*` 技能绝不会被触碰。
- Cursor 用户请同步运行 `./install.sh policy --clipboard`，将 `Settings → Rules → User Rules` 中的旧标记区块替换为新版。

### 会装上什么

| 内容 | 装到哪里 | 作用 |
| --- | --- | --- |
| [`mainline-discuss`](skills/mainline-discuss/SKILL.md) | `<宿主技能目录>/mainline-discuss/` | 同步讨论方向、贡献与维护 `MAINLINE.md`。 |
| [`mainline-run`](skills/mainline-run/SKILL.md) | `<宿主技能目录>/mainline-run/` | 多小时/过夜开放执行、预检脚本 `scripts/check_goal.py`、宿主说明 `references/hosts.md` 与隔离复核 `references/peer-cli.md`。 |
| [常驻约定](policy/global.md) | 宿主全局规则文件的标记区块 | 常驻生效：核心不变量、只读复查优先与四技能路由。 |

> **安装前请先看一遍常驻约定。** 它会作用于该宿主上的所有项目（包含默认中文回复）。可以先改 [`policy/global.md`](policy/global.md) 再安装，或仅复制技能目录。

| 宿主 | 名称 | 技能目录 | 全局规则文件 |
| --- | --- | --- | --- |
| Claude Code | `claude` | `~/.claude/skills/` | `~/.claude/CLAUDE.md` |
| Codex | `codex` | `~/.agents/skills/` | `~/.codex/AGENTS.md` |
| Antigravity | `agy` | `~/.gemini/config/skills/` | `~/.gemini/GEMINI.md` |
| Cursor | `cursor` | `~/.cursor/skills/` | 运行 `./install.sh policy --clipboard`，粘贴到 `Settings → Rules → User Rules` |
| OpenCode | `opencode` | `~/.config/opencode/skills/`（`$XDG_CONFIG_HOME/opencode/skills/`） | `~/.config/opencode/AGENTS.md` |

安装器只操作 `mainline-discuss`、`mainline-run`、可确认未改动的旧版受管 `mainline` / `long-run` 目录，以及全局规则文件中标记区块（`<!-- MAINLINE_GLOBAL_START -->` ... `<!-- MAINLINE_GLOBAL_END -->`）内的内容。写入前统一预检并在失败时跨宿主回滚；复制安装通过 `.mainline-sha256` 校验目录完整性，使用 `--force` 覆盖前请先备份本地改动。

<details>
<summary>更新、软链接、检查与卸载</summary>

```sh
git pull && ./install.sh refresh        # 更新已装宿主并平滑清理受管旧版 mainline/long-run
./install.sh --link all                 # 用软链接安装两个技能，跟随本仓库
./install.sh doctor                     # 检查各宿主，当前目录有 docs/project/ 时一并检查
./install.sh doctor --project PATH      # 检查各宿主和指定项目
./install.sh uninstall claude           # 移除两个技能和标记区块
```

`doctor` 全程只读，检查两个技能、全局策略区块、残留旧版目录，以及 `docs/project/MAINLINE.md` / `README.md` 中的本地链接。

</details>

## 为什么由你定目标、模型管探索

Anthropic 报告指出，前沿模型在界定清楚的实验上已接近或超过熟练人类，但[选择目标的判断差距依然显著](https://www.anthropic.com/institute/recursive-self-improvement)；同时[自动化科研实证](https://alignment.anthropic.com/2026/automated-w2s-researcher/)表明，只要评价标准与边界可靠，开放自主探索明显优于预先写死的固定流程。因此由人守住问题、洞见、贡献与硬边界，把边界内的方法探索交还给模型。

## 更多信息

查看[更新日志](CHANGELOG_ZH.md)、[Clear-Eyed Skills](https://github.com/JinPLu/clear-eyed-skills)、[贡献指南](CONTRIBUTING.md)、[安全说明](SECURITY.md)与 [MIT 开源协议](LICENSE)。
