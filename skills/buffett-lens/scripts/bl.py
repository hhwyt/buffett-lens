#!/usr/bin/env python3
"""buffett-lens command line. Run `bl.py -h` for commands. Python standard library only."""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from buffett_lens import berkshire, config, ibkr, library, preflight, schedule, screen, sec, valuation, viewer  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):  # Windows consoles default to a legacy code page
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


def out(obj):
    print(json.dumps(obj, indent=1, ensure_ascii=False) if not isinstance(obj, str) else obj)


def get_price(ticker, manual):
    if manual is not None:
        return {"close": manual, "date": date.today().isoformat(), "source": "user"}
    try:
        r = ibkr.prices([ticker])
    except ibkr.IbkrError as e:
        raise SystemExit(f"{e}\nOr ask the user for the current price and pass --price.")
    if ticker not in r["prices"]:
        raise SystemExit(f"IBKR had no price for {ticker}: {r['errors'].get(ticker)}. Pass --price instead.")
    return dict(r["prices"][ticker], source="ibkr")


def cmd_preflight(a):
    text, data = preflight.report(online=not a.offline)
    out(data if a.json else text)


def cmd_config(a):
    if a.key is None:
        out(config.load())
    else:
        config.set_value(a.key, a.value)
        out(f"{a.key} = {a.value}")


def cmd_fetch(a):
    t = a.ticker.upper()
    facts = sec.fetch(t)
    facts["price"] = get_price(t, a.price) if (a.price is not None or not a.no_price) else None
    if a.history:
        try:
            facts["price_history"] = ibkr.price_history([t])["history"].get(t)
        except ibkr.IbkrError as e:
            facts["price_history"] = None
            print(f"note: no price history ({e}); the $1 test will use retained earnings only.", file=sys.stderr)
    library.write_json(library.facts_path(t), facts)
    d = facts["derived"]
    out({"ticker": t, "name": facts["name"], "years": facts["years"], "price": facts["price"],
         "saved": str(library.facts_path(t)),
         "per_year": {y: {k: d[y][k] for k in ("roic", "gross_margin", "operating_margin", "owner_earnings_per_share", "capex_to_depreciation", "debt_to_equity")} for y in facts["years"]}})


def cmd_value(a):
    cfg = config.load()
    out(valuation.summary(a.oe, a.price, a.growth, a.rate if a.rate is not None else cfg["opportunity_cost"],
                          a.margin if a.margin is not None else cfg["required_margin"]))


def cmd_save(a):
    data = json.loads(Path(a.file).read_text(encoding="utf-8"))
    facts = library.read_json(library.facts_path(data.get("ticker", "")))
    if facts and "price" not in data:
        data["price"] = facts.get("price")
    if facts and not data.get("name"):
        data["name"] = (facts.get("name") or "").title()
    saved = library.save_analysis(data)
    out({"saved": str(library.company_path(saved["ticker"])), "verdict": saved["verdict"],
         "valuation": (saved.get("valuation") or {}).get("result", {}).get("intrinsic_value")})


def cmd_holdings(a):
    r = ibkr.positions()
    rows = []
    for p in r["positions"]:
        price = r["prices"].get(p["ticker"], {}).get("close")
        company = library.read_json(library.company_path(p["ticker"]))
        rows.append(dict(p, price=price, analyzed=bool(company), verdict=(company or {}).get("verdict"),
                         analyzed_on=(company or {}).get("analyzed")))
    data = {"date": date.today().isoformat(), "positions": rows, "errors": r["errors"]}
    library.special("holdings", data)
    out(data)


def check_alerts(cfg):
    comps = [c for c in library.companies() if c["verdict"] in ("buy", "wait") and c.get("valuation")]
    held = {p["ticker"] for p in (library.special("holdings") or {}).get("positions", [])}
    prices = ibkr.prices([c["ticker"] for c in comps])["prices"] if comps else {}
    hits = []
    for c in comps:
        v = c["valuation"]
        val = valuation.intrinsic_value(v["owner_earnings_per_share"], v["growth"], v["rate"])
        buy = valuation.buy_price(val, v.get("required_margin", cfg["required_margin"]))
        p = prices.get(c["ticker"], {}).get("close")
        if p is None:
            continue
        hits.append({"ticker": c["ticker"], "price": p, "buy_price": round(buy, 2), "value": round(val, 2),
                     "distance": round(p / buy - 1, 4), "in_zone": p <= buy, "held": c["ticker"] in held})
    hits.sort(key=lambda h: h["distance"])
    data = {"date": date.today().isoformat(), "items": hits}
    library.special("alerts", data)
    return data


def cmd_alerts(a):
    data = check_alerts(config.load())
    zone = [h for h in data["items"] if h["in_zone"]]
    if a.notify and zone:
        schedule.notify("buffett-lens", "Buy zone: " + ", ".join(f"{h['ticker']} {h['price']}" for h in zone))
    out(data)


def cmd_daily(a):
    cfg, notes = config.load(), []
    try:
        data = check_alerts(cfg)
        zone = [h["ticker"] for h in data["items"] if h["in_zone"]]
        if zone:
            notes.append("Buy zone: " + ", ".join(zone))
    except ibkr.IbkrError as e:
        notes.append(f"Alerts skipped: {e}".splitlines()[0])
    try:
        latest = berkshire.latest_filed()
        old = library.special("berkshire") or {}
        if latest and latest not in [q["accession"] for q in old.get("quarters", [])]:
            library.special("berkshire", berkshire.fetch())
            notes.append("New Berkshire 13F")
    except sec.SecError as e:
        notes.append(f"13F skipped: {e}")
    viewer.build()
    if a.notify and notes:
        schedule.notify("buffett-lens", "; ".join(notes))
    out("\n".join(notes) or "Nothing new.")


def cmd_screen(a):
    tickers = [t.upper() for t in a.tickers]
    prices = {}
    if not a.no_price:
        try:
            prices = {k: v["close"] for k, v in ibkr.prices(tickers)["prices"].items()}
        except ibkr.IbkrError as e:
            print(f"note: screening without prices ({e.args[0].splitlines()[0]})", file=sys.stderr)
    rows, errors = [], {}
    for t in tickers:
        try:
            facts = sec.fetch(t)
            library.write_json(library.facts_path(t), dict(facts, price={"close": prices[t], "source": "ibkr"} if t in prices else None))
            rows.append(screen.metrics(facts, prices.get(t), config.load()["opportunity_cost"]))
        except sec.SecError as e:
            errors[t] = str(e)
    data = {"date": date.today().isoformat(), "rows": sorted(rows, key=lambda r: -r["quality_score"]), "errors": errors}
    library.special("screen", data)
    out(data)


def cmd_berkshire(a):
    data = berkshire.fetch(a.quarters)
    library.special("berkshire", data)
    last = data["quarters"][-1]
    out({"latest_period": last["period"], "filed": last["filed"], "top10": [
        {"issuer": h["issuer"], "value": h["value"]} for h in last["holdings"][:10]], "changes": last.get("changes", [])})


def cmd_business(a):
    b = library.save_business(json.loads(Path(a.file).read_text(encoding="utf-8")))
    out(f"Saved scorecard for {b['name']} (private, in your library folder).")


def cmd_open(a):
    out(viewer.open_page(a.route or ""))


def cmd_build(a):
    out(str(viewer.build()))


def cmd_schedule(a):
    out(schedule.install(a.hour) if a.action == "install" else schedule.remove())


def main():
    p = argparse.ArgumentParser(prog="bl.py", description="buffett-lens: analyze US companies with Buffett's framework")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("preflight", help="check what works on this machine"); s.add_argument("--json", action="store_true"); s.add_argument("--offline", action="store_true"); s.set_defaults(f=cmd_preflight)
    s = sub.add_parser("config", help="show or change a setting"); s.add_argument("key", nargs="?"); s.add_argument("value", nargs="?"); s.set_defaults(f=cmd_config)
    s = sub.add_parser("fetch", help="10 years of SEC financials + price"); s.add_argument("ticker"); s.add_argument("--price", type=float); s.add_argument("--no-price", action="store_true"); s.add_argument("--history", action="store_true", help="10y monthly prices from IBKR for the $1 test"); s.set_defaults(f=cmd_fetch)
    s = sub.add_parser("value", help="owner-earnings valuation"); s.add_argument("--oe", type=float, required=True); s.add_argument("--price", type=float); s.add_argument("--growth", type=float, required=True); s.add_argument("--rate", type=float); s.add_argument("--margin", type=float); s.set_defaults(f=cmd_value)
    s = sub.add_parser("save", help="validate and save an analysis JSON"); s.add_argument("file"); s.set_defaults(f=cmd_save)
    s = sub.add_parser("holdings", help="read positions from IBKR"); s.set_defaults(f=cmd_holdings)
    s = sub.add_parser("alerts", help="which analyzed companies are in the buy zone"); s.add_argument("--notify", action="store_true"); s.set_defaults(f=cmd_alerts)
    s = sub.add_parser("daily", help="alerts + new 13F check (used by the scheduled job)"); s.add_argument("--notify", action="store_true"); s.set_defaults(f=cmd_daily)
    s = sub.add_parser("screen", help="numbers-only screen of many tickers"); s.add_argument("tickers", nargs="+"); s.add_argument("--no-price", action="store_true"); s.set_defaults(f=cmd_screen)
    s = sub.add_parser("berkshire", help="Berkshire 13F holdings and changes"); s.add_argument("--quarters", type=int, default=8); s.set_defaults(f=cmd_berkshire)
    s = sub.add_parser("business", help="save a private scorecard for your own business"); s.add_argument("file"); s.set_defaults(f=cmd_business)
    s = sub.add_parser("open", help="build the page and open it"); s.add_argument("route", nargs="?"); s.set_defaults(f=cmd_open)
    s = sub.add_parser("build", help="build the page without opening it"); s.set_defaults(f=cmd_build)
    s = sub.add_parser("schedule", help="install or remove the daily job"); s.add_argument("action", choices=["install", "remove"]); s.add_argument("--hour", type=int, default=8); s.set_defaults(f=cmd_schedule)
    a = p.parse_args()
    try:
        a.f(a)
    except (sec.SecError, ibkr.IbkrError) as e:
        raise SystemExit(str(e))


if __name__ == "__main__":
    main()
