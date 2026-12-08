"""前後端 dsl.md 共用定義「內容寫法」:把 Data Table 格子裡的記號換成實際字串。

- `〔空〕` 是空字串、`〔半形空白〕` 是 U+0020、`〔全形空白〕` 是 U+3000、`〔Tab〕` 是 U+0009,記號可以連著寫。
- 整格是「一個字×正整數」時,把那個字重複正整數次;「一個字」是一個字素(含膚色與 ZWJ 組合的 emoji)。
- 其他格子照字面。
"""

from __future__ import annotations

import regex

MARKERS = {"〔空〕": "", "〔半形空白〕": " ", "〔全形空白〕": "\u3000", "〔Tab〕": "\t"}
_MARKERS_ONLY = regex.compile("(?:" + "|".join(regex.escape(m) for m in MARKERS) + ")+")
_MARKER = regex.compile("|".join(regex.escape(m) for m in MARKERS))
_REPEAT = regex.compile(r"(〔[^〕]+〕|\X)×([1-9][0-9]*)")


def expand(cell: str) -> str:
    repeat = _REPEAT.fullmatch(cell)
    if repeat and (repeat.group(1) in MARKERS or not repeat.group(1).startswith("〔")):
        return MARKERS.get(repeat.group(1), repeat.group(1)) * int(repeat.group(2))
    if _MARKERS_ONLY.fullmatch(cell):
        return _MARKER.sub(lambda m: MARKERS[m.group(0)], cell)
    return cell


def expand_table(table) -> None:
    """就地把 behave Table 每一個資料格換掉(表頭不動)。"""
    if table is None:
        return
    for row in table.rows:
        row.cells = [expand(cell) for cell in row.cells]
