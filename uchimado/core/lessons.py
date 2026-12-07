"""練習の種類（ステージ）と、問題づくり"""

import random
from dataclasses import dataclass

from uchimado.core import jisho
from uchimado.core.romaji import can_type


@dataclass
class Stage:
    sid: str
    number: str
    title: str
    desc: str


STAGES = [
    Stage("home", "ステージ1", "ホームポジション",
          "まずは指の置き場所から。F と J の出っ張りに人差し指をのせます"),
    Stage("row", "ステージ2", "上の段・下の段",
          "ホームポジションから指をのばして、上と下の段を打ちます"),
    Stage("romaji", "ステージ3", "ローマ字（かな）",
          "ひらがなをローマ字で打ちます。shi でも si でも正解です"),
    Stage("word", "ステージ4", "単語",
          "身近な言葉を打ちます"),
    Stage("sentence", "ステージ5", "文",
          "「、」や「。」も入った短い文を打ちます"),
]

SPECIAL = [
    Stage("shiho", "", "司法書士モード",
          "試験の用語を打つと、意味が出ます。打ちながら覚えましょう"),
    Stage("linux", "", "Linux用語",
          "コマンドやLinuxの言葉を打ちます"),
]

ALL = {s.sid: s for s in STAGES + SPECIAL}

# uchimado --mode=... で受け付ける名前（もじ窓のボタンは basic / shiho / linux）
MODES = ["basic"] + list(ALL)

PROBLEMS_PER_ROUND = 10


@dataclass
class Problem:
    display: str          # 大きく出す文字（漢字など）
    reading: str          # 打つかな（ローマ字に直して判定）
    meaning: str = ""     # 意味（司法書士モードなど）
    subject: str = ""     # 科目など


def _rand_words(rng, chars, must=None, n_words=2):
    words = []
    for _ in range(n_words):
        length = rng.randint(3, 5)
        w = [rng.choice(chars) for _ in range(length)]
        if must and not any(c in must for c in w):
            w[rng.randrange(length)] = rng.choice(must)
        words.append("".join(w))
    return " ".join(words)


HOME_STEPS = ["fj", "fjdk", "fjdksl", "fjdksla;", "asdfghjkl;"]

KANA_BASIC = list("あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん")
KANA_EXTRA = list("がぎぐげござじずぜぞだでどばびぶべぼぱぴぷぺぽ") + \
    ["きゃ", "しゅ", "ちょ", "じゃ", "りょ", "にゅ", "っか", "った", "っぱ"]


def _split_comment(comment: str):
    """「民法｜意味」→ ("民法", "意味")"""
    for sep in ("｜", "|"):
        if sep in comment:
            a, b = comment.split(sep, 1)
            return a.strip(), b.strip()
    return "", comment.strip()


def _from_jisho(names, rng, n):
    entries = []
    seen = set()
    for name in names:
        for e in jisho.load(name):
            if e.word in seen or not e.reading or not can_type(e.reading):
                continue
            seen.add(e.word)
            entries.append(e)
    rng.shuffle(entries)
    out = []
    for e in entries[:n]:
        subject, meaning = _split_comment(e.comment)
        out.append(Problem(e.word, e.reading, meaning, subject))
    return out


def make_problems(sid: str, n: int = PROBLEMS_PER_ROUND, rng=None) -> list:
    rng = rng or random.Random()
    if sid == "home":
        out = []
        for k in range(n):
            step = HOME_STEPS[min(k * len(HOME_STEPS) // n, len(HOME_STEPS) - 1)]
            out.append(_rand_words(rng, step))
        return [Problem(t, t) for t in out]
    if sid == "row":
        home = "asdfghjkl"
        top, bottom = "qwertyuiop", "zxcvbnm"
        out = []
        for k in range(n):
            pool = home + (top if k < n // 2 else top + bottom)
            must = top if k < n // 2 else bottom
            out.append(_rand_words(rng, pool, must))
        return [Problem(t, t) for t in out]
    if sid == "romaji":
        out = []
        for k in range(n):
            pool = KANA_BASIC if k < n // 2 else KANA_BASIC + KANA_EXTRA
            s = "".join(rng.choice(pool) for _ in range(rng.randint(3, 4)))
            if s.startswith("ん"):
                s = "あ" + s
            if not can_type(s):
                s = "あいうえお"
            out.append(s)
        return [Problem(t, t) for t in out]
    if sid == "word":
        return _from_jisho(["uchimado-kihon.tsv"], rng, n)
    if sid == "sentence":
        return _from_jisho(["uchimado-bun.tsv"], rng, n)
    if sid == "shiho":
        return _from_jisho(["uchimado-shiho.tsv"], rng, n)
    if sid == "linux":
        # もじ窓の linux.tsv があれば、それも使う
        return _from_jisho(["uchimado-linux.tsv", "linux.tsv"], rng, n)
    return []
