# syntax=docker/dockerfile:1
# 落點:repo 的 deploy/Dockerfile;build context 是 repo 根目錄
#       (fly.toml 的 [build].dockerfile 與 compose.yaml 的 build 都指到這裡)。
# x-source:S6(E6 部署與網路)依 plan.md Structure Decision、research R1、R2、R3 產出。
#
# 一個 image 同時裝 app(FastAPI + Uvicorn)與 cloudflared,跑在同一台 Fly Machine;
# 由 start.sh 同時帶起兩個行程,任一個結束就整台結束、由 Fly 重啟。
# 只裝 runtime 依賴(`--no-dev`):SpecFormula、Behave、Playwright 是開發依賴,不進這個 image。
# 這裡不寫任何密鑰;密鑰在執行時由 `fly secrets`(正式)或 .env(本機 compose)注入。

ARG PYTHON_IMAGE=python:3.12.16-slim-trixie

FROM ghcr.io/astral-sh/uv:0.13.13 AS uv

# ---- 依賴:只依 uv.lock 安裝 runtime 依賴,不安裝專案本身 ----
FROM ${PYTHON_IMAGE} AS deps
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/app/.venv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# ---- 執行 ----
FROM ${PYTHON_IMAGE} AS runtime
ARG CLOUDFLARED_VERSION=2026.12.0

# cloudflared 從 Cloudflare 官方 apt 套件庫安裝並固定版本(techstack.md「系統套件」);
# 套件庫金鑰以 sha256 固定,金鑰被換掉時 build 直接失敗。
ADD --checksum=sha256:1bd95f4082b320d541bee351560fc2765aa9f9cd8efa4c9e32135e63f252721d \
    https://pkg.cloudflare.com/cloudflare-main.gpg /usr/share/keyrings/cloudflare-main.gpg
RUN chmod 0644 /usr/share/keyrings/cloudflare-main.gpg \
 && echo "deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main" \
      > /etc/apt/sources.list.d/cloudflared.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates tzdata "cloudflared=${CLOUDFLARED_VERSION}" \
 && rm -rf /var/lib/apt/lists/*

# app 與 cloudflared 都以非 root 的 app 使用者執行;start.sh 以 root 啟動,只為了把 Fly volume 交給 app 再降權。
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin app \
 && mkdir -p /data /etc/cloudflared \
 && chown app:app /data
# /etc/cloudflared 要先建好:`COPY --chmod` 自動建立的父目錄會套到同一個 0644,app 使用者進不去(本機實測)。

WORKDIR /app
COPY --from=deps /app/.venv /app/.venv
COPY app ./app
COPY --chmod=0755 deploy/start.sh /usr/local/bin/start.sh
COPY --chmod=0644 deploy/cloudflared.yml /etc/cloudflared/config.yml

ENV PATH=/app/.venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    APP_HOST=127.0.0.1 \
    APP_PORT=8080 \
    DATABASE_URL=sqlite:////data/yang-card.db \
    RUN_TUNNEL=1

# 不 EXPOSE:正式環境沒有往內的入口,只有 cloudflared 往外連 Cloudflare(NFR-011)。
CMD ["/usr/local/bin/start.sh"]
