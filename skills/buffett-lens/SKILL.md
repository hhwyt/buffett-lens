---
name: buffett-lens
description: Warren Buffett's framework from the Berkshire shareholder letters, applied to US stocks, with an interactive page for every analysis. 用巴菲特（伯克希尔股东信）的投资框架评估美股，每次分析生成一个可交互页面。Triggers: 用巴菲特 skill 评估 X / 用巴菲特的方法看看 X / 巴菲特框架 / 用巴菲特看看我的持仓 / 持仓体检 / 离买点多远 / 伯克希尔最近买了什么 / 13F / 巴菲特怎么看回购 / 用巴菲特看看我的生意 / Buffett skill / evaluate X like Buffett.
---

# buffett-lens

Analyze US-listed companies with Buffett's framework and write each analysis to an interactive page. The framework is in `references/analysis-guide.md`; the JSON contract is in `references/schema.md`; the source quotes are in `references/letters.json`.

Run every script with `python3 <skill dir>/scripts/bl.py <command>` on macOS; on Windows use `py -3` or `python`. The scripts use only the Python standard library, except the optional IBKR feature which runs through the user's own IB Gateway/TWS. Work from the current working directory; all private data lives outside this repository in the library folder (default `~/buffett-lens-library`).

## Step 0: preflight on every use

Run `bl.py preflight --json` first. It reports each check and which features are ON or OFF.

- If `language` is null, ask the user exactly one question with two options, `中文` and `English`, then run `bl.py config language zh|en`. From then on, reply to the user and write every analysis text in that language.
- If `sec_contact` is missing, ask for a name and email and explain the SEC requires a contact in the User-Agent and it stays on this machine, then run `bl.py config sec_contact "Name email"`.
- For any feature the user wants that preflight marks OFF, say what is missing and the install step from preflight, and ask once. Install only after an explicit yes. If the user declines, say that feature is unavailable and continue with what works — for example, without IBKR ask the user for today's price and pass `--price`.
- Never handle IBKR passwords or 2FA; the user logs in. Never place, change, or cancel orders.

## Routing table

Match the user's request to one scenario. The trigger phrases are examples, not a closed list.

1. **Company check-up** — "用巴菲特 skill 评估 X", "evaluate X like Buffett", "巴菲特框架". Run the scenario 1 pipeline. If the user asks specifically about management, this scenario already includes the deeper management read.
2. **Holdings check-up** — "用巴菲特看看我的持仓", "持仓体检". Needs IBKR (`holdings` ON). Run `bl.py holdings`, then `bl.py open holdings`.
3. **Mr. Market alerts** — "离买点多远", "哪些到买点了". Run `bl.py alerts`, then `bl.py open home`. Offer `bl.py schedule install` only after the user consents; the daily job also checks for a new Berkshire 13F.
4. **Watchlist screen** — "筛一下 KO PEP COST". Run `bl.py screen T1 T2 ...`, then `bl.py open screen`. It is numbers-only; then suggest which names deserve a full scenario 1.
5. **Berkshire 13F** — "伯克希尔最近买了什么", "13F". Run `bl.py berkshire`, then `bl.py open berkshire`. For new buys, run the quick filter on the new names and say what the team may be thinking, clearly labelled as inference.
6. **Shareholder letters** — "巴菲特怎么看回购", or any question about what Buffett wrote. Answer only from `references/letters.json`; cite the year and link, mark it as a paraphrase, and never invent or quote from memory. Run `bl.py open letters/<topic>` (topics: competence, holding, moat, owner-earnings, management, buybacks, valuation, mr-market).
7. **Your own business** — "用巴菲特看看我的生意". Ask the user the scorecard questions, score the five dimensions, record the three weakest points, and save with `bl.py business <file>`, then `bl.py open business`. This is private and never goes into the repository.

## Scenario 1 pipeline, in order

1. **Fetch**: `bl.py fetch T` (add `--history` when IBKR is on). Without IBKR, ask the user for today's price and pass `--price`.
2. **Quick filter**: answer the 8 fixed questions in `references/analysis-guide.md`. At least 4 must pass to continue. An integrity failure means verdict `avoid`; if the business cannot be explained 10 years out, verdict `hard` (stop here, but still save).
3. **Circle of competence**: write `competence` in the user's language.
4. **Moat**: type, strength, and trend, each with evidence from the numbers — ROIC, margins, capex vs depreciation.
5. **Owner earnings per share**: choose maintenance capex and explain the choice in `maintenance_capex_note`; always deduct stock compensation.
6. **Management**: integrity, capital allocation, the $1 test from the page, buybacks versus value, and pay.
7. **Valuation**: `bl.py value --oe ... --price ... --growth ...` (rate defaults to the configured `opportunity_cost` unless the user gives one; use a conservative growth rate). Required margin is 20–40% by certainty.
8. **Inversion**: the top 3 ways to lose money go into `wrong_signals`.
9. **Verdict**: `buy | wait | hard | avoid`; write 3–5 `assumptions`; fill `sell_checks` with the 4 standard items; set `letter_refs` to the ids from `letters.json` the analysis actually used; set `sources` to the filings and links used.
10. **Save and open**: write the JSON to a temp file, run `bl.py save <file>`, then `bl.py open company/<T>`.

Chat reply: the verdict, value versus price, 3 key points, the page link, and the disclaimer (research, not investment advice; you are not a licensed adviser).

## Scenario 2: holdings check-up

Run `bl.py holdings`. For each position: if it was analyzed within about 100 days, refetch and re-check only the assumptions and sell checks; otherwise run scenario 1. Update `sell_checks` and re-save. Run `bl.py open holdings`. This is advice only.

## Hard rules

- No role-play and no imitating Buffett's voice.
- No quote that is not in `references/letters.json`.
- Every number comes from a script output or a cited filing. Missing data is said to be missing, never invented.
- US-listed companies only for now.
