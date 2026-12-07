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
PHONE = re.compile(r"(?:\+\s*886|(?<!\d)0)(?:[\s-]*\d){8,9}")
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
