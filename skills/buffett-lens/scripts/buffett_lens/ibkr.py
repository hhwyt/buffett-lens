"""Read-only access to IB Gateway / TWS through ib_async, run in a throwaway uv environment.

Nothing here places, changes or cancels orders: the connection is opened with readonly=True.
"""
import json
import random
import shutil
import socket
import subprocess
import tempfile

from . import config

CANDIDATE_PORTS = [4001, 7496, 4002, 7497]  # Gateway live, TWS live, Gateway paper, TWS paper


class IbkrError(Exception):
    pass


def port_open(host, port, timeout=1.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def detect_port():
    cfg = config.load()
    ports = [cfg["ib_port"]] if cfg.get("ib_port") else CANDIDATE_PORTS
    for port in ports:
        if port_open(cfg["ib_host"], port):
            return port
    return None


_SCRIPT = r'''
import json, sys
from ib_async import IB, Stock
from ib_async.ib import StartupFetch
args = json.loads(sys.argv[1])
ib = IB()
ib.RequestTimeout = 30  # a logged-out Gateway accepts connections but never answers; fail fast
ib.connect(args["host"], args["port"], clientId=args["client_id"], timeout=20, readonly=True, fetchFields=StartupFetch(0))
ib.reqMarketDataType(3)
out = {"prices": {}, "history": {}, "positions": [], "errors": {}}
for t in args.get("prices", []):
    try:
        c = Stock(t.replace(" ", "."), "SMART", "USD"); ib.qualifyContracts(c)
        bars = ib.reqHistoricalData(c, "", "1 M", "1 day", "TRADES", True, timeout=60)
        out["prices"][t] = {"close": bars[-1].close, "date": str(bars[-1].date)}
    except Exception as e:
        out["errors"][t] = str(e)
for t in args.get("history", []):
    try:
        c = Stock(t.replace(" ", "."), "SMART", "USD"); ib.qualifyContracts(c)
        bars = ib.reqHistoricalData(c, "", "10 Y", "1 month", "TRADES", True, timeout=90)
        out["history"][t] = [[str(b.date)[:7], b.close] for b in bars]
    except Exception as e:
        out["errors"][t] = str(e)
if args.get("positions"):
    for p in ib.positions():
        if p.contract.secType == "STK" and p.position:
            out["positions"].append({"ticker": p.contract.symbol, "shares": p.position, "avg_cost": p.avgCost,
                                     "currency": p.contract.currency, "account": p.account[-4:]})
ib.disconnect()
print("BL_JSON" + json.dumps(out))
'''


def _run(request):
    if not shutil.which("uv"):
        raise IbkrError("uv is not installed; IBKR features need it (run preflight for install steps).")
    port = detect_port()
    if not port:
        raise IbkrError("No IB Gateway or TWS is listening (tried ports 4001, 7496, 4002, 7497). "
                        "Start it, log in, and enable the API in its settings.")
    cfg = config.load()
    request = dict(request, host=cfg["ib_host"], port=port, client_id=random.randint(100, 999))
    proc = subprocess.run(
        ["uv", "run", "-q", "--no-project", "--with", "ib_async>=2.0,<3", "python", "-I", "-c", _SCRIPT, json.dumps(request)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, cwd=tempfile.gettempdir())
    line = next((l for l in proc.stdout.splitlines() if l.startswith("BL_JSON")), None)
    if proc.returncode or not line:
        raise IbkrError("IBKR request failed: " + (proc.stderr.strip()[-400:] or "no output") +
                        "\nIf the port is open but requests time out, IB Gateway is probably waiting for second-factor approval: approve the login in IBKR Mobile on your phone (or log in to IB Gateway again).")
    return json.loads(line[len("BL_JSON"):])


def prices(tickers):
    return _run({"prices": list(tickers)})


def price_history(tickers):
    return _run({"history": list(tickers)})


def positions():
    result = _run({"positions": True})
    tickers = sorted({p["ticker"] for p in result["positions"]})
    if tickers:
        result.update({k: v for k, v in prices(tickers).items() if k in ("prices", "errors")})
    return result
