#!/usr/bin/env bash
# 落點:repo 的 deploy/start.sh;image 裡是 /usr/local/bin/start.sh(Dockerfile 的 CMD)。
# x-source:S6(E6 部署與網路)。
#
# 在同一個容器(同一台 Fly Machine)裡帶起 app 與 cloudflared:
#   - app(Uvicorn)只聽 APP_HOST:APP_PORT;正式環境是 127.0.0.1,只有 cloudflared 連得到(NFR-011)。
#   - cloudflared 以 TUNNEL_TOKEN 建立往外的 Tunnel,把 Cloudflare 收到的請求轉給 app。
#   - 任一個行程結束,或自我健康檢查連續 3 次失敗,就停掉其餘行程並以非 0 結束,由 Fly 的 [[restart]] 重啟 Machine;
#     不留下「app 死了但 Tunnel 還連著」或反過來的半殘狀態。
# 這支腳本不印任何密鑰的值;缺設定時只列變數名稱。

set -uo pipefail

: "${APP_HOST:=127.0.0.1}"
: "${APP_PORT:=8080}"
: "${RUN_TUNNEL:=1}"
readonly METRICS_READY_URL="http://127.0.0.1:20241/ready"   # 與 cloudflared.yml 的 metrics 一致
readonly APP_PROBE_URL="http://127.0.0.1:${APP_PORT}/"        # card.openapi.yaml 的 getMakeCardPage;契約沒有另外的健康檢查路徑

log() { printf '[start] %s\n' "$*" >&2; }

# ---- 啟動前檢查:RUN_TUNNEL=1(正式)時,缺任何必要設定就不啟動(fail closed)----
if [[ "$RUN_TUNNEL" == "1" ]]; then
  missing=()
  for name in DATABASE_URL PUBLIC_BASE_URL TURNSTILE_SITEKEY TURNSTILE_SECRET ADMIN_TOKEN SOURCE_HASH_KEY TUNNEL_TOKEN; do
    [[ -n "${!name:-}" ]] || missing+=("$name")
  done
  if (( ${#missing[@]} )); then
    log "缺少必要設定,不啟動(只列名稱):${missing[*]}"
    exit 1
  fi
  if [[ "$APP_HOST" != "127.0.0.1" ]]; then
    log "RUN_TUNNEL=1 時 APP_HOST 必須是 127.0.0.1,源站不得有繞過 Cloudflare 的入口"
    exit 1
  fi
fi

# ---- 降權:以 root 啟動只為了把 volume 交給 app 使用者 ----
as_app=()
if [[ "$(id -u)" == "0" ]]; then
  chown app:app /data
  as_app=(setpriv --reuid=app --regid=app --init-groups --no-new-privs)
fi

pids=()

# app 拿不到 Tunnel 的憑證。進入點照 design/backend.md:`main.create_production_app()` 以 Settings.from_env() 組裝(plan.md Q29)。
env -u TUNNEL_TOKEN "${as_app[@]}" \
  uvicorn --factory app.main:create_production_app --host "$APP_HOST" --port "$APP_PORT" --workers 1 --no-server-header &
pids+=("$!")

# cloudflared 拿不到 app 的密鑰。
if [[ "$RUN_TUNNEL" == "1" ]]; then
  env -u TURNSTILE_SECRET -u ADMIN_TOKEN -u SOURCE_HASH_KEY "${as_app[@]}" \
    cloudflared tunnel --config /etc/cloudflared/config.yml run &
  pids+=("$!")
fi

probe() { python -c 'import sys, urllib.request; urllib.request.urlopen(sys.argv[1], timeout=5)' "$1" >/dev/null 2>&1; }

watchdog() {
  local failures=0
  sleep 60   # 啟動寬限
  while true; do
    if probe "$APP_PROBE_URL" && { [[ "$RUN_TUNNEL" != "1" ]] || probe "$METRICS_READY_URL"; }; then
      failures=0
    else
      failures=$(( failures + 1 ))
      log "健康檢查失敗 ${failures}/3"
      if (( failures >= 3 )); then
        log "健康檢查連續失敗 3 次,結束以讓 Fly 重啟 Machine"
        return 1
      fi
    fi
    sleep 30
  done
}
watchdog &
pids+=("$!")

stop_all() { kill -TERM "${pids[@]}" 2>/dev/null; wait; }

on_signal() {
  log "收到停止訊號,轉給子行程"
  stop_all
  exit 0
}
trap on_signal TERM INT

wait -n "${pids[@]}"
status=$?
log "有子行程結束(exit ${status}),停止其餘子行程"
stop_all
exit $(( status == 0 ? 1 : status ))
