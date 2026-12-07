"""窓シリーズ共通の辞書パック（読み<TAB>単語<TAB>品詞<TAB>コメント）を読む

置き場所の探し方は、もじ窓の packs.py と同じ：
  1. 環境変数 MADO_JISHO_DIR
  2. /usr/share/mado-jisho（DEB で入る場所）
  3. ソースの data/mado-jisho
うち窓のファイルは名前が uchimado- で始まる（もじ窓のファイルとぶつからないように）。
"""

import os
from dataclasses import dataclass
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "mado-jisho"


@dataclass
class Entry:
    reading: str
    word: str
    pos: str = ""
    comment: str = ""


def search_dirs():
    dirs = []
    env = os.environ.get("MADO_JISHO_DIR")
    if env:
        dirs.append(Path(env))
    dirs.append(Path("/usr/share/mado-jisho"))
    dirs.append(SOURCE_DIR)
    return [d for d in dirs if d.is_dir()]


def find(name: str):
    """ファイル名（例: uchimado-shiho.tsv）から、見つかった最初の場所を返す"""
    for d in search_dirs():
        f = d / name
        if f.is_file():
            return f
    return None


def load(name: str) -> list:
    f = find(name)
    if not f:
        return []
    out = []
    with f.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            parts += [""] * (4 - len(parts))
            out.append(Entry(parts[0].strip(), parts[1].strip(), parts[2].strip(), parts[3].strip()))
    return out
