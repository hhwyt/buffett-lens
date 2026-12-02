"""Berkshire Hathaway's 13F holdings from SEC EDGAR, last eight quarters."""
import re
import xml.etree.ElementTree as ET

from . import sec

BERKSHIRE_CIK = 1067983


def filings(limit=8):
    sub = sec.get_json(f"https://data.sec.gov/submissions/CIK{BERKSHIRE_CIK:010d}.json")
    recent = sub["filings"]["recent"]
    rows = [
        {"accession": acc, "filed": filed, "period": period}
        for form, acc, filed, period in zip(recent["form"], recent["accessionNumber"], recent["filingDate"], recent["reportDate"])
        if form == "13F-HR"
    ]
    seen, out = set(), []
    for r in rows:  # amendments can repeat a period; keep the newest original filing per period
        if r["period"] not in seen:
            seen.add(r["period"])
            out.append(r)
    return out[:limit]


def parse_info_table(xml_text, period):
    root = ET.fromstring(xml_text)
    ns = {"n": root.tag.split("}")[0].strip("{")} if root.tag.startswith("{") else {"n": ""}
    q = (lambda el, tag: el.find(f"n:{tag}", ns)) if ns["n"] else (lambda el, tag: el.find(tag))
    holdings = {}
    for row in root:
        name = q(row, "nameOfIssuer").text.strip()
        cls = (q(row, "titleOfClass").text or "").strip()
        value = float(q(row, "value").text)
        shares = float(q(q(row, "shrsOrPrnAmt"), "sshPrnamt").text)
        key = f"{name} {cls}".strip()
        h = holdings.setdefault(key, {"issuer": name, "class": cls, "cusip": q(row, "cusip").text, "value": 0.0, "shares": 0.0})
        h["value"] += value
        h["shares"] += shares
    # Filings for periods before 2023 report value in thousands of dollars.
    scale = 1000 if period < "2022-12-31" else 1
    for h in holdings.values():
        h["value"] *= scale
    return sorted(holdings.values(), key=lambda h: -h["value"])


def info_table(accession, period):
    folder = f"https://www.sec.gov/Archives/edgar/data/{BERKSHIRE_CIK}/{accession.replace('-', '')}/"
    index = sec.get_json(folder + "index.json")
    names = [i["name"] for i in index["directory"]["item"] if i["name"].lower().endswith(".xml")]
    table = next((n for n in names if "primary_doc" not in n.lower()), None)
    if not table:
        raise sec.SecError(f"No information table in {folder}")
    return parse_info_table(sec.get_text(folder + table), period)


def changes(current, previous):
    prev = {h["issuer"] + h["class"]: h for h in previous}
    cur = {h["issuer"] + h["class"]: h for h in current}
    out = []
    for k, h in cur.items():
        p = prev.get(k)
        if not p:
            out.append({"issuer": h["issuer"], "change": "new", "shares_delta": h["shares"], "value": h["value"]})
        elif abs(h["shares"] - p["shares"]) / p["shares"] > 0.005:
            kind = "added" if h["shares"] > p["shares"] else "reduced"
            out.append({"issuer": h["issuer"], "change": kind, "shares_delta": h["shares"] - p["shares"],
                        "pct": round(h["shares"] / p["shares"] - 1, 4), "value": h["value"]})
    for k, p in prev.items():
        if k not in cur:
            out.append({"issuer": p["issuer"], "change": "sold", "shares_delta": -p["shares"], "value": 0})
    return sorted(out, key=lambda c: ["new", "added", "reduced", "sold"].index(c["change"]))


def fetch(limit=8):
    quarters = []
    for f in filings(limit):
        quarters.append({"period": f["period"], "filed": f["filed"], "accession": f["accession"],
                         "holdings": info_table(f["accession"], f["period"])})
    quarters.sort(key=lambda q: q["period"])
    for i in range(1, len(quarters)):
        quarters[i]["changes"] = changes(quarters[i]["holdings"], quarters[i - 1]["holdings"])
    return {"cik": BERKSHIRE_CIK, "quarters": quarters}


def latest_filed():
    rows = filings(1)
    return rows[0]["accession"] if rows else None


def issuer_ticker_hint(issuer):
    """Short display name for an issuer, e.g. 'APPLE INC' -> 'Apple'."""
    name = re.sub(r"\b(INC|CORP|CO|COM|DEL|NEW|LTD|PLC|HLDGS?|GROUP|CL [AB])\b\.?", "", issuer, flags=re.I)
    return re.sub(r"\s+", " ", name).strip().title()
