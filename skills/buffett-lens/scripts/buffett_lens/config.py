"""User settings and paths. Everything private lives outside the repository."""
import json
import os
import platform
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("BUFFETT_LENS_HOME", Path.home() / ".buffett-lens"))
CONFIG_FILE = CONFIG_DIR / "config.json"
SKILL_DIR = Path(__file__).resolve().parents[2]

DEFAULTS = {
    "language": None,  # "zh" or "en"; asked on first run
    "sec_contact": None,  # "Name email@example.com"; SEC requires a contact in the User-Agent
    "library_dir": str(Path.home() / "buffett-lens-library"),
    "ib_host": "127.0.0.1",
    "ib_port": None,  # detected by preflight: 4001/4002 (Gateway) or 7496/7497 (TWS)
    "opportunity_cost": 0.05,
    "required_margin": 0.25,
}

LANGUAGES = {"zh": "中文", "en": "English"}


def load():
    data = dict(DEFAULTS)
    if CONFIG_FILE.exists():
        data.update(json.loads(CONFIG_FILE.read_text(encoding="utf-8")))
    return data


def save(data):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def set_value(key, value):
    if key not in DEFAULTS:
        raise SystemExit(f"Unknown setting: {key}. Known: {', '.join(DEFAULTS)}")
    if key == "language" and value not in LANGUAGES:
        raise SystemExit("language must be zh or en")
    if key in ("ib_port",):
        value = int(value)
    if key in ("opportunity_cost", "required_margin"):
        value = float(value)
    data = load()
    data[key] = value
    save(data)
    return data


def library_dir():
    path = Path(load()["library_dir"]).expanduser()
    path.mkdir(parents=True, exist_ok=True)
    return path


def is_windows():
    return platform.system() == "Windows"
