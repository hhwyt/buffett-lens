# Analysis JSON schema

This is the exact contract enforced by `scripts/buffett_lens/library.py:validate_analysis` and rendered by `viewer/app.js`. Write the file, then `bl.py save <file>` validates it before writing to the library.

## Company analysis fields

| Field | Type | Required | Meaning |
|---|---|---|---|
| `ticker` | string | yes | Uppercase symbol. Saved uppercased. |
| `name` | string | no | Company name shown under the ticker. |
| `analyzed` | string | no | ISO date; `save` sets today if absent. |
| `verdict` | string | yes | One of `buy`, `wait`, `hard`, `avoid`. |
| `summary` | string | yes | One or two sentences, shown under the name. |
| `competence` | string | no | Circle-of-competence note. |
| `quick_filter` | array | yes | Exactly 8 items, each `{q, pass, note}`; `pass` is boolean, `note` optional. |
| `moats` | array | no | Each `{type, strength, trend, evidence}`; `trend` one of `widening`, `stable`, `narrowing`, `unclear`. |
| `management` | object | no | `{integrity, capital_allocation, buybacks, compensation}`, each a string. |
| `valuation` | object | only for `buy`/`wait` | `{owner_earnings_per_share, growth, rate, required_margin, maintenance_capex_note}`; the three numbers are required for `buy`/`wait`, the others optional. |
| `assumptions` | array | only for `buy`/`wait` | 3–5 strings of key assumptions. |
| `wrong_signals` | array | only for `buy`/`wait` | Strings naming what would prove the thesis wrong. |
| `sell_checks` | array | no | Each `{item, status, note}`; `status` one of `ok`, `warn`, `bad`. |
| `red_flags` | array | no | Strings of accounting red flags. |
| `letter_refs` | array | no | Excerpt ids from `references/letters.json` that the analysis actually used. |
| `sources` | array | no | Each `{label, url}`. |
| `price` | object | no | `{close, date, source}`; `save` copies it from the fetched facts when absent. |
| `history` | array | no | Auto-appended by `save`: `{date, verdict, price}`, last 20 kept. |
| `valuation.result` | object | no | Auto-computed by `save` for `buy`/`wait`: `intrinsic_value`, `no_growth_value`, `margin_of_safety`, `implied_growth`, `buy_price`, `sensitivity`. |

Constraints that fail validation: `verdict` must be one of the four values; `quick_filter` must have 8 items with boolean `pass`; `buy`/`wait` require numeric `valuation.owner_earnings_per_share`, `valuation.growth`, `valuation.rate`, plus non-empty `assumptions` and `wrong_signals`; every `moats[].trend` and `sell_checks[].status` must use the allowed values; every `letter_refs` id must match `[a-z0-9-]+`.

## Complete example (fictional company)

All numbers are made up; `EXMP` does not exist.

```json
{
  "ticker": "EXMP",
  "name": "Example Widget Co.",
  "analyzed": "2026-12-01",
  "verdict": "wait",
  "summary": "A slow-changing franchise with a widening brand moat, but the price is not yet below conservative value.",
  "competence": "Sells a consumable product to a stable customer base; the 10-year economics are easy to follow.",
  "quick_filter": [
    {"q": "Can you explain in 1-2 sentences how this company earns money 10 years from now?", "pass": true, "note": "Sells replacement parts to a large installed base."},
    {"q": "Is the industry slow-changing?", "pass": true},
    {"q": "Long-run ROIC above 15% without leverage?", "pass": true, "note": "18% average over 10 years."},
    {"q": "Can it raise prices without losing customers?", "pass": true},
    {"q": "Does it need little reinvestment to stay in place?", "pass": true, "note": "Capex roughly equals depreciation."},
    {"q": "Is management candid and honest?", "pass": true},
    {"q": "Low debt, not dependent on new financing?", "pass": true},
    {"q": "Is the price below a conservative intrinsic value?", "pass": false, "note": "Trades above the buy price."}
  ],
  "moats": [
    {"type": "brand", "strength": "strong", "trend": "widening", "evidence": "Gross margin rose from 48% to 56% while the price rose every year."},
    {"type": "switching cost", "strength": "moderate", "trend": "stable", "evidence": "Customers standardize on the part format."}
  ],
  "management": {
    "integrity": "Candid about volume declines; no restatements.",
    "capital_allocation": "Returns excess cash via buybacks below value.",
    "buybacks": "Buying back only below intrinsic value.",
    "compensation": "Paid on ROIC, not revenue; CEO holds stock."
  },
  "valuation": {
    "owner_earnings_per_share": 4.2,
    "growth": 0.05,
    "rate": 0.05,
    "required_margin": 0.3,
    "maintenance_capex_note": "Used depreciation as maintenance capex; the business is stable and growth capex is small."
  },
  "assumptions": [
    "The installed base keeps replacing parts at the same rate.",
    "Pricing power holds as the brand widens.",
    "Management keeps buybacks below intrinsic value."
  ],
  "wrong_signals": [
    "Gross margin stops rising and pricing power reverses.",
    "A substitute format wins the replacement market.",
    "Management starts buying back above value or making large unrelated acquisitions."
  ],
  "sell_checks": [
    {"item": "The moat is weakening", "status": "ok", "note": "Margins still rising."},
    {"item": "Management is no longer trustworthy", "status": "ok"},
    {"item": "The original thesis was wrong", "status": "ok"},
    {"item": "Price is far above value and there is a better use for the money", "status": "warn", "note": "Close to fair value; watch."}
  ],
  "red_flags": [],
  "letter_refs": ["2007-moat", "1986-owner-earnings", "1984-buybacks"],
  "sources": [
    {"label": "EXMP 10-K 2025", "url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000000000&type=10-K"}
  ],
  "price": {"close": 88.0, "date": "2026-12-01", "source": "ibkr"}
}
```

`bl.py save` would add `history` and, because `verdict` is `wait`, `valuation.result`.

## Business scorecard schema

Saved by `bl.py business <file>`; validated for `name`, `answers`, `scores`, `weakest`.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `name` | string | yes | The business name shown on the page. |
| `analyzed` | string | no | ISO date; set by `save_business` if absent. |
| `answers` | array | yes | Each `{q, a}`. |
| `scores` | object | yes | The five dimensions, each 0–5: `competence`, `moat`, `pricing_power`, `capital_light`, `durability`. |
| `weakest` | array | yes | Exactly 3 strings naming the weakest points. |

Short example:

```json
{
  "name": "Corner bakery",
  "answers": [
    {"q": "How does it earn money 10 years from now?", "a": "Neighborhood regulars buying bread and coffee daily."}
  ],
  "scores": {"competence": 4, "moat": 2, "pricing_power": 2, "capital_light": 3, "durability": 3},
  "weakest": ["No moat beyond location", "Little pricing power", "Depends on the owner's time"]
}
```
