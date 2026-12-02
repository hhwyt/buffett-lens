# Analysis guide

This is the working framework for scenario 1. It restates Buffett's ideas in plain terms; the only authoritative wording is the paraphrases in `letters.json`, each with a year and link.

## The 8 quick-filter questions

Ask these exactly, in the user's language. Each item in `quick_filter` stores the question text, a boolean `pass`, and an optional `note`.

| # | 中文 | English |
|---|---|---|
| 1 | 你能不能用一两句话说清楚，这家公司 10 年后靠什么赚钱？ | Can you explain in 1–2 sentences how this company earns money 10 years from now? |
| 2 | 这个行业变化慢不慢？ | Is the industry slow-changing? |
| 3 | 长期来看，不靠高杠杆，ROIC 能不能超过 15%？ | Long-run ROIC above 15% without leverage? |
| 4 | 它能不能持续提价而不流失客户？ | Can it raise prices without losing customers? |
| 5 | 它维持现状需要的再投资是不是很少？ | Does it need little reinvestment to stay in place? |
| 6 | 管理层是不是坦诚、可信？ | Is management candid and honest? |
| 7 | 负债低不低，是否不依赖新的融资？ | Low debt, not dependent on new financing? |
| 8 | 价格是否低于保守估计的内在价值？ | Is the price below a conservative intrinsic value? |

At least 4 must pass to continue. An integrity failure (question 6) means verdict `avoid`. Failing question 1 — you cannot explain the business 10 years out — means verdict `hard`: stop there, but still save.

## Circle of competence

State whether you can explain the business in a sentence or two and whether its economics will be understandable ten years out. Size of the circle matters less than knowing its boundary (`1996-circle`). Favor slow-changing businesses; fast-changing technology where the ten-year picture is unreadable belongs in "too hard" (`1996-simple`).

## Moat types and tests

For each moat, record `type`, `strength`, `trend` (widening / stable / narrowing / unclear), and `evidence` drawn from the numbers.

- **Brand / mind-share** — the 10% price-rise test: can the company raise price meaningfully without losing customers?
- **Switching cost** — how much money, time, or risk does a customer pay to leave?
- **Network effect** — does the product become more valuable as more people use it?
- **Cost / scale** — can a rival make the same thing for the same or less?
- **Regulatory / licence** — is there a legal barrier to entry?

A truly great business has an enduring moat that protects excellent returns on invested capital (`2007-moat`). Businesses come in three kinds: great (growth needs little new capital), good (growth needs heavy capital at decent returns), and gruesome (growing fast while losing money) (`2007-three-kinds`). The key question is whether the moat is widening or narrowing, not just how wide it is today. Ask: "would I want to compete with this business?"

Financial evidence:

- Long-run ROIC high and stable without leverage, generally above 15% (`1979-roe`).
- Gross and operating margins stable or rising, which is evidence of pricing power.
- Light capex: earnings mostly do not have to be reinvested to stay in place.

## Owner earnings and maintenance capex

Owner earnings = net income + depreciation, amortization and other non-cash charges − the average capital expenditure needed to maintain long-term competitive position and unit volume (plus extra working capital if needed) (`1986-owner-earnings`).

Maintenance capex can only be estimated, so owner earnings are imprecise; they are still the relevant number for valuation, more meaningful than reported earnings (`1986-estimate`). Methods, most conservative first:

1. Use depreciation and amortization as the maintenance-capex estimate when the business is stable.
2. Use the multi-year minimum or average capex-to-D&A ratio applied to D&A.
3. Split reported capex into maintenance and growth using management guidance, if filed.

Always deduct stock compensation as a real cost (`1992-options`). Record the maintenance-capex choice and reason in `maintenance_capex_note`.

## Management checklist

- **Integrity**: do the letters and calls admit bad news plainly? (`1989-imperative` for the institutional imperative that pushes managers to resist change and imitate peers.)
- **Capital allocation**: how does management spend retained earnings — reinvestment, acquisitions, buybacks, dividends — and at what return? (`1983-owners`)
- **The $1 test**: over the past 5–10 years, did each retained dollar create at least a dollar of market value? (`1983-dollar`)
- **Buybacks**: buy back only below conservatively estimated intrinsic value; buying back above it harms the shareholders who stay (`1984-buybacks`, `2011-buybacks`).
- **Compensation**: is pay reasonable and aligned with owners, and do insiders own or add shares?

## Valuation

The formula in `valuation.py` (re-implemented in `viewer/app.js`) is: ten years of owner earnings growing at `growth`, then no growth at all, each year discounted at `rate`.

- `rate` defaults to the configured `opportunity_cost` (default 0.05). Use that unless the user gives one.
- `growth` is conservative — the rate at which you believe owner earnings can compound for ten years, not the recent growth rate.
- `required_margin` is the safety margin, 20–40% by certainty: the more confident the moat and management, the lower the margin; the less confident, the higher.

Price is what you pay; value is what you get (`2008-price-value`). It is far better to buy a wonderful company at a fair price than a fair company at a wonderful price (`1989-wonderful`).

## Sell checklist

The four standard `sell_checks` items:

1. The moat is weakening.
2. Management is no longer trustworthy.
3. The original thesis was wrong.
4. Price is far above intrinsic value and there is a clearly better use for the money.

Each has `status` `ok` / `warn` / `bad` and a `note`. Reasons **not** to sell: the price fell (Mr. Market is there to serve you, not guide you — `1987-mr-market`, `1986-fearful`), the stock is boring, or a better price might come later. The ideal holding period is forever for an outstanding business (`1988-forever`); if you are not willing to own it for ten years, do not own it for ten minutes (`1996-ten-years`).

## Accounting red flags

- Revenue recognized before cash, or aggressive revenue timing.
- Earnings that depend on non-recurring or non-cash items.
- Persistent gap between reported earnings and operating cash flow.
- Rising receivables or inventory much faster than revenue.
- Frequent restatements, auditor changes, or unusual related-party transactions.
- Stock compensation treated as "not a real expense" (`1992-options`).

## Things Buffett avoids

- High leverage or a business that depends on new financing to survive.
- Businesses he cannot understand, and fast-changing industries whose ten-year economics are unreadable.
- Dishonest management and aggressive accounting.
- Paying above conservative intrinsic value, however popular the stock is.
- Gruesome businesses that grow while destroying capital (`2007-three-kinds`).
