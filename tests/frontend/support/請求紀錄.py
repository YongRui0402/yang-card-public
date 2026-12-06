"""請求紀錄(frontend dsl.md 〈測試接縫〉):每個 context 監聽 request 與 requestfinished,
依送出順序記下序號、訪客、方法、網址、請求本文、回應的狀態碼與回應本文(JSON 解析後)。
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from urllib.parse import urlsplit


@dataclass
class Entry:
    seq: int
    visitor: str
    method: str
    url: str
    body: str | None
    status: int | None = None
    response: object = None  # 回應本文,JSON 解析後;不是 JSON 時是 None

    @property
    def path(self) -> str:
        return urlsplit(self.url).path

    @property
    def host(self) -> str:
        return urlsplit(self.url).netloc

    def request_json(self) -> dict | None:
        try:
            return json.loads(self.body) if self.body else None
        except json.JSONDecodeError:
            return None


@dataclass
class RequestLog:
    entries: list[Entry] = field(default_factory=list)
    _by_request: dict = field(default_factory=dict)

    @property
    def next_seq(self) -> int:
        return len(self.entries) + 1

    def attach(self, context, visitor: str) -> None:
        context.on("request", lambda request: self._started(visitor, request))
        context.on("requestfinished", self._finished)
        context.on("requestfailed", self._failed)

    def _started(self, visitor: str, request) -> None:
        entry = Entry(self.next_seq, visitor, request.method, request.url, request.post_data)
        self.entries.append(entry)
        self._by_request[id(request)] = (request, entry)

    def _finished(self, request) -> None:
        found = self._by_request.get(id(request))
        if found is None:
            return
        entry = found[1]
        response = request.response()
        if response is None:
            return
        entry.status = response.status
        if "json" in (response.headers.get("content-type") or ""):
            try:
                entry.response = json.loads(response.body())
            except Exception:  # 回應本文取不到(例如已轉址)就留 None
                entry.response = None

    def _failed(self, request) -> None:
        # 沒有回應的請求(連線被拒、被中止)留 status=None
        return

    def since(self, seq: int, visitor: str | None = None, method: str | None = None, path: str | None = None) -> list[Entry]:
        """從序號 seq(含)起的請求,可依訪客、方法、路徑篩選。"""
        return [
            entry for entry in self.entries
            if entry.seq >= seq
            and (visitor is None or entry.visitor == visitor)
            and (method is None or entry.method == method)
            and (path is None or entry.path == path)
        ]

    def find_url(self, url: str) -> Entry | None:
        for entry in reversed(self.entries):
            if entry.url == url:
                return entry
        return None
