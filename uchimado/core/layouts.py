"""キーボードの配列（JIS／US）と、キーごとに使う指"""

from dataclasses import dataclass


@dataclass
class Key:
    kid: str            # キーの名前（光らせるときに使う）
    label: str          # キーに書く文字
    normal: str = ""    # そのまま押したときの文字
    shift: str = ""     # Shift と一緒に押したときの文字
    width: float = 1.0  # 幅（ふつうのキーを 1 とする）
    finger: str = ""    # 担当の指


FINGER_NAMES = {
    "L5": "左手の小指", "L4": "左手の薬指", "L3": "左手の中指", "L2": "左手の人差し指",
    "R2": "右手の人差し指", "R3": "右手の中指", "R4": "右手の薬指", "R5": "右手の小指",
    "TH": "親指",
}

# 指の色（左右で同じ指は同じ色）
FINGER_COLORS = {
    "L5": "#f7b7c6", "R5": "#f7b7c6",   # 小指：ピンク
    "L4": "#f9d09c", "R4": "#f9d09c",   # 薬指：オレンジ
    "L3": "#f3e48c", "R3": "#f3e48c",   # 中指：きいろ
    "L2": "#b6e2a6", "R2": "#a9d6f2",   # 人差し指：左みどり・右みずいろ
    "TH": "#d6c8ef",                    # 親指：むらさき
    "": "#e4e4e4",
}

_GROUPS = {
    "L5": "`1qaz", "L4": "2wsx", "L3": "3edc", "L2": "45rtfgvb",
    "R2": "67yuhjnm", "R3": "8ik,", "R4": "9ol.",
}


def _finger(ch):
    for f, chars in _GROUPS.items():
        if ch in chars:
            return f
    return "R5"


def _L(c):
    return Key(c, c.upper(), c, c.upper(), 1.0, _finger(c))


def _S(kid, normal, shift, w=1.0):
    return Key(kid, normal, normal, shift, w, _finger(normal))


def _F(kid, label, w, finger):
    return Key(kid, label, "", "", w, finger)


def _letters(s):
    return [_L(c) for c in s]


JIS = [
    [_F("hz", "半/全", 1.0, "L5"), _S("1", "1", "!"), _S("2", "2", '"'), _S("3", "3", "#"),
     _S("4", "4", "$"), _S("5", "5", "%"), _S("6", "6", "&"), _S("7", "7", "'"),
     _S("8", "8", "("), _S("9", "9", ")"), _S("0", "0", ""), _S("minus", "-", "="),
     _S("caret", "^", "~"), Key("yen", "¥", "\\", "|", 1.0, "R5"), _F("bs", "BS", 1.0, "R5")],
    [_F("tab", "Tab", 1.5, "L5"), *_letters("qwertyuiop"), _S("at", "@", "`"),
     _S("lbr", "[", "{"), _F("enter", "Enter", 1.5, "R5")],
    [_F("caps", "英数", 1.75, "L5"), *_letters("asdfghjkl"), _S("semi", ";", "+"),
     _S("colon", ":", "*"), _S("rbr", "]", "}"), _F("enter", "", 1.25, "R5")],
    [_F("shift_l", "Shift", 2.25, "L5"), *_letters("zxcvbnm"), _S("comma", ",", "<"),
     _S("period", ".", ">"), _S("slash", "/", "?"), Key("ro", "\\", "\\", "_", 1.0, "R5"),
     _F("shift_r", "Shift", 1.75, "R5")],
    [_F("ctrl_l", "Ctrl", 1.5, ""), _F("win_l", "", 1.25, ""), _F("alt_l", "Alt", 1.25, ""),
     _F("muhenkan", "無変換", 1.25, "TH"), Key("space", "", " ", " ", 4.5, "TH"),
     _F("henkan", "変換", 1.25, "TH"), _F("kana", "かな", 1.25, ""), _F("alt_r", "Alt", 1.25, ""),
     _F("ctrl_r", "Ctrl", 1.5, "")],
]

US = [
    [_S("grave", "`", "~"), _S("1", "1", "!"), _S("2", "2", "@"), _S("3", "3", "#"),
     _S("4", "4", "$"), _S("5", "5", "%"), _S("6", "6", "^"), _S("7", "7", "&"),
     _S("8", "8", "*"), _S("9", "9", "("), _S("0", "0", ")"), _S("minus", "-", "_"),
     _S("equal", "=", "+"), _F("bs", "BS", 2.0, "R5")],
    [_F("tab", "Tab", 1.5, "L5"), *_letters("qwertyuiop"), _S("lbr", "[", "{"),
     _S("rbr", "]", "}"), Key("bslash", "\\", "\\", "|", 1.5, "R5")],
    [_F("caps", "Caps", 1.75, "L5"), *_letters("asdfghjkl"), _S("semi", ";", ":"),
     _S("quote", "'", '"'), _F("enter", "Enter", 2.25, "R5")],
    [_F("shift_l", "Shift", 2.25, "L5"), *_letters("zxcvbnm"), _S("comma", ",", "<"),
     _S("period", ".", ">"), _S("slash", "/", "?"), _F("shift_r", "Shift", 2.75, "R5")],
    [_F("ctrl_l", "Ctrl", 1.5, ""), _F("win_l", "", 1.25, ""), _F("alt_l", "Alt", 1.5, ""),
     Key("space", "", " ", " ", 6.5, "TH"), _F("alt_r", "Alt", 1.5, ""),
     _F("win_r", "", 1.25, ""), _F("ctrl_r", "Ctrl", 1.5, "")],
]

LAYOUTS = {"jp": JIS, "us": US}
LAYOUT_NAMES = {"jp": "JIS（日本語キーボード）", "us": "US（英語キーボード）"}

# ホームポジション（F と J には小さな出っ張りがある）
HOME_KEYS = set("asdfjkl;")
BUMP_KEYS = {"f", "j"}


def rows(layout: str):
    return LAYOUTS.get(layout, JIS)


def char_map(layout: str) -> dict:
    """文字 → (キーの名前, Shift が要るか, 指)"""
    m = {}
    for row in rows(layout):
        for k in row:
            if k.normal and k.normal not in m:
                m[k.normal] = (k.kid, False, k.finger)
            if k.shift and k.shift not in m:
                m[k.shift] = (k.kid, True, k.finger)
    return m


def keys_for_char(layout: str, ch: str):
    """その文字を打つときに光らせるキーの名前の一覧と、使う指"""
    info = char_map(layout).get(ch)
    if not info:
        return [], ""
    kid, shift, finger = info
    kids = [kid]
    if shift:
        # Shift は反対の手の小指で押す
        kids.append("shift_r" if finger.startswith("L") else "shift_l")
    return kids, finger
