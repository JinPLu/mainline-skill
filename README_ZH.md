# Mainline Skill · 项目主线技能

[English](README.md) | **简体中文**

[![版本](https://img.shields.io/github/v/release/JinPLu/mainline-skill?label=%E7%89%88%E6%9C%AC&color=111827)](CHANGELOG_ZH.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![支持平台](https://img.shields.io/badge/%E6%94%AF%E6%8C%81%E5%B9%B3%E5%8F%B0-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity%20%C2%B7%20Cursor-2563EB)](#快速开始)

**和你一起想清楚项目到底在押什么，写下来，让之后的每个 AI 会话都接着它往下做。**

一个项目有多个 Agent、很多会话同时推进时，方向很容易漂：每个新会话都提出一条新主线，你否掉的想法换个名字又回来，一次实验失败就被当成推倒重来的理由。**Mainline（`mainline`）** 是一个 Agent 技能：它和你一起把方向定下来，写进一份简短的文件 `docs/project/MAINLINE.md`，之后的会话都先读它。

## 它能帮你做什么

- **你来选，Agent 去验证。** 洞察和贡献只按你的话改。底下用什么检验，由 Agent 在你批准的花费内推进和更换。
- **否决理由留得住。** 从第一次讨论起，就用你的原话记下标准和反对意见，后面的想法都要对照它。
- **给你真正可选的方案。** 方向没定时，把两三个候选并排摆出来：社区能得到什么、和最近的工作差在哪、什么结果会放弃它、弄清楚要花多少。
- **一次检验失败，不会推翻整个项目。** 失败通常只结束这次检验；只有触发事先说好的放弃条件，才重新讨论洞察。
- **新会话接着谈，而不是重新来。** 没有新证据、你也没说新话，候选和推荐就不变。

## 文件长什么样

下面是一个虚构项目的缩略示例：

> **主线**<br>
> **状态**：已选 2026-12-22：“就做这个，维护者缺的不是更多意见，是知道哪条该停下来。”
>
> ***想给领域什么（只按用户的话改）***<br>
> **问题**：审查意见很多，维护者分不清哪条值得停下合并。<br>
> **洞察**：很多坏改动不是没人看见，而是有人提对了疑问，却没人把它当成停下的理由。<br>
> **贡献**：① 有疑问的改动是怎么被放行的（假设）；② 看模型能否挑出要紧的那条疑问的评测（假设）<br>
> **放弃条件**：按改动大小和仓库配对后，差距消失。<br>
> **什么算好想法**：“我在意的是维护者真正头疼的事，不是能不能刷出一个干净的数。”
>
> ***现在怎么验证（随证据改）***<br>
> **当前押的**：审查时提的疑问，说中了后来回滚的原因。<br>
> **检查**：两人判读 100 个被回滚的改动，不用 GPU。多数说中就测模型，否则放弃这个想法。
>
> **已排除**：只做命名类意见：“代码审查能缩小到‘命名’吗？”

## 快速开始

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

安装器只改自己的技能目录和标记之间的内容。遇到不是它装的同名 `mainline`，默认拒绝覆盖；确认要接管时加 `--force`。

<details>
<summary>更新、软链接、检查与卸载</summary>

```sh
git pull && ./install.sh refresh        # 更新已装好的宿主
./install.sh --link all                 # 用软链接安装技能，跟随本仓库
./install.sh doctor                     # 只读检查各宿主
./install.sh doctor --project PATH      # 同时检查某个项目 docs/project/README.md 里的链接
./install.sh uninstall claude           # 移除技能和标记区块
```

**从 4.x 升级：** 技能名、区块标记和项目目录都改了名。先用旧版本运行 `./install.sh uninstall all`，再更新并安装。Cursor 的旧区块要在 User Rules 里手动删除。项目记录现在放在 `docs/project/`，原有的记录请移过去。

</details>

## 配套推荐

- [**Clear-Eyed Skills**](https://github.com/JinPLu/clear-eyed-skills) 对照主线文件复查工作，也可以质疑洞察本身。
- [**Long Run Skill**](https://github.com/JinPLu/long-run-skill) 把定好的方向交给 Agent 过夜推进，从文件里取目的、放弃条件和已排除的想法。

常见的一轮是 `clear-eyed-deep-review` → **`mainline`** → `long-run` → 再复查。每个都能单独使用。

## 为什么由你来选

Anthropic 的说法是，Claude 执行定义清楚的实验已能达到甚至超过熟练的人，但[选择目标的判断差距仍然很大](https://www.anthropic.com/institute/recursive-self-improvement)。在 [TASTE](https://alignment.anthropic.com/2026/taste/) 这个由 92 对 AI 安全研究提案组成的基准上，最好的模型与资深研究者的一致率是 60%，研究者自己约为 77%。所以，模型说“可以定了”只算弱证据，决定留给你。

## 更多信息

查看[更新日志](CHANGELOG_ZH.md)、[贡献指南](CONTRIBUTING.md)、[安全说明](SECURITY.md)与 [MIT 开源协议](LICENSE)。
