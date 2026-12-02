"""Ten years of annual financials from the SEC XBRL companyfacts API (free, no key)."""
import json
import time
import urllib.error
import urllib.request
from datetime import date

from . import config

FLOW = {
    "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
                "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "gross_profit": ["GrossProfit"],
    "operating_income": ["OperatingIncomeLoss"],
    "pretax_income": ["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                      "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"],
    "income_tax": ["IncomeTaxExpenseBenefit"],
    "net_income": ["NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"],
    "depreciation": ["DepreciationDepletionAndAmortization", "DepreciationAmortizationAndAccretionNet",
                     "DepreciationAndAmortization", "Depreciation"],
    "cfo": ["NetCashProvidedByUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
    "sbc": ["ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"],
    "dividends": ["PaymentsOfDividendsCommonStock", "PaymentsOfDividends"],
    "buybacks": ["PaymentsForRepurchaseOfCommonStock"],
}
INSTANT = {
    "equity": ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue"],
    "short_term_investments": ["MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
                               "ShortTermInvestments"],
    "debt_noncurrent": ["LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", "LongTermDebt"],
    "debt_current": ["LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent", "DebtCurrent"],
}
SHARES = ["WeightedAverageNumberOfDilutedSharesOutstanding"]


class SecError(Exception):
    pass


def user_agent():
    contact = config.load().get("sec_contact")
    if not contact:
        raise SecError("SEC requires a contact in every request. Run: bl.py config sec_contact \"Your Name you@example.com\"")
    return {"User-Agent": f"buffett-lens {contact}"}


def get_json(url, retries=3):
    for attempt in range(retries):
        time.sleep(0.15)  # SEC allows 10 requests/second
        try:
            req = urllib.request.Request(url, headers=user_agent())
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise SecError(f"Not found: {url}")
            if e.code == 403:
                raise SecError("SEC refused the request (403). Check sec_contact is a real name and email.")
            if attempt == retries - 1:
                raise SecError(f"SEC request failed ({e.code}): {url}")
        except urllib.error.URLError as e:
            if attempt == retries - 1:
                raise SecError(f"Cannot reach SEC ({e.reason}). Check the network.")
        except (TimeoutError, OSError):
            if attempt == retries - 1:
                raise SecError(f"SEC request timed out: {url}")
        time.sleep(3)


def get_text(url, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=user_agent())
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read().decode("utf-8", "replace")
        except (TimeoutError, OSError):
            if attempt == retries - 1:
                raise SecError(f"SEC request timed out: {url}")
            time.sleep(3)


def ticker_to_cik(ticker):
    data = get_json("https://www.sec.gov/files/company_tickers.json")
    table = {v["ticker"].upper(): (v["cik_str"], v["title"]) for v in data.values()}
    key = ticker.upper().replace(".", "-").replace(" ", "-")
    if key not in table:
        raise SecError(f"{ticker} is not in the SEC ticker list (not a US filer, or a typo).")
    return table[key]


def _days(fact):
    return (date.fromisoformat(fact["end"]) - date.fromisoformat(fact["start"])).days


def _annual_flow(rows):
    out = {}
    for f in rows:
        if "start" in f and 350 <= _days(f) <= 380:
            out[f["end"][:4]] = f["val"]  # later filings overwrite restated values
    return out


def _pick_flow(facts_root, names, unit):
    """Merge duration candidates per year: the first tag with an annual 10-K value for that year wins.
    Companies switch tags over time (e.g. NetIncomeLoss -> ProfitLoss), so no single tag covers ten years."""
    out = {}
    for name in names:
        node = facts_root.get("us-gaap", {}).get(name)
        if not node or unit not in node["units"]:
            continue
        rows = [f for f in node["units"][unit] if f.get("form") in ("10-K", "10-K/A")]
        for year, value in _annual_flow(rows).items():
            out.setdefault(year, value)
    return out


def _pick_instant(facts_root, names, unit):
    """Merge instant candidates per year: the first tag with a value for that year wins.

    Returns (values, tags) where tags maps year to the candidate tag that supplied it.
    """
    out = {}
    tags = {}
    for name in names:
        node = facts_root.get("us-gaap", {}).get(name)
        if not node or unit not in node["units"]:
            continue
        for f in node["units"][unit]:
            if f.get("form") in ("10-K", "10-K/A") and "start" not in f:
                year = f["end"][:4]
                if year not in out:
                    out[year] = f["val"]
                    tags[year] = name
    return out, tags


def extract(companyfacts, years=10):
    """Turn a companyfacts document into {metric: {year: value}} for the last `years` fiscal years."""
    root = companyfacts["facts"]
    series = {}
    debt_noncurrent_tags = {}
    for key, names in FLOW.items():
        series[key] = _pick_flow(root, names, "USD")
    for key, names in INSTANT.items():
        values, tags = _pick_instant(root, names, "USD")
        series[key] = values
        if key == "debt_noncurrent":
            debt_noncurrent_tags = tags
    series["shares"] = _pick_flow(root, SHARES, "shares")
    core = ("revenue", "operating_income", "net_income", "cfo")
    all_years = sorted(set().union(*(series[k] for k in core)))[-years:]
    debt_total_years = {y for y, tag in debt_noncurrent_tags.items() if tag == "LongTermDebt" and y in all_years}
    return {"years": all_years, "series": {k: {y: v[y] for y in all_years if y in v} for k, v in series.items()},
            "debt_total_years": debt_total_years}


def derive(data):
    """Per-year ratios and default owner earnings. Missing inputs give None, never a guess."""
    s, out = data["series"], {}
    for y in data["years"]:
        g = lambda k: s[k].get(y)
        rev, ni, shares = g("revenue"), g("net_income"), g("shares")
        da, capex, sbc = g("depreciation"), g("capex"), g("sbc") or 0
        dnc, dc = g("debt_noncurrent"), g("debt_current")
        if y in data.get("debt_total_years", ()):
            debt = dnc
        else:
            debt = (dnc or 0) + (dc or 0) if (dnc is not None or dc is not None) else None
        invested = None if debt is None else (g("equity") or 0) + debt - (g("cash") or 0) - (g("short_term_investments") or 0)
        tax_rate = None
        if g("pretax_income") and g("income_tax") is not None and g("pretax_income") > 0:
            tax_rate = min(max(g("income_tax") / g("pretax_income"), 0), 0.4)
        nopat = g("operating_income") * (1 - (tax_rate if tax_rate is not None else 0.21)) if g("operating_income") else None
        # Default maintenance capex = depreciation, capped by actual capex (a common, conservative proxy).
        maint = min(capex, da) if (capex is not None and da is not None) else capex
        oe = ni + (da or 0) - (maint or 0) - sbc if ni is not None else None
        out[y] = {
            "gross_margin": round(g("gross_profit") / rev, 4) if rev and g("gross_profit") else None,
            "operating_margin": round(g("operating_income") / rev, 4) if rev and g("operating_income") else None,
            "roe": round(ni / g("equity"), 4) if ni is not None and g("equity") and g("equity") > 0 else None,
            "roic": round(nopat / invested, 4) if nopat is not None and invested is not None and invested > 0 else None,
            "capex_to_depreciation": round(capex / da, 2) if capex and da else None,
            "debt_to_equity": round(debt / g("equity"), 2) if debt is not None and g("equity") and g("equity") > 0 else None,
            "owner_earnings": oe,
            "owner_earnings_per_share": round(oe / shares, 4) if oe is not None and shares else None,
            "retained": ni - (g("dividends") or 0) if ni is not None else None,
        }
    return out


COMMON_SPLITS = (2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 30, 40, 50, 100)


def split_factor(companyfacts, annual_shares):
    """Detect a split after the last annual report from two consecutive cover-page share counts.
    Buybacks blur the raw ratio (31.7M -> 774.9M is 24.4x for a 25-for-1 split), so snap it to the
    nearest common split ratio. Returns the factor (25 for 25-for-1, 1/10 for 1-for-10) or 1."""
    rows = companyfacts["facts"].get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", [])
    if not annual_shares:
        return 1
    last_year = max(annual_shares)
    cover = sorted({r["end"]: r["val"] for r in rows if r["end"][:4] >= last_year}.items())
    for (_, before), (_, after) in zip(cover, cover[1:]):
        ratio = after / before
        if ratio >= 1.8:
            return min(COMMON_SPLITS, key=lambda c: abs(c - ratio))
        if ratio <= 1 / 1.8:
            return 1 / min(COMMON_SPLITS, key=lambda c: abs(c - 1 / ratio))
    return 1


def fetch(ticker):
    cik, title = ticker_to_cik(ticker)
    facts = get_json(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json")
    data = extract(facts)
    factor = split_factor(facts, data["series"]["shares"])
    if factor != 1:  # prices from IBKR are split-adjusted, so per-share numbers must use post-split counts
        data["series"]["shares"] = {y: v * factor for y, v in data["series"]["shares"].items()}
    return {
        "ticker": ticker.upper(), "name": facts.get("entityName") or title, "cik": cik,
        "fetched": date.today().isoformat(), "source": f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json",
        "split_factor": factor,
        "years": data["years"], "series": data["series"], "derived": derive(data),
    }
