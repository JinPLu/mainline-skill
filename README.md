# Mainline Skill

和你一起把项目主线谈出来、定下来、守住。主线由你选定，写成一句可证伪的主张，存在项目的 `docs/project/MAINLINE.md` 里，之后每个会话、每个宿主（Antigravity、Codex、Claude Code、Cursor）都从这里接着做。

仓库另带一份常驻全局策略，承载跨项目的协作偏好与项目记忆约定。规划、工具调用、子代理与权限都交给宿主，这里不安装子代理、Hook 或项目样板块。

仓库内每一项设计均按同一顺序取舍：**必要 → 简洁 → 原生能力 → 人机交互**。

## 双文件架构

- **[`policy/global.md`](policy/global.md)**：常驻策略，写入宿主全局规则文件的 `MAINLINE_GLOBAL` 托管块（块外规则文字不动）。承载在 Skill 加载之前、以及长会话上下文压缩（compaction）之后仍须保持生效的全局偏好与项目记忆不变量。
- **[`skills/mainline/SKILL.md`](skills/mainline/SKILL.md)**：单文件 Skill，安装至宿主全局 Skill 目录，在寻找、敲定、守住或更换项目主线时加载：方向未定时保持发散并给出可对比的候选，由用户选定后写成 `docs/project/MAINLINE.md` 里一句可证伪的主张。复查交给 [`clear-eyed-*`](https://github.com/JinPLu/clear-eyed-skills)，无人值守任务书交给 [`long-run`](https://github.com/JinPLu/long-run-skill)，三者共读这一个文件。

## 安装与维护

```bash
git clone https://github.com/JinPLu/mainline-skill.git
cd mainline-skill

# 安装到指定宿主或全部四宿主（--link 使用软链跟踪本仓库）
./install.sh agy codex
./install.sh --link all

# 刷新本机已启用的宿主（保持各自 copy / link 模式）
./install.sh refresh

# 卸载指定宿主（仅移除 `mainline` Skill 与策略托管块）
./install.sh uninstall claude

# 输出或复制全局策略块（用于手动粘贴至 Cursor User Rules）
./install.sh policy --clipboard
```

从 2026-12-22 之前的版本升级时，先用旧版本运行 `./install.sh uninstall all`，再更新并安装，否则宿主里会留下旧规则块。

| 宿主 | 目标名 | Skill 目录 | 全局策略位置 |
| :--- | :--- | :--- | :--- |
| Antigravity | `antigravity` / `agy` | `~/.gemini/config/skills/` | `~/.gemini/GEMINI.md` |
| Codex | `codex` | `~/.agents/skills/` | `$CODEX_HOME/AGENTS.md`（默认 `~/.codex/AGENTS.md`） |
| Claude Code | `claude` | `~/.claude/skills/` | `~/.claude/CLAUDE.md` |
| Cursor | `cursor` | `~/.cursor/skills/` | 运行 `./install.sh policy --clipboard` 后粘贴至 `Settings → Rules → User Rules` |

目标目录若存在不是由本安装器写入的同名 `mainline`，安装器默认拒绝覆盖；确认接管时附加 `--force`。

## 诊断与校验

```bash
# 只读检查各宿主安装一致性（若当前目录存在 docs/project/ 会一并检查其入口链接）
./install.sh doctor

# 显式检查任意项目的 docs/project/ 入口链接（支持 --json）
./install.sh doctor --project /path/to/project --json

# 运行行为测试与校验套件
./scripts/validate.sh
```

`doctor` 为纯只读诊断：核对各已启用宿主的 Skill 与全局策略块是否与当前仓库一致，并在检测到 `docs/project/` 时校验 `README.md` 中的本地 Markdown 链接可达性。

[MIT License](LICENSE)
