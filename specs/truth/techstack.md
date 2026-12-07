# 技術堆疊:羊年賀卡(yang-card)

> 這個專案現在的技術堆疊,只有這一份(Truth)。每次迭代的 `/technical-research` 直接在這裡增、改、刪,只留現況;
> 被推翻的決定與當時的理由留在那一次的 research.md。
> 「決策」欄與各項後面的編號帶 plan 前綴:`002-R6` 是 `specs/plans/` 底下編號 002 那個 Plan 的 research.md 的 R6。
> 需求編號同理(`003-NFR-003`)。

**最後更新**: 2026-12-06(001 羊年賀卡)

## 一覽

| 層 | 技術 | 版本 | 用途 | 決策 |
|---|---|---|---|---|
| 部署 | Fly.io | Free plan | 單一 `shared-cpu-1x` 256MB Machine(`nrt`,`--ha=false`)跑整個 app,SQLite 放 1 GB volume,每日快照保留 14 天;備選主機為 Google Cloud e2-micro | 001-R1、001-R3 |
| 部署 | Cloudflare 代理 + Cloudflare Tunnel | 不適用 | 羊.tw 子網域的唯一入口;`cloudflared` 跑在 Machine 裡,app 不對外宣告公開服務;靜態檔由 Cloudflare 快取,卡片頁不快取 | 001-R1、001-R7 |
| 交付 | GitHub Actions | 不適用 | 部署前跑前端 BDD,再以 `flyctl deploy` 部署;只有 `FLY_API_TOKEN` 放 Actions secret。後端 BDD 的 `backend-bdd` 依賴分組不進部署流程,後端 BDD 在本機跑 | 001-R1、001-R2 |
| 後端 | Python | 3.12 | 後端語言 | 001-R2 |
| 後端 | FastAPI + Uvicorn | FastAPI 0.165 | 同一個行程提供伺服器產生的頁面、靜態檔與 API | 001-R2、001-R8 |
| 後端 | Cloudflare Turnstile | 不適用 | 建卡前的人機驗證;後端呼叫 siteverify,逾時或失敗一律拒絕;驗證器可替換,測試注入假驗證器 | 001-R4 |
| 資料 | SQLite(WAL)+ SQLAlchemy Core | SQLAlchemy 2.1 | 卡片、節日、模板與速率限制紀錄;編號 `.sql` migration,同一份 DDL 給 SpecFormula 用 | 001-R3、001-R5 |
| 前端 | Jinja2 + 原生 JS + CSS | 未定 | 伺服器產生 5 種頁面(含每張卡的預覽資訊),一支 JS 模組處理送出、Turnstile 與瀏覽數回報;無建置步驟 | 001-R7、001-R8 |
| 測試 | Behave + SpecFormula Python | Behave 1.3、SpecFormula 0.0.1a2(commit `479b12a1`) | 後端 Feature File 以 `isa.yml` 的 ISA 句型執行,資料庫用 `embedded`(SQLite 暫存檔);ISA 表達不了才手寫 step | 001-R2 |
| 測試 | Playwright(Python) | 未定 | 前端 Feature File 透過 Behave 操作瀏覽器;SC-002 的 4G 模擬量測 | 001-R8、001-R9 |

## 依賴

- 後端 runtime(6 個):`fastapi`(001-R2)、`uvicorn`(001-R2)、`sqlalchemy`(001-R3)、`jinja2`(001-R8)、`httpx`(001-R4)、`regex`(001-R10)
- 前端 runtime(0 個):無(001-R8)
- 開發(3 個,`dev` 分組):`behave`(001-R2)、`playwright`(001-R8)、`pyyaml`(前端測試直接使用,issue #3)
- 後端 BDD(4 個,`backend-bdd` 分組;本機預設安裝,部署流程與正式 image 不安裝):`specformula-bdd[behave]`(001-R2)、`specformula-bridge[fastapi]`(001-R2)、`specformula-testcontainer`(001-R2)、`specformula-core`(001-R2)
- 系統套件(apt,1 個):`cloudflared`(001-R1)

## 自寫取代套件

- 防釣魚文字判斷:NFKC 正規化、點號代換、空白合併後,依序比對網址開頭、網域(固定頂級網域清單)、LINE ID、@ 帳號、電話,約 30 行(001-R6)
- 速率限制:建卡成功記 `(HMAC 來源雜湊, 時間)`,查最近 60 秒與 24 小時筆數,寫入時刪除 7 天前的紀錄,約 40 行(001-R5)

## 刻意不用

- GitHub Pages:不能設回應標頭,也無法依卡片產生預覽資訊(001-R1)
- Tower 與家中內網:公開的匿名內容服務不放進家裡內網,爆炸半徑太大(001-R1)
- Cloudflare Workers、D1:後端要改 TypeScript,SpecFormula 的 D1 接線未驗證(001-R1、001-R3)
- SPA 框架(React、Vue)與前端建置工具:頁面少、互動少,多出的依賴與供應鏈風險不值得(001-R8)
- 存原始 IP:只存 HMAC 雜湊(001-R5)

## 量測護欄

> SC 與 NFR 的量測任務(📏)照這一節執行,`/tasks` 把它照抄進每個 📏 任務;全專案只有這一份,不在各次的 plan.md 另寫。

- 判定者:AI(使用者尚未複核)(001-R9)
- P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)
- P2:不連正式站(羊.tw 子網域)與 Fly 上的正式 app;上線後的手動煙霧檢查(打開一張測試卡、貼進 LINE 看預覽)由使用者執行,不在 CI 跑(001-R9)
- P3:人機驗證在測試中一律用假驗證器;需要碰 Turnstile 時只用官方測試金鑰,正式 secret 不進 repo 與測試(001-R4、001-R9)
- P4:SC-002 用 Playwright 模擬 4G 網路在本機量,結果註明「只代表本機」(001-R9)
- P5:SC-004 是上線後的營運指標,由流量監控在春節期間量,不在 CI 量(001-R9)
- P6:任何 token、密鑰與站長憑證只放環境變數、CI secret 與 Vaultwarden;要確認時只印長度或 sha256 前 8 碼(001-R9)
- P7:SC-006 用 001-R6 的樣本檔驗收,調整用與驗收用分開,驗收用的樣本不拿來調規則(001-R6、001-R9)
