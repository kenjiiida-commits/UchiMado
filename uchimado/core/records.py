"""練習の記録（~/.local/share/uchimado/records.json）

アンインストールしても記録は残る。
"""

import json
import os
import time
from pathlib import Path


def data_dir() -> Path:
    base = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(base) / "uchimado"


def records_file() -> Path:
    return data_dir() / "records.json"


def empty():
    return {"version": 1, "sessions": [], "keys": {}, "best": {}}


def load() -> dict:
    try:
        d = json.loads(records_file().read_text(encoding="utf-8"))
        for k, v in empty().items():
            d.setdefault(k, v)
        return d
    except Exception:
        return empty()


def save(data: dict):
    try:
        f = records_file()
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(f)
    except OSError:
        pass


def stars(cpm: float, accuracy: float) -> int:
    """★の数（0〜3）"""
    if accuracy >= 95 and cpm >= 150:
        return 3
    if accuracy >= 90 and cpm >= 80:
        return 2
    if accuracy >= 80:
        return 1
    return 0


def add_session(data: dict, result: dict) -> dict:
    """1回分の結果を記録に足す。result は練習画面が作る"""
    s = {
        "date": time.strftime("%Y-%m-%d"),
        "time": time.strftime("%H:%M"),
        "stage": result["stage"],
        "chars": result["chars"],
        "misses": result["misses"],
        "seconds": round(result["seconds"], 1),
        "cpm": round(result["cpm"], 1),
        "accuracy": round(result["accuracy"], 1),
        "stars": result["stars"],
    }
    data["sessions"].append(s)
    data["sessions"] = data["sessions"][-2000:]
    for ch, st in result["key_stats"].items():
        k = data["keys"].setdefault(ch, {"ok": 0, "ng": 0})
        k["ok"] += st.get("ok", 0)
        k["ng"] += st.get("ng", 0)
    b = data["best"].setdefault(result["stage"], {"cpm": 0, "stars": 0})
    b["cpm"] = max(b["cpm"], s["cpm"])
    b["stars"] = max(b["stars"], s["stars"])
    return s


def weak_keys(key_stats: dict, n: int = 5, min_total: int = 3) -> list:
    """苦手なキー（間違えた割合が高い順）: [(文字, 間違い率%, 正解, 間違い)]"""
    rows = []
    for ch, st in key_stats.items():
        ok, ng = st.get("ok", 0), st.get("ng", 0)
        total = ok + ng
        if total < min_total or ng == 0 or not ch.strip():
            continue
        rows.append((ch, 100.0 * ng / total, ok, ng))
    rows.sort(key=lambda r: (-r[1], -r[3]))
    return rows[:n]


def miss_rates(key_stats: dict, min_total: int = 3) -> dict:
    out = {}
    for ch, st in key_stats.items():
        ok, ng = st.get("ok", 0), st.get("ng", 0)
        if ok + ng >= min_total:
            out[ch] = ng / (ok + ng)
    return out


def practice_days(data: dict) -> int:
    return len({s["date"] for s in data["sessions"]})


def today_summary(data: dict) -> dict:
    today = time.strftime("%Y-%m-%d")
    ss = [s for s in data["sessions"] if s["date"] == today]
    return {
        "count": len(ss),
        "minutes": sum(s["seconds"] for s in ss) / 60,
        "best_cpm": max((s["cpm"] for s in ss), default=0),
    }


def daily_best(data: dict, days: int = 14) -> list:
    """最近の日ごとの最高 文字/分: [(日付, 値)]（練習しなかった日は 0）"""
    best = {}
    for s in data["sessions"]:
        best[s["date"]] = max(best.get(s["date"], 0), s["cpm"])
    out = []
    now = time.time()
    for k in range(days - 1, -1, -1):
        d = time.strftime("%Y-%m-%d", time.localtime(now - k * 86400))
        out.append((d, best.get(d, 0)))
    return out
