# Mainline Skill · 项目主线技能

[English](README.md) | **简体中文**

[![版本](https://img.shields.io/github/v/release/JinPLu/mainline-skill?label=%E7%89%88%E6%9C%AC&color=111827)](CHANGELOG_ZH.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![支持平台](https://img.shields.io/badge/%E6%94%AF%E6%8C%81%E5%B9%B3%E5%8F%B0-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity%20%C2%B7%20Cursor-2563EB)](#快速开始)

**和你一起想清楚项目到底想给出什么，写下来，让之后的每个 AI 会话都接着它往下做。**

一个项目有多个 Agent、很多会话同时推进时，方向很容易漂：每个新会话都提出一条新主线，你否掉的想法换个名字又回来，一次实验失败就被当成推倒重来的理由。**Mainline（`mainline`）** 是一个 Agent 技能：它和你一起把方向定下来，写进一份简短的文件 `docs/project/MAINLINE.md`，之后涉及方向取舍时先读它。

## 它能帮你做什么

- **你来选，Agent 去验证。** 问题、洞察和贡献只按你的话改。它们靠哪几条判断撑着，由 Agent 在你批准的花费内去验证；证据指向更好的洞察时，它会写成提议给你。
- **否决理由留得住。** 从第一次讨论起，就用你的原话记下标准和反对意见，后面的想法都要对照它。
- **给你真正可选的方案。** 方向没定时，把两三个候选并排摆出来：一句话的洞察、社区能得到什么、和最近的工作差在哪、什么结果会放弃它。
- **回答从主线说起。** 问进展时，先说项目想给出什么，每块贡献走到哪了，哪几条判断成立、倒了、还没验，这意味着什么，再说实验细节。
- **派单前先说你能拿到什么。** 在投入算力或把阶段任务交给另一个会话/小队之前，先写明到手哪件实物或公开分数、对应哪条判断与贡献、哪些范围锁死不许缩水，以及预计花费；分不清差别的实验会直接建议不跑。
- **判断倒了，换来的是更好的想法，不是更小的。** Agent 会回到真实应用、领域里没答的问题和你自己的结果，提出价值不低于原来的替代，而不是把说法收窄或接着调参。
- **新解释可以并排比较。** 未测的候选和你的回应会保留。如果对同一批证据有了新解释，Agent 会并排列出它多解释了什么。
- **先看验证依据，再决定要不要投入。** 科研、混合项目和工程项目分别对照公开基准或真实工作负载，写明新增与复用的部分。已有工具够用时，就把精力留给下一个问题。
- **重大取舍多一份独立意见。** 复核者先看原始证据，主会话再裁决分歧。无法独立验证时会标明缺口。

## 文件长什么样

方向待选和已选时都用同样的两张表，最多 55 行，同时不超过 2,000 个可见非空白字符。下面是一个虚构项目的缩略示例。

> **主线**<br>
> **状态**：已选 2026-12-22：“就做这个，维护者缺的不是更多意见，是知道哪条该停下来。” · **模式**：研究
>
> ***想给领域什么（只按用户的话改）***<br>
> **问题**：审查意见很多，维护者分不清哪条值得停下合并。<br>
> **洞察**：很多坏改动不是没人看见，而是有人提对了疑问，却没人把它当成停下的理由。
>
> | 贡献槽位 | 唯一新做还是复用 | 谁用来做什么 | 公开指标 |
> | --- | --- | --- | --- |
> | 评测基准 | **新**：关联疑问与回滚原因的样本 | 维护者验证提醒效果 | 固定提醒率下的召回率（未核） |
> | 运行框架 | 复用公开 PR 解析工具 | 研究者回放审查 | 40 个仓库的回滚率对比（已跑通） |
> | 数据基建 | 复用仓库历史 | 标注者核对原始讨论 | 事件匹配率（未核） |
> | 训练策略 | 复用现成模型，无新增训练 | 研究者跑基线 | 无需训练 |
> | 模型与接口 | 复用原生打分接口 | 维护者对照排序 | 接口回放（未核） |
>
> **什么算好想法**：“我在意的是维护者真正头疼的事，不是能不能刷出一个干净的数。”
>
> ***靠什么撑着（随证据改）***
>
> | 判断，最要紧的在前 | 现在 | 最强的证据 | 倒了会怎样 |
> | --- | --- | --- | --- |
> | 审查时提的疑问，说中了后来回滚的原因 | 没验 | 还没有 | 洞察不成立 |
> | 有疑问的改动更常被回滚 | 成立 | 40 个仓库里是两倍 | 疑问只是噪声 |
> | 这不是改动大小或仓库造成的 | 没验 | 还没有 | 改为研究大改动 |
>
> **下一步** — **到手什么**：100 个回滚改动的判读表（无论正负都能当公开评测种子） · **判断与判据**：验第一条，对上一半以上继续 · **锁死范围**：含逻辑与安全类疑问，不缩成命名类 · **花费**：两人半天，不用 GPU。
>
> **已排除**：只做命名类意见：“代码审查能缩小到‘命名’吗？”

## 快速开始

在 Codex 中用 `$mainline`，在 Claude Code 或 Antigravity 中用 `/mainline` 可直接指定技能。[Codex CLI](https://learn.chatgpt.com/docs/build-skills) 默认在初始清单里只列名称和路径。

只需要 `bash` 和 `python3`，没有其他依赖。

```sh
git clone https://github.com/JinPLu/mainline-skill.git
cd mainline-skill
./install.sh claude codex    # 也可以是 agy、cursor 或 all
```

之后照常谈方向就会触发，也可以把 `/mainline` 放在消息开头（Codex 中用 `$mainline`）：

```text
# 方向没定
/mainline 读一下项目记录和现有结果，告诉我现在到底在押什么，再给我几个可以选的方向

# 讨论很散，需要收拢
/mainline 承接前几轮讨论，按贡献整理，把我否掉的和理由都记进去

# 长跑之后
/mainline 昨晚训练没有提升，这影响的是方向，还是只影响这次检验？
```

### 会装上什么

| 内容 | 装到哪里 | 作用 |
| --- | --- | --- |
| [技能正文](skills/mainline/SKILL.md) | 宿主的技能目录 | 寻找、质疑、敲定或更换项目方向时加载。 |
| [常驻约定](policy/global.md) | 宿主全局规则文件里的一段标记区块 | 一直生效。要求 Agent 提方向前先读主线文件，并设定通用的协作偏好。 |

> **安装前请先看一遍常驻约定。** 它是维护者自己的协作偏好，会作用于这个宿主上的所有项目，例如默认用中文回复。可以先改 [`policy/global.md`](policy/global.md) 再安装，也可以只装技能：`cp -R skills/mainline ~/.claude/skills/`。

| 宿主 | 名称 | 技能目录 | 全局规则文件 |
| --- | --- | --- | --- |
| Claude Code | `claude` | `~/.claude/skills/` | `~/.claude/CLAUDE.md` |
| Codex | `codex` | `~/.agents/skills/` | `~/.codex/AGENTS.md` |
| Antigravity | `agy` | `~/.gemini/config/skills/` | `~/.gemini/GEMINI.md` |
| Cursor | `cursor` | `~/.cursor/skills/` | 运行 `./install.sh policy --clipboard`，再粘贴到 `Settings → Rules → User Rules` |

安装器只改自己的技能目录和标记之间的内容。复制安装时会把校验值保存到 `.mainline-sha256`，旧副本则与当前源码或本地对应版本的 Git 标签比对。发现个人修改或无法确认来源时，更新和卸载都会停止。如需用 `--force` 接管并覆盖，请先在目录外备份个人修改。

<details>
<summary>更新、软链接、检查与卸载</summary>

```sh
git pull && ./install.sh refresh        # 更新已装好的宿主
./install.sh --link all                 # 用软链接安装技能，跟随本仓库
./install.sh doctor                     # 检查各宿主，当前目录有 docs/project/ 时也检查当前项目
./install.sh doctor --project PATH      # 检查各宿主和指定项目
./install.sh uninstall claude           # 移除技能和标记区块
```

`doctor` 从 `docs/project/` 下各入口页所在目录检查本地 Markdown 链接，全程只读。`MAINLINE.md` 和 `README.md` 有一份即可，两份都有就都检查。链接同目录的裁定记录时，目标路径写 `DECISIONS.md` 即可。主线页超过任一上限或不足两张表时会给出警告。

**从改名前的旧版升级：** 技能名、区块标记和项目目录都改了名。先用旧检出目录运行 `./install.sh uninstall all`，再更新并安装。Cursor 的旧区块要在 User Rules 里手动删除。项目记录现在放在 `docs/project/`，原有的记录请移过去。

</details>

## 配套推荐

- [**Clear-Eyed Skills**](https://github.com/JinPLu/clear-eyed-skills) 在讨论主线时用 `clear-eyed-reading` 从一手原文核清近邻机制与实验口径（内嵌紧凑事实、不刷长文），并对照主线文件复查项目。
- [**Long Run Skill**](https://github.com/JinPLu/long-run-skill) 把定好的方向交给 Agent 过夜推进，从文件里取目的、放弃条件和已排除的想法。

常见的一轮是 `clear-eyed-deep-review` → **`mainline`** → `long-run` → 再复查。每个都能单独使用。

## 为什么由你来选

Anthropic 的说法是，Claude 执行定义清楚的实验已能达到甚至超过熟练的人，但[选择目标的判断差距仍然很大](https://www.anthropic.com/institute/recursive-self-improvement)。在 [TASTE](https://alignment.anthropic.com/2026/taste/) 这个由 92 对 AI 安全研究提案组成的基准上，最好的模型与资深研究者的一致率是 60%，研究者自己约为 77%。所以，模型说“可以定了”只算弱证据，决定留给你。

## 更多信息

查看[更新日志](CHANGELOG_ZH.md)、[贡献指南](CONTRIBUTING.md)、[安全说明](SECURITY.md)与 [MIT 开源协议](LICENSE)。
