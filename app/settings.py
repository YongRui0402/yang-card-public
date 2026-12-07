"""設定:從環境變數讀取,密鑰與憑證的值不印出、不寫進任何檔案。"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

REQUIRED = ("DATABASE_URL", "PUBLIC_BASE_URL", "SOURCE_HASH_KEY", "TURNSTILE_SITEKEY")


@dataclass(frozen=True)
class Settings:
    database_url: str
    public_base_url: str
    source_hash_key: str = field(repr=False)
    admin_token: str | None = field(default=None, repr=False)
    turnstile_secret: str | None = field(default=None, repr=False)
    turnstile_sitekey: str = ""

    def share_url(self, card_id: str) -> str:
        """分享連結:PUBLIC_BASE_URL 接上 /c/<卡片識別碼>,主機不取請求的 Host 標頭。"""
        return f"{self.public_base_url}/c/{card_id}"

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """正式模式:缺少必要設定就拒絕啟動,錯誤訊息只列變數名稱。ADMIN_TOKEN 與 TURNSTILE_SECRET 未設定時各自 fail closed。"""
        values = os.environ if env is None else env
        missing = [name for name in REQUIRED if not values.get(name)]
        if missing:
            raise RuntimeError("缺少必要設定:" + "、".join(missing))
        return cls(
            database_url=values["DATABASE_URL"],
            public_base_url=values["PUBLIC_BASE_URL"].rstrip("/"),
            source_hash_key=values["SOURCE_HASH_KEY"],
            admin_token=values.get("ADMIN_TOKEN") or None,
            turnstile_secret=values.get("TURNSTILE_SECRET") or None,
            turnstile_sitekey=values["TURNSTILE_SITEKEY"],
        )
