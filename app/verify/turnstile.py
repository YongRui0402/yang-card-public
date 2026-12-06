"""正式環境的人機驗證(模2 human check,L1):呼叫 Cloudflare Turnstile siteverify,3 秒逾時、不送 remoteip、不重試。"""

from __future__ import annotations

import httpx

from app.verify.human import HumanCheckResult

SITEVERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
TIMEOUT_SECONDS = 3.0
MISCONFIGURED_CODES = {"missing-input-secret", "invalid-input-secret", "bad-request"}


class TurnstileVerifier:
    def __init__(self, secret: str | None) -> None:
        self._secret = secret

    def verify(self, token: str) -> HumanCheckResult:
        if not self._secret:
            return HumanCheckResult.MISCONFIGURED
        try:
            response = httpx.post(
                SITEVERIFY_URL,
                data={"secret": self._secret, "response": token},
                timeout=httpx.Timeout(TIMEOUT_SECONDS),
            )
        except httpx.HTTPError:
            return HumanCheckResult.UNAVAILABLE
        if response.status_code >= 500:
            return HumanCheckResult.UNAVAILABLE
        if response.status_code == 400:
            return HumanCheckResult.MISCONFIGURED
        try:
            body = response.json()
        except ValueError:
            return HumanCheckResult.UNAVAILABLE
        if response.status_code != 200 or not isinstance(body, dict) or "success" not in body:
            return HumanCheckResult.UNAVAILABLE
        if body["success"] is True:
            return HumanCheckResult.PASSED
        codes = set(body.get("error-codes") or [])
        if "internal-error" in codes:
            return HumanCheckResult.UNAVAILABLE
        if codes & MISCONFIGURED_CODES:
            return HumanCheckResult.MISCONFIGURED
        return HumanCheckResult.FAILED
