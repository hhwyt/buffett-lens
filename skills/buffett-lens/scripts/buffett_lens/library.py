"""The company library: one JSON file per analysis, kept in the user's private library folder."""
import json
import re
from datetime import date

from . import config, valuation

VERDICTS = ("buy", "wait", "hard", "avoid")
STATUSES = ("ok", "warn", "bad")
MOAT_TRENDS = ("widening", "stable", "narrowing", "unclear")


def _dir(name):
    path = config.library_dir() / name
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json(path, data):
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


def read_json(path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def facts_path(ticker):
    return _dir("facts") / f"{ticker.upper()}.json"


def company_path(ticker):
    return _dir("companies") / f"{ticker.upper()}.json"


def validate_analysis(a):
    errors = []
    need = ["ticker", "verdict", "summary", "quick_filter"]
    errors += [f"missing field: {k}" for k in need if k not in a]
    if a.get("verdict") not in VERDICTS:
        errors.append(f"verdict must be one of {VERDICTS}")
    qf = a.get("quick_filter", [])
    if len(qf) != 8 or not all(isinstance(q.get("pass"), bool) for q in qf):
        errors.append("quick_filter must have 8 items, each with a boolean 'pass'")
    if a.get("verdict") in ("buy", "wait"):
        v = a.get("valuation") or {}
        for k in ("owner_earnings_per_share", "growth", "rate"):
            if not isinstance(v.get(k), (int, float)):
                errors.append(f"valuation.{k} must be a number for verdict {a.get('verdict')}")
        if not a.get("assumptions"):
            errors.append("assumptions: list 3-5 key assumptions")
        if not a.get("wrong_signals"):
            errors.append("wrong_signals: list what would prove the thesis wrong")
    for m in a.get("moats", []):
        if m.get("trend") not in MOAT_TRENDS:
            errors.append(f"moats[].trend must be one of {MOAT_TRENDS}")
    for s in a.get("sell_checks", []):
        if s.get("status") not in STATUSES:
            errors.append(f"sell_checks[].status must be one of {STATUSES}")
    for q in a.get("letter_refs", []):
        if not re.fullmatch(r"[a-z0-9-]+", str(q)):
            errors.append(f"letter_refs must be excerpt ids from references/letters.json, got {q!r}")
    return errors


def save_analysis(a):
    errors = validate_analysis(a)
    if errors:
        raise SystemExit("Analysis not saved:\n- " + "\n- ".join(errors))
    cfg = config.load()
    a["ticker"] = a["ticker"].upper()
    a.setdefault("analyzed", date.today().isoformat())
    v = a.get("valuation")
    if v and a["verdict"] in ("buy", "wait"):
        v.setdefault("required_margin", cfg["required_margin"])
        price = (a.get("price") or {}).get("close")
        v["result"] = valuation.summary(v["owner_earnings_per_share"], price, v["growth"], v["rate"], v["required_margin"])
    history = (read_json(company_path(a["ticker"])) or {}).get("history", [])
    history.append({"date": a["analyzed"], "verdict": a["verdict"], "price": (a.get("price") or {}).get("close")})
    a["history"] = history[-20:]
    write_json(company_path(a["ticker"]), a)
    return a


def companies():
    out = []
    for p in sorted(_dir("companies").glob("*.json")):
        a = read_json(p)
        a["facts"] = read_json(facts_path(a["ticker"]))
        out.append(a)
    return out


def special(name, data=None):
    """Read or write one of the single-file datasets: holdings, berkshire, screen, alerts."""
    path = config.library_dir() / f"_{name}.json"
    if data is None:
        return read_json(path)
    write_json(path, data)
    return data


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "business"


def save_business(b):
    for k in ("name", "answers", "scores", "weakest"):
        if k not in b:
            raise SystemExit(f"Business scorecard not saved: missing field {k}")
    b.setdefault("analyzed", date.today().isoformat())
    write_json(_dir("business") / f"{slug(b['name'])}.json", b)
    return b


def businesses():
    return [read_json(p) for p in sorted(_dir("business").glob("*.json"))]
