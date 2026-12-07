"""📏 量測共用:以 Uvicorn 子行程跑測試用 app 工廠(量測護欄 P1)。

- 只聽 127.0.0.1、隨機 port;資料庫是暫存資料夾裡的 SQLite 檔,量完刪除。
- 站長憑證與 SOURCE_HASH_KEY 只在記憶體亂數產生、放進子行程的環境變數,不印、不寫檔(量測護欄 P6)。
- 人機驗證一律是測試工廠的假驗證器(量測護欄 P3)。
"""

from __future__ import annotations

import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[2]
TAIPEI = timezone(timedelta(hours=8))
PUBLIC_BASE_URL = "https://yang.test"
READY_SECONDS = 15


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def iso(moment: datetime) -> str:
    return moment.astimezone(TAIPEI).replace(microsecond=0).isoformat()


class MeasureServer:
    """一個 Uvicorn 子行程;可以 stop() 之後用同一個 SQLite 檔 start() 重啟(NFR-005)。"""

    def __init__(self, workdir: Path | None = None, *, factory: str = "app.testing:create_test_app",
                 extra_env: dict[str, str] | None = None, ready_path: str = "/__test__/clock") -> None:
        self.factory = factory
        self._extra_env = dict(extra_env or {})
        self.ready_path = ready_path
        self._own_dir = workdir is None
        self.workdir = workdir or Path(tempfile.mkdtemp(prefix="yang-card-measure-"))
        self.db_path = self.workdir / "measure.db"
        self._admin_token = secrets.token_urlsafe(32)
        self._source_hash_key = secrets.token_urlsafe(32)
        self._process: subprocess.Popen | None = None
        self._log = None
        self.port = 0
        self.origin = ""
        self.client: httpx.Client | None = None
        self.engine = None

    def start(self) -> "MeasureServer":
        self.port = free_port()
        self.origin = f"http://127.0.0.1:{self.port}"
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": os.environ.get("HOME", ""),
            "DATABASE_URL": f"sqlite:///{self.db_path}",
            "PUBLIC_BASE_URL": PUBLIC_BASE_URL,
            "ADMIN_TOKEN": self._admin_token,
            "SOURCE_HASH_KEY": self._source_hash_key,
            **self._extra_env,
        }
        self._log = open(self.workdir / f"uvicorn-{self.port}.log", "wb")
        self._process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "--factory", self.factory,
             "--host", "127.0.0.1", "--port", str(self.port), "--log-level", "warning"],
            cwd=ROOT, env=env, stdout=self._log, stderr=subprocess.STDOUT,
        )
        self.client = httpx.Client(base_url=self.origin, timeout=10)
        deadline = time.monotonic() + READY_SECONDS
        while time.monotonic() < deadline:
            if self._process.poll() is not None:
                raise RuntimeError(f"測試伺服器啟動就結束(結束碼 {self._process.returncode})")
            try:
                if self.client.get(self.ready_path).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(0.1)
        else:
            raise RuntimeError("測試伺服器沒有在時限內就緒")
        self.engine = create_engine(f"sqlite:///{self.db_path}")
        return self

    # --- 時鐘 ---
    def set_clock(self, moment: datetime) -> None:
        response = self.client.post("/__test__/clock", json={"now": iso(moment)})
        assert response.status_code == 204, response.status_code

    # --- 建卡 ---
    def create_card(self, source_ip: str, *, template_id: str = "yang-mimi", to_name: str = "阿嬤",
                    from_name: str = "小明", blessing: str = "羊年快樂", reply_to: str | None = None,
                    token: str = "XXXX.DUMMY.TOKEN.XXXX") -> httpx.Response:
        body = {"templateId": template_id, "toName": to_name, "fromName": from_name,
                "blessing": blessing, "turnstileToken": token}
        if reply_to:
            body["replyToCardId"] = reply_to
        return self.client.post("/api/cards", json=body, headers={"CF-Connecting-IP": source_ip})

    def takedown(self, card_id: str) -> int:
        """站長下架;憑證只放進 Authorization 標頭,不印、不寫進任何紀錄。"""
        return self.client.post(f"/api/admin/cards/{card_id}/takedown",
                                headers={"Authorization": f"Bearer {self._admin_token}"}).status_code

    # --- 資料庫 ---
    def query(self, sql: str, **params) -> list[tuple]:
        with self.engine.connect() as connection:
            return [tuple(row) for row in connection.execute(text(sql), params)]

    def execute(self, sql: str, **params) -> None:
        with self.engine.begin() as connection:
            connection.execute(text(sql), params)

    # --- 回收 ---
    def stop(self, *, keep_db: bool = False) -> None:
        try:
            if self.client is not None:
                self.client.close()
            if self.engine is not None:
                self.engine.dispose()
        finally:
            process = self._process
            if process is not None and process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            if self._log is not None:
                self._log.close()
            self._process = None
            if not keep_db and self._own_dir:
                shutil.rmtree(self.workdir, ignore_errors=True)

    def __enter__(self) -> "MeasureServer":
        return self.start()

    def __exit__(self, *_exc) -> None:
        self.stop()


def report(task: str, result: dict) -> None:
    """最後一行印出量測結果(JSON),原始輸出由呼叫端存成證據。"""
    print("RESULT " + json.dumps({"task": task, **result}, ensure_ascii=False))
