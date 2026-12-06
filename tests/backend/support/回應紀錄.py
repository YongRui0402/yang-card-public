"""回應紀錄:bridge 的 HTTP 傳輸層每次呼叫後記下一筆(dsl.md 〈測試接縫〉)。

ISA 與手寫句型發出的請求都經過 RecordingHttpClient;Authorization 標頭只存 sha256 前 8 碼,
所以情境失敗時印出紀錄也不會帶出站長憑證。
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from urllib.parse import urlencode

from specformula.core.http import HttpClient, TestRequest, TestResponse


def digest(value: str) -> str:
    return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()[:8]


@dataclass
class LoggedExchange:
    keyword: str
    step: str
    method: str
    path: str
    request_headers: dict[str, str]
    request_body: object
    status: int
    response_headers: dict[str, str]
    response_body: str

    @property
    def json(self) -> object:
        import json

        return json.loads(self.response_body)


@dataclass
class ResponseLog:
    exchanges: list[LoggedExchange] = field(default_factory=list)

    def clear(self) -> None:
        self.exchanges.clear()

    def last_since(self, keyword_step_type: str) -> LoggedExchange | None:
        """離現在最近、由指定關鍵字(Given 或 When)的步驟發出的那一筆。"""
        for exchange in reversed(self.exchanges):
            if exchange.keyword == keyword_step_type:
                return exchange
        return None

    def last_when(self) -> LoggedExchange:
        exchange = self.last_since("When")
        if exchange is None:
            raise AssertionError("這個情境沒有 When 發出的請求,沒有「前一個動作」的回應可驗")
        return exchange


class RecordingHttpClient(HttpClient):
    """永遠在同一個 bridge 上的 client;每個情境換一個內層 client、清掉紀錄。"""

    def __init__(self) -> None:
        self.inner: HttpClient | None = None
        self.log = ResponseLog()
        self.step_type = ""
        self.step_text = ""

    def begin_scenario(self, inner: HttpClient) -> None:
        self.inner = inner
        self.log.clear()
        self.step_type = ""
        self.step_text = ""

    def set_step(self, step_type: str, step_text: str) -> None:
        self.step_type = step_type.capitalize()
        self.step_text = step_text

    def send(self, request: TestRequest) -> TestResponse:
        assert self.inner is not None, "RecordingHttpClient 還沒有內層 client"
        response = self.inner.send(request)
        headers = {}
        for name, values in request.headers.items():
            text = ", ".join(values)
            headers[name] = digest(text) if name.lower() == "authorization" else text
        path = request.path
        if request.query:
            path = f"{path}?{urlencode(request.query)}"
        self.log.exchanges.append(
            LoggedExchange(
                keyword=self.step_type,
                step=self.step_text,
                method=request.method,
                path=path,
                request_headers=headers,
                request_body=request.body,
                status=response.status_code,
                response_headers=dict(response.headers),
                response_body=response.body if isinstance(response.body, str) else "",
            )
        )
        return response
