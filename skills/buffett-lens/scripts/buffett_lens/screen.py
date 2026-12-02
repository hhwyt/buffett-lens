"""Watchlist screen: numbers only, no judgment. The agent decides which names deserve a full analysis."""
from statistics import mean, pstdev

from . import valuation


def metrics(facts, price=None, rate=0.05):
    years = facts["years"][-5:]
    d = facts["derived"]
    roic = [d[y]["roic"] for y in years if d[y]["roic"] is not None]
    gm = [d[y]["gross_margin"] for y in years if d[y]["gross_margin"] is not None]
    de = d[years[-1]]["debt_to_equity"] if years else None
    oe = [d[y]["owner_earnings_per_share"] for y in years if d[y]["owner_earnings_per_share"] is not None]
    oe_norm = mean(oe) if oe else None
    # Quality score 0-100: returns on capital (60), margin stability (25), low leverage (15).
    score = 0.0
    if roic:
        score += min(mean(roic) / 0.25, 1) * 60
    if len(gm) >= 3:
        score += max(0.0, 1 - pstdev(gm) / 0.05) * 25
    if de is not None:
        score += max(0.0, 1 - de / 2) * 15
    out = {
        "ticker": facts["ticker"], "name": facts["name"], "years": years,
        "roic_avg_5y": round(mean(roic), 4) if roic else None,
        "gross_margin_stdev_5y": round(pstdev(gm), 4) if len(gm) >= 3 else None,
        "debt_to_equity": de, "owner_earnings_per_share_5y_avg": round(oe_norm, 4) if oe_norm else None,
        "quality_score": round(score), "price": price,
    }
    if price and oe_norm and oe_norm > 0:
        out["implied_growth"] = round(valuation.implied_growth(oe_norm, price, rate), 4)
        out["no_growth_value"] = round(oe_norm / rate, 2)
    return out
