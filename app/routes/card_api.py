"""建卡的 JSON API(模4 application):路由函式名是契約 operationId 的 snake_case。"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, StringConstraints

from app.services.card_service import CreateCardCommand

router = APIRouter()

CardId = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{22}$")]


class CreateCardRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    templateId: str
    toName: str
    fromName: str
    blessing: str
    turnstileToken: str = ""
    replyToCardId: CardId | None = None


@router.post("/api/cards", status_code=201, operation_id="createCard")
def create_card(
    request: Request,
    body: CreateCardRequest,
    cf_connecting_ip: Annotated[str | None, Header(alias="CF-Connecting-IP")] = None,
) -> JSONResponse:
    command = CreateCardCommand(
        template_id=body.templateId,
        to_name=body.toName,
        from_name=body.fromName,
        blessing=body.blessing,
        turnstile_token=body.turnstileToken,
        reply_to_card_id=body.replyToCardId,
        source_ip=cf_connecting_ip or "",
    )
    card = request.app.state.card_service.create_card(command)
    share_url = f"{request.app.state.settings.public_base_url}/c/{card.card_id}"
    content = {"cardId": card.card_id, "shareUrl": share_url}
    if card.reply_to_card_id is not None:
        content["replyToCardId"] = card.reply_to_card_id
    return JSONResponse(status_code=201, content=content, headers={"Location": share_url, "Cache-Control": "no-store"})


@router.post("/api/cards/{card_id}/views", operation_id="recordCardView")
def record_card_view(request: Request, card_id: str) -> JSONResponse:
    views = request.app.state.card_service.record_view(card_id)
    return JSONResponse(content={"views": views}, headers={"Cache-Control": "no-store"})
