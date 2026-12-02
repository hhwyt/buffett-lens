**English** | [简体中文](README.zh-CN.md)

# buffett-lens

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An AI skill for Claude Code and Codex that looks at a US-listed company the way Buffett's shareholder letters describe. Every analysis builds one interactive local page: rulers comparing price, intrinsic value and buy point; a global opportunity-cost slider; a sensitivity heatmap; moat trend charts; an owner-earnings waterfall; and the $1 test.

## What you can do

1. **Company check-up** — work through circle of competence, moat, owner earnings, management, capital allocation and margin of safety, then save the result as an interactive page.
2. **Holdings check-up** — read your IBKR positions and see which holdings have an analysis, a verdict and a current price.
3. **Mr. Market alerts** — optionally run a daily check of analyzed companies against their buy points and alert you when one enters the zone.
4. **Watchlist screen** — compare many tickers on quality and valuation numbers before spending time on a full analysis.
5. **Berkshire 13F tracking** — see Berkshire Hathaway's latest reported holdings and changes.
6. **Shareholder-letter map** — read paraphrased excerpts by topic, each linked to the original letter on berkshirehathaway.com.
7. **Your own business scorecard** — score a private business with the same questions; it stays in your local library.

## Data and valuation

- **SEC data** comes from XBRL company facts and EDGAR. It is free. The SEC requires a name and email in the User-Agent; the skill stores them locally in `~/.buffett-lens/config.json`.
- **Prices and positions** are read-only from IB Gateway or TWS through `ib_async`, run by `uv`. This is optional. Without IBKR, you type a price.
- **Runtime**: Python 3.9+ standard library only. Runs on macOS and Windows.
- **Valuation**: owner earnings per share, with 10 years of growth and then zero growth, discounted at the opportunity cost (default 5%). The buy point is intrinsic value × (1 − required margin), with a default required margin of 25%.

## Privacy

Analyses, holdings and business scorecards stay in `~/buffett-lens-library` (configurable), never in this repository. On first run the skill asks whether you want Chinese or English.

## Install

### Let an agent install it (recommended)

Copy this prompt and send it to your coding agent (Claude Code, Codex, etc.):

```text
Install the buffett-lens skill on this computer.

1. Clone https://github.com/hhwyt/buffett-lens into ~/buffett-lens. If the folder already exists, inspect it; do not overwrite it.
2. Check that Python 3.9 or newer is available as python3 on macOS/Linux or python on Windows.
3. Link ~/buffett-lens/skills/buffett-lens into the skills folder used by this agent: ~/.claude/skills/buffett-lens for Claude Code, or ~/.codex/skills/buffett-lens for Codex. On Windows, create a directory junction with mklink /J.
4. Run python3 ~/buffett-lens/skills/buffett-lens/scripts/bl.py preflight (use python on Windows) and report which features are on.
5. IBKR support is optional. Install uv and set up IB Gateway or TWS only if I agree, then rerun preflight.
When done, say: "Try: Use the Buffett skill to evaluate Coca-Cola."
```

### Manual install

Requirements: Git, Python 3.9+, and the skill folder linked into your agent's skills directory. For IBKR features, also install `uv` and run IB Gateway or TWS.

macOS/Linux:

```bash
git clone https://github.com/hhwyt/buffett-lens ~/buffett-lens
mkdir -p ~/.claude/skills
ln -s ~/buffett-lens/skills/buffett-lens ~/.claude/skills/buffett-lens
python3 ~/buffett-lens/skills/buffett-lens/scripts/bl.py preflight
```

Replace `~/.claude` with `~/.codex` for Codex.

Windows (Command Prompt):

```bat
git clone https://github.com/hhwyt/buffett-lens "%USERPROFILE%\buffett-lens"
mkdir "%USERPROFILE%\.claude\skills"
mklink /J "%USERPROFILE%\.claude\skills\buffett-lens" "%USERPROFILE%\buffett-lens\skills\buffett-lens"
python "%USERPROFILE%\buffett-lens\skills\buffett-lens\scripts\bl.py" preflight
```

Replace `.claude` with `.codex` for Codex.

## Usage

Ask your agent in normal language. Examples:

- `Use the Buffett skill to evaluate Coca-Cola`
- `Use Buffett to review my holdings`
- `What has Berkshire bought recently?`
- `What does Buffett say about buybacks?`
- `Use Buffett to look at my business`

## CLI

Run `python3 ~/buffett-lens/skills/buffett-lens/scripts/bl.py -h` for the full help.

| Command | What it does |
| --- | --- |
| `preflight` | Check what works on this machine |
| `config [key] [value]` | Show or change a setting |
| `fetch TICKER` | Fetch 10 years of SEC financials and a price |
| `value --oe N --growth N` | Run a standalone owner-earnings valuation |
| `save FILE` | Validate and save an analysis JSON |
| `holdings` | Read positions from IBKR |
| `alerts` | Show analyzed companies in the buy zone |
| `daily` | Run alerts and a new 13F check |
| `screen TICKER...` | Run a numbers-only screen |
| `berkshire` | Fetch Berkshire 13F holdings and changes |
| `business FILE` | Save a private business scorecard |
| `open [route]` | Build the page and open it |
| `build` | Build the page without opening it |
| `schedule install\|remove` | Install or remove the daily job |

## Disclaimer

Not affiliated with Warren Buffett or Berkshire Hathaway. This is a research tool, not investment advice. Shareholder-letter excerpts are paraphrases, with the year and a link to the original letter on [berkshirehathaway.com](https://www.berkshirehathaway.com/letters/letters.html).

## License

[MIT](LICENSE)
