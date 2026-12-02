"""Owner-earnings valuation. The viewer re-implements the same formula in JavaScript (viewer/app.js)."""


def intrinsic_value(owner_earnings, growth, rate, years=10):
    """Ten years of growth at `growth`, then no growth at all (conservative), discounted at `rate`."""
    if rate <= 0:
        raise ValueError("rate must be positive")
    value, cash = 0.0, owner_earnings
    for t in range(1, years + 1):
        cash *= 1 + growth
        value += cash / (1 + rate) ** t
    return value + (cash / rate) / (1 + rate) ** years


def margin_of_safety(price, value):
    return 1 - price / value if value > 0 else None


def implied_growth(owner_earnings, price, rate):
    """The ten-year growth rate that makes intrinsic value equal the price."""
    if owner_earnings <= 0:
        return None
    lo, hi = -0.3, 0.6
    for _ in range(80):
        mid = (lo + hi) / 2
        if intrinsic_value(owner_earnings, mid, rate) > price:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def buy_price(value, required_margin):
    return value * (1 - required_margin)


def summary(owner_earnings, price, growth, rate, required_margin):
    value = intrinsic_value(owner_earnings, growth, rate)
    return {
        "owner_earnings_per_share": owner_earnings, "price": price, "growth": growth, "rate": rate,
        "intrinsic_value": round(value, 2),
        "no_growth_value": round(owner_earnings / rate, 2),
        "margin_of_safety": round(margin_of_safety(price, value), 4) if price else None,
        "implied_growth": round(implied_growth(owner_earnings, price, rate), 4) if price and owner_earnings > 0 else None,
        "buy_price": round(buy_price(value, required_margin), 2),
        "sensitivity": [
            {"rate": r, "growth": g, "margin": round(margin_of_safety(price, intrinsic_value(owner_earnings, g, r)), 4)}
            for r in (0.04, 0.05, 0.06, 0.08, 0.10) for g in (-0.02, 0.0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12)
        ] if price else [],
    }
