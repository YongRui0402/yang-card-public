"""伺服器產生的頁面(模4 application):做卡頁與卡片頁。路由函式名是 operationId 的 snake_case。

做卡頁(getMakeCardPage)依目前節日分成可以做卡與活動已結束;帶 replyTo 且原卡是正常狀態才預填對調的名字。

卡片頁依狀態輸出不同的內容與 Open Graph 欄位(card.openapi.yaml 的 getCardPage 的 x-page-states):
找不到 → 已被移除 → 已過期 → 正常。已被移除、已過期與找不到的頁面不帶出原卡的任何文字。
"""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.domain.card import CardStatus
from app.services.card_service import CardLookup
from app.settings import Settings

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))

CONTENT_SECURITY_POLICY = (
    "default-src 'self'; script-src 'self' https://challenges.cloudflare.com; "
    "frame-src https://challenges.cloudflare.com; style-src 'self'; img-src 'self'; "
    "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
)
PAGE_HEADERS = {
    "Cache-Control": "no-store",
    "X-Robots-Tag": "noindex",
    "Content-Security-Policy": CONTENT_SECURITY_POLICY,
}
SITE_IMAGE = "/static/og/site.png"
CARD_NOTICE = "這是使用者自製的賀卡,羊.tw 不會要求你點連結、付款或提供個資"
NEW_CARD_NOTICE = "到羊.tw 做一張新的賀卡"


def make_card_headers(reply_to: str | None) -> dict[str, str]:
    """做卡頁的標頭:帶 replyTo 時頁面含原卡的名字,才送 X-Robots-Tag: noindex(getMakeCardPage 的 200 標頭)。"""
    headers = {key: value for key, value in PAGE_HEADERS.items() if key != "X-Robots-Tag"}
    if reply_to:
        headers["X-Robots-Tag"] = "noindex"
    return headers


def page_context(lookup: CardLookup, settings: Settings) -> dict[str, object]:
    """依卡片狀態決定標題、描述、預覽圖與分享連結;已被移除、已過期與找不到的頁面不帶出原卡文字。
    只有正常的卡帶 card(卡面內容,模板以 Jinja 跳脫成純文字輸出)。"""
    base_url = settings.public_base_url
    site_image = base_url + SITE_IMAGE
    if lookup.card is None:
        return {"title": "羊.tw 賀卡", "heading": "找不到這張卡", "description": NEW_CARD_NOTICE,
                "image": site_image, "url": None, "state": "not-found"}
    card = lookup.card
    share_url = settings.share_url(card.card_id)
    if lookup.status is CardStatus.REMOVED:
        return {"title": "這張卡已被移除", "heading": "這張卡已被移除", "description": NEW_CARD_NOTICE,
                "image": site_image, "url": share_url, "state": "removed"}
    if lookup.status is CardStatus.EXPIRED:
        return {"title": "羊.tw 賀卡", "heading": "這張卡已過期", "description": NEW_CARD_NOTICE,
                "image": site_image, "url": share_url, "state": "expired"}
    title = f"{card.from_name}給{card.to_name}的{card.template.festival.name}賀卡"
    return {"title": title, "heading": title, "description": CARD_NOTICE,
            "image": base_url + card.template.preview_image, "url": share_url, "card": card}


@router.get("/", response_class=HTMLResponse, operation_id="getMakeCardPage")
def get_make_card_page(request: Request, replyTo: str | None = None) -> HTMLResponse:
    form = request.app.state.card_service.get_make_card_form(replyTo)
    title = (f"回一張給{form.prefill_to_name}|羊.tw" if form.reply_to_card_id
             else f"做一張{form.festival.name}賀卡|羊.tw")
    context = {"form": form, "title": title, "sitekey": request.app.state.settings.turnstile_sitekey}
    return templates.TemplateResponse(request, "make.html", context, headers=make_card_headers(replyTo))


@router.get("/c/{card_id}", response_class=HTMLResponse, operation_id="getCardPage")
def get_card_page(request: Request, card_id: str) -> HTMLResponse:
    lookup = request.app.state.card_service.open_card(card_id)
    context = page_context(lookup, request.app.state.settings)
    status_code = 404 if lookup.card is None else 200
    return templates.TemplateResponse(request, "card.html", context, status_code=status_code, headers=PAGE_HEADERS)
