"""站長下架的 JSON API(模4 application):AdminGuard 驗站長憑證,通過才下架。"""

from __future__ import annotations

import hmac
from typing import Annotated

from fastapi import APIRouter, Header, Request
from fastapi.responses import JSONResponse

from app.routes.errors import RequestRejected

router = APIRouter()


class AdminGuard:
    """站長憑證:`Authorization: Bearer <憑證>` 與 ADMIN_TOKEN 以 hmac.compare_digest 比對;ADMIN_TOKEN 沒設定時一律拒絕(fail closed)。"""

    def __init__(self, admin_token: str | None) -> None:
        self._expected = admin_token

    def check(self, authorization: str | None) -> None:
        """通過就回傳;不通過丟 RequestRejected(401 ADMIN_CREDENTIAL_MISSING 或 403 ADMIN_CREDENTIAL_INVALID)。"""
        scheme, _, credential = (authorization or "").partition(" ")
        if scheme.lower() != "bearer" or not credential.strip():
            raise RequestRejected("ADMIN_CREDENTIAL_MISSING")
        if not self._expected or not hmac.compare_digest(credential.strip().encode(), self._expected.encode()):
            raise RequestRejected("ADMIN_CREDENTIAL_INVALID")


@router.post("/api/admin/cards/{card_id}/takedown", operation_id="takedownCard")
def takedown_card(
    request: Request,
    card_id: str,
    authorization: Annotated[str | None, Header()] = None,
) -> JSONResponse:
    AdminGuard(request.app.state.settings.admin_token).check(authorization)
    request.app.state.card_service.takedown(card_id)
    return JSONResponse(content={"cardId": card_id, "status": "removed"}, headers={"Cache-Control": "no-store"})
