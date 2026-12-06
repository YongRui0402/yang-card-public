"""站長下架的 JSON API(模4 application):AdminGuard 驗站長憑證,通過才下架。"""

from __future__ import annotations

import hmac
from typing import Annotated

from fastapi import APIRouter, Header, Request
from fastapi.responses import JSONResponse

router = APIRouter()

_REJECTIONS = {
    "ADMIN_CREDENTIAL_MISSING": (401, "沒有站長權限"),
    "ADMIN_CREDENTIAL_INVALID": (403, "沒有站長權限"),
}


def _reject(code: str) -> JSONResponse:
    status, message = _REJECTIONS[code]
    return JSONResponse(status_code=status, content={"code": code, "message": message})


class AdminGuard:
    """站長憑證:`Authorization: Bearer <憑證>` 與 ADMIN_TOKEN 以 hmac.compare_digest 比對;ADMIN_TOKEN 沒設定時一律拒絕(fail closed)。"""

    def __init__(self, admin_token: str | None) -> None:
        self._expected = admin_token

    def check(self, authorization: str | None) -> JSONResponse | None:
        """通過回 None,不通過回要送出的錯誤回應。"""
        scheme, _, credential = (authorization or "").partition(" ")
        if scheme.lower() != "bearer" or not credential.strip():
            return _reject("ADMIN_CREDENTIAL_MISSING")
        if not self._expected or not hmac.compare_digest(credential.strip().encode(), self._expected.encode()):
            return _reject("ADMIN_CREDENTIAL_INVALID")
        return None


@router.post("/api/admin/cards/{card_id}/takedown", operation_id="takedownCard")
def takedown_card(
    request: Request,
    card_id: str,
    authorization: Annotated[str | None, Header()] = None,
) -> JSONResponse:
    rejection = AdminGuard(request.app.state.settings.admin_token).check(authorization)
    if rejection is not None:
        return rejection
    request.app.state.card_service.takedown(card_id)
    return JSONResponse(content={"cardId": card_id, "status": "removed"}, headers={"Cache-Control": "no-store"})
