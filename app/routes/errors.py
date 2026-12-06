"""錯誤碼、HTTP 狀態與訊息(照 card.openapi.yaml 的 Error);請求格式不符一律回 400 INVALID_REQUEST。"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class RequestRejected(Exception):
    """用例檢查不過:帶契約的錯誤碼,卡片不建立。"""

    def __init__(self, code: str, *, field: str | None = None, retry_after: int | None = None,
                 festival_name: str | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.field = field
        self.retry_after = retry_after
        self.festival_name = festival_name


MESSAGES = {
    "INVALID_REQUEST": "請求格式不正確",
    "SOURCE_UNKNOWN": "無法辨識來源,請稍後再試",
    "TO_NAME_REQUIRED": "寫上收件人的名字",
    "FROM_NAME_REQUIRED": "寫上你的名字",
    "BLESSING_REQUIRED": "寫一句祝福",
    "TO_NAME_TOO_LONG": "收件人最多 12 個字",
    "FROM_NAME_TOO_LONG": "你的名字最多 12 個字",
    "BLESSING_TOO_LONG": "祝福最多 50 個字",
    "CONTACT_INFO_NOT_ALLOWED": "卡片文字不能含網址或聯絡方式",
    "TEMPLATE_NOT_FOUND": "找不到這個模板",
    "FESTIVAL_ENDED": "{festival}賀卡活動已結束",
    "REPLY_TARGET_NOT_FOUND": "找不到要回覆的卡",
    "REPLY_TARGET_REMOVED": "要回覆的卡已被移除",
    "REPLY_TARGET_EXPIRED": "要回覆的卡已過期",
    "RATE_LIMITED_PER_MINUTE": "建卡太頻繁,請稍後再試",
    "RATE_LIMITED_PER_DAY": "建卡太頻繁,請稍後再試",
    "HUMAN_CHECK_REQUIRED": "請先完成人機驗證",
    "HUMAN_CHECK_FAILED": "人機驗證沒有通過,請重新驗證後再送出",
    "HUMAN_CHECK_MISCONFIGURED": "人機驗證暫時無法使用,請稍後再試",
    "HUMAN_CHECK_UNAVAILABLE": "人機驗證暫時無法使用,請稍後再試",
    "CARD_NOT_FOUND": "找不到這張卡",
    "CARD_REMOVED": "這張卡已被移除",
    "CARD_EXPIRED": "這張卡已過期",
}

STATUS = {
    "INVALID_REQUEST": 400,
    "SOURCE_UNKNOWN": 400,
    "TO_NAME_REQUIRED": 400,
    "FROM_NAME_REQUIRED": 400,
    "BLESSING_REQUIRED": 400,
    "TO_NAME_TOO_LONG": 400,
    "FROM_NAME_TOO_LONG": 400,
    "BLESSING_TOO_LONG": 400,
    "CONTACT_INFO_NOT_ALLOWED": 400,
    "TEMPLATE_NOT_FOUND": 400,
    "FESTIVAL_ENDED": 409,
    "REPLY_TARGET_NOT_FOUND": 400,
    "REPLY_TARGET_REMOVED": 409,
    "REPLY_TARGET_EXPIRED": 409,
    "RATE_LIMITED_PER_MINUTE": 429,
    "RATE_LIMITED_PER_DAY": 429,
    "HUMAN_CHECK_REQUIRED": 400,
    "HUMAN_CHECK_FAILED": 403,
    "HUMAN_CHECK_MISCONFIGURED": 500,
    "HUMAN_CHECK_UNAVAILABLE": 503,
    "CARD_NOT_FOUND": 404,
    "CARD_REMOVED": 410,
    "CARD_EXPIRED": 410,
}


def to_response(error: RequestRejected) -> JSONResponse:
    content = {"code": error.code, "message": MESSAGES[error.code].format(festival=error.festival_name)}
    if error.field is not None:
        content["field"] = error.field
    headers = {"Retry-After": str(error.retry_after)} if error.retry_after is not None else None
    return JSONResponse(status_code=STATUS[error.code], content=content, headers=headers)


def register(app: FastAPI) -> None:
    @app.exception_handler(RequestRejected)
    async def _rejected(_request: Request, error: RequestRejected) -> JSONResponse:
        return to_response(error)

    @app.exception_handler(RequestValidationError)
    async def _invalid(_request: Request, _error: RequestValidationError) -> JSONResponse:
        return to_response(RequestRejected("INVALID_REQUEST"))
