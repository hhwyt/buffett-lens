"""Daily job (alerts + new 13F check) via launchd on macOS or Task Scheduler on Windows.
Create it only after the user agrees."""
import os
import plistlib
import subprocess
import sys
from pathlib import Path

from . import config

LABEL = "com.buffett-lens.daily"
TASK = "buffett-lens-daily"
BL = Path(__file__).resolve().parents[1] / "bl.py"


def _plist_path():
    return Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"


def install(hour=8, minute=0):
    log = config.CONFIG_DIR / "daily.log"
    config.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if config.is_windows():
        cmd = f'"{sys.executable}" "{BL}" daily --notify'
        subprocess.run(["schtasks", "/Create", "/F", "/SC", "DAILY", "/TN", TASK, "/TR", cmd,
                        "/ST", f"{hour:02d}:{minute:02d}"], check=True)
        return f"Task Scheduler task '{TASK}' runs every day at {hour:02d}:{minute:02d}."
    plist = {
        "Label": LABEL, "ProgramArguments": [sys.executable, str(BL), "daily", "--notify"],
        "StartCalendarInterval": {"Hour": hour, "Minute": minute},
        "StandardOutPath": str(log), "StandardErrorPath": str(log), "RunAtLoad": False,
        # launchd starts jobs with a bare PATH (/usr/bin:/bin...), so uv in Homebrew or ~/.local/bin would be missing.
        "EnvironmentVariables": {"PATH": os.environ.get("PATH", "/usr/bin:/bin:/usr/sbin:/sbin")},
    }
    path = _plist_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["launchctl", "unload", str(path)], capture_output=True)
    path.write_bytes(plistlib.dumps(plist))
    subprocess.run(["launchctl", "load", str(path)], check=True)
    return f"launchd job {LABEL} runs every day at {hour:02d}:{minute:02d}; log: {log}"


def remove():
    if config.is_windows():
        subprocess.run(["schtasks", "/Delete", "/F", "/TN", TASK], capture_output=True)
        return f"Removed task {TASK}."
    path = _plist_path()
    subprocess.run(["launchctl", "unload", str(path)], capture_output=True)
    if path.exists():
        path.unlink()
    return f"Removed {path}."


def notify(title, message):
    try:
        if config.is_windows():
            t, m = title.replace("'", "''"), message.replace("'", "''")
            ps = ("Add-Type -AssemblyName System.Windows.Forms; $n = New-Object System.Windows.Forms.NotifyIcon; "
                  "$n.Icon = [System.Drawing.SystemIcons]::Information; $n.Visible = $true; "
                  f"$n.ShowBalloonTip(10000, '{t}', '{m}', 'Info'); Start-Sleep 11; $n.Dispose()")
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=30)
        else:
            esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
            script = f'display notification "{esc(message)}" with title "{esc(title)}"'
            subprocess.run(["osascript", "-e", script], capture_output=True, timeout=10)
    except Exception:  # noqa: BLE001 - a missed notification must not fail the job
        pass
