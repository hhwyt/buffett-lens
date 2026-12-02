"""Build one self-contained HTML file (data + page) in the library folder and open it.
A single file works from file:// on both macOS and Windows with no server."""
import json
import webbrowser
from datetime import datetime

from . import config, library

VIEWER = config.SKILL_DIR / "viewer"
LETTERS = config.SKILL_DIR / "references" / "letters.json"


def build():
    cfg = config.load()
    data = {
        "built": datetime.now().isoformat(timespec="minutes"),
        "language": cfg.get("language") or "zh",
        "rate": cfg["opportunity_cost"], "requiredMargin": cfg["required_margin"],
        "companies": library.companies(),
        "holdings": library.special("holdings"),
        "berkshire": library.special("berkshire"),
        "screen": library.special("screen"),
        "alerts": library.special("alerts"),
        "businesses": library.businesses(),
        "letters": json.loads(LETTERS.read_text(encoding="utf-8")),
    }
    html = (VIEWER / "index.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("/*STYLE*/", (VIEWER / "style.css").read_text(encoding="utf-8"))
    html = html.replace("/*DATA*/", f"window.BL_DATA = {payload};")
    html = html.replace("/*APP*/", (VIEWER / "app.js").read_text(encoding="utf-8"))
    out = config.library_dir() / "buffett-lens.html"
    out.write_text(html, encoding="utf-8")
    return out


def open_page(route=""):
    path = build()
    url = path.resolve().as_uri() + (f"#{route}" if route else "")
    webbrowser.open(url)
    return url
