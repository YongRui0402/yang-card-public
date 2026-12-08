"""網址與聯絡方式的判斷(research R6):先正規化,再依序比對網址開頭、網域、LINE ID、@ 帳號與電話。"""

from __future__ import annotations

import re
import unicodedata

TLDS = (
    "com|net|org|edu|gov|tw|cc|io|me|co|ly|gl|xyz|top|info|shop|link|app|vip|icu|club|site|online|live|cn|hk|jp|us|uk"
    "|biz|pro|asia|tk|ml|ga|cf|gq|work|fun|store|tech|cloud|page|dev|ai|to"
)
URL_START = re.compile(r"(?:https?|hxxps?)\s*:\s*/\s*/|www\s*\.")
DOMAIN = re.compile(rf"[a-z0-9-]+(?:\s*\.\s*[a-z0-9-]+)*\s*\.\s*(?:{TLDS})(?![a-z])")
LINE_ID = re.compile(r"(?<![a-z])(?:line|賴)\s*(?:id)?\s*:?\s*@?\s*[a-z0-9._-]{3,}")
AT_ACCOUNT = re.compile(r"@\s*[a-z0-9._-]{3,}")
# 001-spec.md 邊界情況:連續 8 位以上的數字(中間夾空白或連字號也算)才視為電話號碼;年份、吉祥數字不夠長不會命中。
# 原本只認 0 或 +886 開頭的 9~10 位,8 位的市話與不以 0 開頭的號碼會漏掉(001-US1-BE-29、001-US1-BE-30 的「夾空白的 8 位數字」)
PHONE = re.compile(r"(?:\+\s*886|(?<!\d)\d)(?:[\s-]*\d){7,}")
DOT_SUBSTITUTES = re.compile(r"點|dot|\(\.\)|\[\.\]|。|﹒|·")
SPACE_BETWEEN = re.compile(r"(?<=[a-z0-9.])\s+(?=[a-z0-9.])")
PATTERNS = (URL_START, DOMAIN, LINE_ID, AT_ACCOUNT, PHONE)


def normalize(text: str) -> str:
    folded = unicodedata.normalize("NFKC", text).lower()
    dotted = DOT_SUBSTITUTES.sub(".", folded)
    return SPACE_BETWEEN.sub("", dotted)


def contains_contact_info(text: str) -> bool:
    normalized = normalize(text)
    return any(pattern.search(normalized) for pattern in PATTERNS)
