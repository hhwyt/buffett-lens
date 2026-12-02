"""Check what this machine can do, feature by feature. Missing pieces come with install steps;
the agent installs only after the user agrees, and otherwise turns that feature off."""
import os
import platform
import shutil
import sys
import urllib.request

from . import config, ibkr

FEATURES = {
    "company": ("Company check-up (scenario 1)", ["python", "language", "sec_contact", "sec_network", "library"]),
    "screen": ("Watchlist screen (scenario 4)", ["python", "language", "sec_contact", "sec_network", "library"]),
    "berkshire": ("Berkshire 13F tracking (scenario 5)", ["python", "language", "sec_contact", "sec_network", "library"]),
    "letters": ("Shareholder-letter map (scenario 6)", ["python", "language", "library"]),
    "business": ("Your own business (scenario 7)", ["python", "language", "library"]),
    "price": ("Live price from IBKR (otherwise the user types a price)", ["uv", "ibkr"]),
    "holdings": ("Holdings check-up (scenario 2)", ["python", "language", "sec_contact", "sec_network", "library", "uv", "ibkr"]),
    "alerts": ("Mr. Market alerts (scenario 3)", ["python", "language", "library", "uv", "ibkr"]),
    "schedule": ("Run alerts and 13F tracking automatically every day", ["python", "uv", "ibkr", "scheduler"]),
}


def install_steps(check):
    win = config.is_windows()
    steps = {
        "python": ("Install Python 3.9+: winget install Python.Python.3.12 (or https://www.python.org/downloads/). "
                   "Turn off the Microsoft Store 'python' alias in Settings > Apps > App execution aliases."
                   if win else "Install Python 3.9+: xcode-select --install, or brew install python, or https://www.python.org/downloads/"),
        "language": "Ask the user to choose 中文 or English, then: bl.py config language zh|en",
        "sec_contact": "Ask the user for a name and email for the SEC User-Agent, then: bl.py config sec_contact \"Name email\"",
        "sec_network": "Cannot reach https://data.sec.gov. Check the network or proxy.",
        "library": "Pick a writable folder: bl.py config library_dir <path>",
        "uv": ("Install uv (about 30 MB): winget install --id=astral-sh.uv -e" if win
               else "Install uv (about 30 MB): brew install uv, or curl -LsSf https://astral.sh/uv/install.sh | sh"),
        "ibkr": ("Install IB Gateway (or TWS) from https://www.interactivebrokers.com/en/trading/ibgateway-stable.php, "
                 "log in yourself, then in Configure > Settings > API > Settings tick 'Enable ActiveX and Socket Clients' "
                 "and 'Read-Only API'. The user must log in; the agent never handles the password."),
        "scheduler": "Task Scheduler (schtasks) is missing." if win else "launchctl is missing.",
    }
    return steps[check]


def run_checks(online=True):
    cfg = config.load()
    results = {}
    results["python"] = (sys.version_info >= (3, 9), platform.python_version())
    results["language"] = (cfg.get("language") in config.LANGUAGES, cfg.get("language") or "not chosen")
    results["sec_contact"] = (bool(cfg.get("sec_contact")), cfg.get("sec_contact") or "not set")
    if online:
        try:
            urllib.request.urlopen(urllib.request.Request(
                "https://data.sec.gov/submissions/CIK0001067983.json",
                headers={"User-Agent": f"buffett-lens {cfg.get('sec_contact') or 'preflight check'}"}), timeout=15).close()
            results["sec_network"] = (True, "reachable")
        except Exception as e:  # noqa: BLE001 - any failure means unreachable
            results["sec_network"] = (False, str(e)[:120])
    else:
        results["sec_network"] = (True, "not checked")
    try:
        lib = config.library_dir()
        probe = lib / ".write-test"
        probe.write_text("ok")
        probe.unlink()
        results["library"] = (True, str(lib))
    except OSError as e:
        results["library"] = (False, str(e))
    results["uv"] = (bool(shutil.which("uv")), shutil.which("uv") or "not found")
    port = ibkr.detect_port()
    results["ibkr"] = (bool(port), f"{cfg['ib_host']}:{port}" if port else "no Gateway/TWS listening")
    if port and not cfg.get("ib_port"):
        config.set_value("ib_port", port)
    sched = shutil.which("schtasks") if config.is_windows() else shutil.which("launchctl")
    results["scheduler"] = (bool(sched), sched or "not found")
    return results


def report(online=True):
    results = run_checks(online)
    lines = [f"buffett-lens preflight on {platform.system()} {platform.release()}", ""]
    for name, (ok, detail) in results.items():
        lines.append(f"[{'ok' if ok else 'MISSING'}] {name}: {detail}")
        if not ok:
            lines.append(f"      fix: {install_steps(name)}")
    lines += ["", "Features:"]
    features = {}
    for key, (label, needs) in FEATURES.items():
        missing = [n for n in needs if not results[n][0]]
        features[key] = {"ok": not missing, "missing": missing}
        lines.append(f"  {'ON ' if not missing else 'OFF'} {key}: {label}" + (f"  (needs: {', '.join(missing)})" if missing else ""))
    if not features["price"]["ok"]:
        lines.append("  Without IBKR, ask the user for today's price and pass --price.")
    return "\n".join(lines), {"checks": {k: {"ok": v[0], "detail": v[1]} for k, v in results.items()}, "features": features,
                              "platform": platform.system(), "python": sys.executable, "cwd": os.getcwd()}
