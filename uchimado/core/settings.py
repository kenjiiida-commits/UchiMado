"""うち窓の設定（~/.config/uchimado/settings.json）"""

import json
from pathlib import Path

SETTINGS_FILE = Path.home() / ".config" / "uchimado" / "settings.json"
DEFAULTS = {"layout": "auto"}   # auto / jp / us


def load() -> dict:
    d = dict(DEFAULTS)
    try:
        d.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
    except Exception:
        pass
    return d


def save(d: dict):
    try:
        SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        SETTINGS_FILE.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass
