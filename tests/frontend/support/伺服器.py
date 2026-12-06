"""測試伺服器:每個情境一個 Uvicorn 子行程(frontend dsl.md 〈測試接縫〉)。

黑箱:不引用 app/ 的任何模組,只用子行程、HTTP 與同一個 SQLite 暫存檔和被測系統互動。
站長憑證與 SOURCE_HASH_KEY 只在這裡亂數產生、放進子行程的環境變數,不印、不寫進任何紀錄。
"""

from __future__ import annotations

import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import APIRequestContext, Playwright
from sqlalchemy import Engine, create_engine, text

ROOT = Path(__file__).resolve().parents[3]
PUBLIC_BASE_URL = "https://yang.test"
TAIPEI = timezone(timedelta(hours=8))
READY_SECONDS = 10


def free_port() -> int:
    """先向作業系統要一個空的 port,再以 --port 傳給 uvicorn。"""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def iso(moment: datetime) -> str:
    """台灣時間 YYYY-MM-DDTHH:MM:SS+08:00。"""
    return moment.astimezone(TAIPEI).replace(microsecond=0).isoformat()


class TestServer:
    __test__ = False  # 不是 pytest 的測試類別

    def __init__(self, playwright: Playwright) -> None:
        self.workdir = Path(tempfile.mkdtemp(prefix="yang-card-fe-"))
        self.db_path = self.workdir / "test.db"
        self.port = free_port()
        self.origin = f"http://127.0.0.1:{self.port}"
        self.host = f"127.0.0.1:{self.port}"
        self._admin_token = secrets.token_urlsafe(32)
        self._process: subprocess.Popen | None = None
        self._log = None
        self.engine: Engine | None = None
        self._admin: APIRequestContext | None = None
        self._playwright = playwright

    def start(self) -> None:
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": os.environ.get("HOME", ""),
            "DATABASE_URL": f"sqlite:///{self.db_path}",
            "PUBLIC_BASE_URL": PUBLIC_BASE_URL,
            "ADMIN_TOKEN": self._admin_token,
            "SOURCE_HASH_KEY": secrets.token_urlsafe(32),
        }
        # 標準輸出與標準錯誤寫進檔案,不開管線,所以子行程不會因為管線滿了而卡住;就緒不靠讀它們判斷
        self._log = open(self.workdir / "uvicorn.log", "wb")
        self._process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "--factory", "app.testing:create_test_app",
             "--host", "127.0.0.1", "--port", str(self.port)],
            cwd=ROOT, env=env, stdout=self._log, stderr=subprocess.STDOUT,
        )
        self._wait_ready()
        self.engine = create_engine(f"sqlite:///{self.db_path}")
        self._admin = self._playwright.request.new_context(base_url=self.origin)

    def _wait_ready(self) -> None:
        """就緒條件:READY_SECONDS 秒內 GET /__test__/clock 回 200,逾時即情境失敗。"""
        deadline = time.monotonic() + READY_SECONDS
        while time.monotonic() < deadline:
            if self._process.poll() is not None:
                raise AssertionError(f"測試伺服器啟動就結束了(結束碼 {self._process.returncode}),見 {self.workdir / 'uvicorn.log'}")
            try:
                with urllib.request.urlopen(f"{self.origin}/__test__/clock", timeout=1) as response:
                    if response.status == 200:
                        return
            except (urllib.error.URLError, OSError):
                pass
            time.sleep(0.1)
        raise AssertionError(f"測試伺服器 {READY_SECONDS} 秒內沒有就緒(GET /__test__/clock 沒回 200)")

    # --- 時鐘 ---
    def set_clock(self, moment: datetime) -> None:
        response = self._admin.post("/__test__/clock", data={"now": iso(moment)})
        if response.status != 204:
            raise AssertionError(f"POST /__test__/clock 回 {response.status},應為 204")

    def read_clock(self) -> datetime:
        response = self._admin.get("/__test__/clock")
        if response.status != 200:
            raise AssertionError(f"GET /__test__/clock 回 {response.status},應為 200")
        return datetime.fromisoformat(response.json()["now"])

    # --- 站長操作 ---
    def takedown(self, card_id: str) -> int:
        """站長下架;憑證只放進 Authorization 標頭,不印、不寫進任何紀錄。回傳狀態碼。"""
        response = self._admin.post(f"/api/admin/cards/{card_id}/takedown",
                                    headers={"Authorization": f"Bearer {self._admin_token}"})
        return response.status

    # --- 資料庫 ---
    def query(self, sql: str, **params) -> list[tuple]:
        with self.engine.connect() as connection:
            return [tuple(row) for row in connection.execute(text(sql), params)]

    def execute(self, sql: str, **params) -> None:
        with self.engine.begin() as connection:
            connection.execute(text(sql), params)

    def card_count(self) -> int:
        return self.query("SELECT COUNT(*) FROM cards")[0][0]

    # --- 回收(放在 finally):終止並回收子行程、刪掉暫存檔(含 -wal、-shm) ---
    def stop(self) -> None:
        try:
            if self._admin is not None:
                self._admin.dispose()
        finally:
            try:
                if self.engine is not None:
                    self.engine.dispose()
            finally:
                self._terminate()
                shutil.rmtree(self.workdir, ignore_errors=True)

    def _terminate(self) -> None:
        process = self._process
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        if self._log is not None:
            self._log.close()
