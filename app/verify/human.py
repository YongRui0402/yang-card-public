"""人機驗證(模2 human check,L1):介面、結果分類與測試用的假驗證器。"""

from __future__ import annotations

from enum import Enum
from typing import Protocol


class HumanCheckResult(Enum):
    PASSED = "passed"
    FAILED = "failed"
    MISCONFIGURED = "misconfigured"
    UNAVAILABLE = "unavailable"


class HumanVerifier(Protocol):
    def verify(self, token: str) -> HumanCheckResult: ...


class FakeHumanVerifier:
    """只給測試注入:預設一律通過,情境要「不通過」時以 set_result 改。"""

    def __init__(self) -> None:
        self._result = HumanCheckResult.PASSED

    def verify(self, token: str) -> HumanCheckResult:
        return self._result

    def set_result(self, result: HumanCheckResult) -> None:
        self._result = result
