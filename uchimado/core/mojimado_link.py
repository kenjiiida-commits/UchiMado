"""もじ窓との連携

もじ窓は調べた結果を ~/.config/mojimado/status.json に保存している。
  keyboard_layout : "jp" / "us"
  framework       : "ibus" / "fcitx5" / null
  japanese_ready  : true / false
もじ窓が入っていない人のために、自分でも同じ方法で調べられるようにしておく。
"""

import json
import shutil
import subprocess
from pathlib import Path

STATUS_FILE = Path.home() / ".config" / "mojimado" / "status.json"
MOJIMADO_URL = "https://github.com/kenjiiida-commits/MojiMado"


def _run(cmd, timeout=5):
    if not shutil.which(cmd[0]):
        return ""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except Exception:
        return ""


def read_status():
    """もじ窓の status.json。なければ None"""
    try:
        return json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return None


def _system_layout():
    out = _run(["localectl", "status"])
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("X11 Layout:"):
            return line.split(":", 1)[1].strip().split(",")[0]
    try:
        for line in Path("/etc/default/keyboard").read_text().splitlines():
            if line.startswith("XKBLAYOUT="):
                return line.split("=", 1)[1].strip().strip('"').split(",")[0]
    except OSError:
        pass
    return ""


def detect_layout():
    """("jp" か "us", どこで分かったか)"""
    st = read_status()
    if st and st.get("keyboard_layout") in ("jp", "us"):
        return st["keyboard_layout"], "もじ窓の調べた結果"
    lay = _system_layout()
    if lay in ("jp", "us"):
        return lay, "Ubuntuの設定"
    return "jp", "わからないので JIS"


def _pkg(name):
    return "install ok installed" in _run(["dpkg-query", "-W", "-f=${Status}", name])


def japanese_ready():
    """日本語入力が使えそうか（True / False）"""
    st = read_status()
    if st is not None and "japanese_ready" in st:
        return bool(st["japanese_ready"])
    running = bool(_run(["pgrep", "-x", "ibus-daemon"]) or _run(["pgrep", "-x", "fcitx5"]))
    return running and (_pkg("ibus-mozc") or _pkg("fcitx5-mozc"))


def mojimado_installed():
    return shutil.which("mojimado") is not None


def launch_mojimado():
    """もじ窓を起動する。入っていなければ False"""
    if not mojimado_installed():
        return False
    subprocess.Popen(["mojimado"], start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return True
