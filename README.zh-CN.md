[English](README.md) | **简体中文**

# buffett-lens

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

一个给 Claude Code 和 Codex 用的 AI skill，按巴菲特股东信里的方法看一家美股公司。每次分析都会生成一个可交互的本地页面：价格、内在价值和买入点的标尺，全局机会成本滑块，敏感性热力图，护城河趋势图，所有者盈余瀑布图，以及 1 美元留存收益测试。

## 可以做什么

1. **公司体检** — 按能力圈、护城河、所有者盈余、管理层、资本配置和安全边际逐项分析，并把结果保存成可交互页面。
2. **持仓体检** — 读取 IBKR 持仓，对照已有分析、结论和当前价格，看每一只持仓的情况。
3. **市场先生提醒** — 可选每天检查已分析公司是否进入买入区，进入时提醒你。
4. **观察清单筛选** — 先用质量和估值数字比较一批股票，再决定哪些值得做完整分析。
5. **伯克希尔 13F 跟踪** — 查看伯克希尔·哈撒韦最新披露的持仓和变化。
6. **股东信地图** — 按主题阅读改写的摘录，每段都链接到 berkshirehathaway.com 上的原信。
7. **自己的生意打分卡** — 用同一套问题给你的生意打分，内容只留在本地。

## 数据和估值

- **SEC 数据**来自 XBRL company facts 和 EDGAR，免费。SEC 要求在 User-Agent 里写姓名和邮箱，skill 会保存在本机的 `~/.buffett-lens/config.json`。
- **价格和持仓**通过 `uv` 运行的 `ib_async` 从 IB Gateway 或 TWS 只读获取，属于可选项。没有 IBKR 时，直接输入价格即可。
- **运行环境**：Python 3.9+，只用标准库。支持 macOS 和 Windows。
- **估值**：每股所有者盈余，前 10 年按增长率增长，之后零增长，再按机会成本折现（默认 5%）。买入点 = 内在价值 ×（1 − 要求安全边际），要求安全边际默认 25%。

## 隐私

分析、持仓和生意打分卡都保存在 `~/buffett-lens-library`（可配置），不会进入这个仓库。第一次运行时，skill 会问你要用中文还是英文。

## 安装

### 让 agent 安装（推荐）

复制下面这段 Prompt，发给你正在用的 coding agent（Claude Code、Codex 等）：

```text
在这台电脑上安装 buffett-lens skill。

1. 把 https://github.com/hhwyt/buffett-lens 克隆到 ~/buffett-lens。如果目录已经存在，先检查，不要覆盖。
2. 检查 Python 3.9 或更新版本是否可用：macOS/Linux 用 python3，Windows 用 python。
3. 把 ~/buffett-lens/skills/buffett-lens 链接到当前 agent 的 skills 目录：Claude Code 用 ~/.claude/skills/buffett-lens，Codex 用 ~/.codex/skills/buffett-lens。Windows 上用 mklink /J 创建目录联接。
4. 运行 python3 ~/buffett-lens/skills/buffett-lens/scripts/bl.py preflight（Windows 用 python），报告哪些功能可用。
5. IBKR 功能是可选的。只有我同意时，才安装 uv 并配置 IB Gateway 或 TWS，然后重新运行 preflight。
完成后告诉我："试试：用巴菲特 skill 评估可口可乐"
```

### 手动安装

需要 Git、Python 3.9+，并把 skill 目录链接到 agent 的 skills 目录。要用 IBKR 功能，还需要安装 `uv` 并运行 IB Gateway 或 TWS。

macOS/Linux：

```bash
git clone https://github.com/hhwyt/buffett-lens ~/buffett-lens
mkdir -p ~/.claude/skills
ln -s ~/buffett-lens/skills/buffett-lens ~/.claude/skills/buffett-lens
python3 ~/buffett-lens/skills/buffett-lens/scripts/bl.py preflight
```

Codex 把 `~/.claude` 换成 `~/.codex`。

Windows（命令提示符）：

```bat
git clone https://github.com/hhwyt/buffett-lens "%USERPROFILE%\buffett-lens"
mkdir "%USERPROFILE%\.claude\skills"
mklink /J "%USERPROFILE%\.claude\skills\buffett-lens" "%USERPROFILE%\buffett-lens\skills\buffett-lens"
python "%USERPROFILE%\buffett-lens\skills\buffett-lens\scripts\bl.py" preflight
```

Codex 把 `.claude` 换成 `.codex`。

## 用法

直接用日常语言问 agent。例如：

- `用巴菲特 skill 评估可口可乐`
- `用巴菲特看看我的持仓`
- `伯克希尔最近买了什么`
- `巴菲特怎么看回购`
- `用巴菲特看看我的生意`

## 命令行

运行 `python3 ~/buffett-lens/skills/buffett-lens/scripts/bl.py -h` 查看完整帮助。

| 命令 | 作用 |
| --- | --- |
| `preflight` | 检查这台机器上哪些功能可用 |
| `config [key] [value]` | 查看或修改设置 |
| `fetch TICKER` | 获取 10 年 SEC 财务数据和价格 |
| `value --oe N --growth N` | 单独跑一次所有者盈余估值 |
| `save FILE` | 校验并保存分析 JSON |
| `holdings` | 从 IBKR 读取持仓 |
| `alerts` | 查看已分析公司中进入买入区的标的 |
| `daily` | 运行提醒和新的 13F 检查 |
| `screen TICKER...` | 只按数字筛选一批股票 |
| `berkshire` | 获取伯克希尔 13F 持仓和变化 |
| `business FILE` | 保存自己的生意打分卡 |
| `open [route]` | 生成页面并打开 |
| `build` | 只生成页面，不打开 |
| `schedule install\|remove` | 安装或移除每日任务 |

## 免责声明

本项目与巴菲特本人和伯克希尔·哈撒韦无关。这是一个研究工具，不构成投资建议。股东信摘录均为改写，并附上原信年份和 [berkshirehathaway.com](https://www.berkshirehathaway.com/letters/letters.html) 上的原文链接。

## 协议

[MIT](LICENSE)
