"""かな → ローマ字の判定

「し」は shi でも si でも正解、「ん」は nn でも、次が子音なら n 1つでも正解、
のように、いろいろな打ち方を受け付ける。
"""

import unicodedata
from dataclasses import dataclass

# 1文字のかな（最初に書いたものを「お手本」として画面に出す）
BASE = {
    "あ": ["a"], "い": ["i", "yi"], "う": ["u", "wu", "whu"], "え": ["e"], "お": ["o"],
    "か": ["ka", "ca"], "き": ["ki"], "く": ["ku", "cu", "qu"], "け": ["ke"], "こ": ["ko", "co"],
    "さ": ["sa"], "し": ["shi", "si", "ci"], "す": ["su"], "せ": ["se", "ce"], "そ": ["so"],
    "た": ["ta"], "ち": ["chi", "ti"], "つ": ["tsu", "tu"], "て": ["te"], "と": ["to"],
    "な": ["na"], "に": ["ni"], "ぬ": ["nu"], "ね": ["ne"], "の": ["no"],
    "は": ["ha"], "ひ": ["hi"], "ふ": ["fu", "hu"], "へ": ["he"], "ほ": ["ho"],
    "ま": ["ma"], "み": ["mi"], "む": ["mu"], "め": ["me"], "も": ["mo"],
    "や": ["ya"], "ゆ": ["yu"], "よ": ["yo"],
    "ら": ["ra"], "り": ["ri"], "る": ["ru"], "れ": ["re"], "ろ": ["ro"],
    "わ": ["wa"], "ゐ": ["wyi"], "ゑ": ["wye"], "を": ["wo"],
    "が": ["ga"], "ぎ": ["gi"], "ぐ": ["gu"], "げ": ["ge"], "ご": ["go"],
    "ざ": ["za"], "じ": ["ji", "zi"], "ず": ["zu"], "ぜ": ["ze"], "ぞ": ["zo"],
    "だ": ["da"], "ぢ": ["di"], "づ": ["du"], "で": ["de"], "ど": ["do"],
    "ば": ["ba"], "び": ["bi"], "ぶ": ["bu"], "べ": ["be"], "ぼ": ["bo"],
    "ぱ": ["pa"], "ぴ": ["pi"], "ぷ": ["pu"], "ぺ": ["pe"], "ぽ": ["po"],
    "ゔ": ["vu"],
    "ぁ": ["xa", "la"], "ぃ": ["xi", "li"], "ぅ": ["xu", "lu"], "ぇ": ["xe", "le"], "ぉ": ["xo", "lo"],
    "ゃ": ["xya", "lya"], "ゅ": ["xyu", "lyu"], "ょ": ["xyo", "lyo"], "ゎ": ["xwa", "lwa"],
    "っ": ["xtu", "ltu", "xtsu", "ltsu"],
    "ー": ["-"], "、": [","], "。": ["."], "・": ["/"], "「": ["["], "」": ["]"],
    "〜": ["~"], "　": [" "],
}

# 2文字で1つの音（きゃ・しゃ など）
YOUON = {
    "きゃ": ["kya"], "きぃ": ["kyi"], "きゅ": ["kyu"], "きぇ": ["kye"], "きょ": ["kyo"],
    "ぎゃ": ["gya"], "ぎぃ": ["gyi"], "ぎゅ": ["gyu"], "ぎぇ": ["gye"], "ぎょ": ["gyo"],
    "しゃ": ["sha", "sya"], "しぃ": ["syi"], "しゅ": ["shu", "syu"], "しぇ": ["she", "sye"], "しょ": ["sho", "syo"],
    "じゃ": ["ja", "jya", "zya"], "じぃ": ["jyi", "zyi"], "じゅ": ["ju", "jyu", "zyu"],
    "じぇ": ["je", "jye", "zye"], "じょ": ["jo", "jyo", "zyo"],
    "ちゃ": ["cha", "tya", "cya"], "ちぃ": ["tyi", "cyi"], "ちゅ": ["chu", "tyu", "cyu"],
    "ちぇ": ["che", "tye", "cye"], "ちょ": ["cho", "tyo", "cyo"],
    "ぢゃ": ["dya"], "ぢぃ": ["dyi"], "ぢゅ": ["dyu"], "ぢぇ": ["dye"], "ぢょ": ["dyo"],
    "にゃ": ["nya"], "にぃ": ["nyi"], "にゅ": ["nyu"], "にぇ": ["nye"], "にょ": ["nyo"],
    "ひゃ": ["hya"], "ひぃ": ["hyi"], "ひゅ": ["hyu"], "ひぇ": ["hye"], "ひょ": ["hyo"],
    "びゃ": ["bya"], "びぃ": ["byi"], "びゅ": ["byu"], "びぇ": ["bye"], "びょ": ["byo"],
    "ぴゃ": ["pya"], "ぴぃ": ["pyi"], "ぴゅ": ["pyu"], "ぴぇ": ["pye"], "ぴょ": ["pyo"],
    "みゃ": ["mya"], "みぃ": ["myi"], "みゅ": ["myu"], "みぇ": ["mye"], "みょ": ["myo"],
    "りゃ": ["rya"], "りぃ": ["ryi"], "りゅ": ["ryu"], "りぇ": ["rye"], "りょ": ["ryo"],
    "ふぁ": ["fa"], "ふぃ": ["fi"], "ふぇ": ["fe"], "ふぉ": ["fo"], "ふゅ": ["fyu"],
    "てぃ": ["thi"], "てゅ": ["thu"], "でぃ": ["dhi"], "でゅ": ["dhu"],
    "とぅ": ["twu"], "どぅ": ["dwu"],
    "うぃ": ["wi"], "うぇ": ["we"], "うぉ": ["who"],
    "ゔぁ": ["va"], "ゔぃ": ["vi"], "ゔぇ": ["ve"], "ゔぉ": ["vo"],
    "つぁ": ["tsa"], "つぃ": ["tsi"], "つぇ": ["tse"], "つぉ": ["tso"],
    "いぇ": ["ye"], "くぁ": ["qa", "kwa"], "ぐぁ": ["gwa"],
}

VOWEL_START = set("aiueoyn")


@dataclass
class Unit:
    kana: str          # 画面に出すかな（「きゃ」など）
    cands: list        # 正解になる打ち方


class RomajiError(ValueError):
    pass


def normalize(text: str) -> str:
    """全角英数を半角に、カタカナをひらがなにする"""
    text = unicodedata.normalize("NFKC", text)
    out = []
    for ch in text:
        o = ord(ch)
        if 0x30A1 <= o <= 0x30F6:      # カタカナ → ひらがな
            ch = chr(o - 0x60)
        out.append(ch)
    return "".join(out)


def _single(text, i):
    """位置 i から1つの音を読む。(Unit, 次の位置) を返す"""
    two = text[i:i + 2]
    if len(two) == 2 and two in YOUON:
        first, second = two
        cands = list(YOUON[two])
        # 「き」+「ゃ」のように分けて打つのも正解
        for a in BASE.get(first, []):
            for b in BASE.get(second, []):
                cands.append(a + b)
        return Unit(two, cands), i + 2
    ch = text[i]
    if ch in BASE:
        return Unit(ch, list(BASE[ch])), i + 1
    if ch == "ん":
        return Unit("ん", ["nn", "xn", "n'"]), i + 1
    if ch.isascii() and ch.isprintable():
        return Unit(ch, [ch]), i + 1
    raise RomajiError(f"打てない文字です: {ch}")


def tokenize(text: str) -> list:
    """かなの文字列を、打つ単位（Unit）の並びにする"""
    text = normalize(text)
    units = []
    i = 0
    while i < len(text):
        if text[i] == "っ" and i + 1 < len(text) and text[i + 1] not in "っん":
            nxt, j = _single(text, i + 1)
            cands = []
            # 「っか」→ kka（子音を2つ重ねる）
            for c in nxt.cands:
                if c[0].isalpha() and c[0] not in "aiueon":
                    cands.append(c[0] + c)
            # 「っ」を単独で打つ（xtu + ka）
            for x in BASE["っ"]:
                for c in nxt.cands:
                    cands.append(x + c)
            if not cands:
                raise RomajiError("打てない並びです")
            units.append(Unit("っ" + nxt.kana, cands))
            i = j
            continue
        u, i = _single(text, i)
        units.append(u)
    # 「ん」は、次が子音なら n 1つでもよい
    for k, u in enumerate(units):
        if u.kana == "ん" and k + 1 < len(units):
            nxt = units[k + 1]
            if all(c[0] not in VOWEL_START for c in nxt.cands if c) and \
                    any(c[0].isalpha() for c in nxt.cands if c):
                u.cands.append("n")
    return units


def can_type(text: str) -> bool:
    try:
        tokenize(text)
        return True
    except RomajiError:
        return False


class Matcher:
    """打ったキーを1つずつ受け取って、正しいか判定する"""

    def __init__(self, text: str):
        self.text = text
        self.units = tokenize(text)
        self.i = 0          # いま打っている Unit の番号
        self.buf = ""       # いまの Unit で打った文字
        self.typed = ""     # これまでに正しく打った文字すべて

    @property
    def done(self) -> bool:
        if self.i >= len(self.units):
            return True
        return self.i == len(self.units) - 1 and self.buf in self.units[self.i].cands

    def _step(self, i, buf, c):
        if i >= len(self.units):
            return None
        cands = self.units[i].cands
        nb = buf + c
        if any(x.startswith(nb) for x in cands):
            longer = any(x != nb and x.startswith(nb) for x in cands)
            if nb in cands and not longer:
                return i + 1, ""
            return i, nb
        # いまの Unit がもう打ち終わっている（例: ん を n で）なら次へ
        if buf and buf in cands:
            return self._step(i + 1, "", c)
        return None

    def feed(self, c: str) -> bool:
        """正しければ True。間違いなら False（状態は変わらない）"""
        tries = [c]
        if c.isalpha():
            tries.append(c.swapcase())   # CapsLock がオンでも打てるように
        for t in tries:
            r = self._step(self.i, self.buf, t)
            if r is not None:
                self.i, self.buf = r
                self.typed += t
                return True
        return False

    def guide(self) -> str:
        """これから打つローマ字（お手本）"""
        if self.done:
            return ""
        out = []
        u = self.units[self.i]
        first = next((c for c in u.cands if c.startswith(self.buf)), u.cands[0])
        out.append(first[len(self.buf):])
        for u in self.units[self.i + 1:]:
            out.append(u.cands[0])
        return "".join(out)

    def next_char(self) -> str:
        g = self.guide()
        return g[0] if g else ""

    def kana_done(self) -> int:
        """打ち終わったかなの文字数"""
        n = sum(len(u.kana) for u in self.units[:self.i])
        if self.done:
            n = sum(len(u.kana) for u in self.units)
        return n
