# 系統分析規劃: 羊年賀卡

**Feature**: [spec.md](./spec.md) | **Research**: [research.md](./research.md) | **Techstack**: [techstack.md](../../truth/techstack.md) | **Date**: 2026-12-06

## Project Structure

### Documentation (this feature)

```text
specs/plans/001-greeting-card/
├── spec.md              # 輸入(specify 產出)
├── truth-changes.md     # 輸入(specify 建立;改 Truth 的 Skill 各自登記)
├── features/acceptance/ # 輸入(spec-by-example 產出)
├── research.md          # 輸入(technical-research 產出)
├── plan.md              # 本文件
├── ui/                  # S4 產出(E1 前端,ui-plan)
└── deploy/              # S6 產出(E6 部署與網路,deploy-plan)

specs/truth/
├── techstack.md         # 輸入(technical-research 維護)
├── contracts/
│   ├── turnstile.openapi.yaml   # S1 ADD(E4 第三方人機驗證,api-plan)
│   └── card.openapi.yaml        # S3 ADD(E2 後端 HTTP 介面,api-plan)
├── data/
│   └── card.dbml                # S7 ADD(E3 資料庫,data-plan)
└── design/
    └── backend.md               # S5 ADD(E2 後端,design-plan)
```

### Source Code (repository root)

```text
pyproject.toml               # uv 專案;SpecFormula 以 git 依賴固定 commit
fly.toml                     # E6 Fly.io 設定(`[build] dockerfile = "deploy/Dockerfile"`,Q14)
.github/workflows/           # E6 部署

app/
├── main.py                  # E2 組裝 FastAPI、注入時鐘與驗證器
├── routes/                  # E2 頁面路由與 API
├── services/                # E2 用例:建卡、看卡、記瀏覽、下架
├── domain/                  # E2 不依賴 I/O 的純函式:卡片狀態、防釣魚文字判斷
├── repos/                   # E3 資料庫的存取
├── db/migrations/           # E3 編號的 .sql migration
├── verify/                  # E4 Turnstile 的串接與假驗證器
├── templates/               # E1 Jinja2 頁面(含 E5 讀的 Open Graph 欄位)
└── static/                  # E1 原生 JS、CSS、模板預覽圖

tests/                       # 各 runner 直接讀 specs/truth/features/<端點>/ 與 Plan 的 acceptance,不複製 Feature File(Q69)
├── backend/                 # runner 類別、environment.py、steps/、isa.yml(SpecFormula,db_type: embedded)
├── frontend/                # runner 類別、environment.py、steps/(Playwright,Uvicorn 子行程)
├── acceptance/              # runner 類別、environment.py、steps/
└── measure/                 # 📏 量測腳本與 SC-006 樣本(Q71)

deploy/                      # E6 Dockerfile(單一 image:app + cloudflared,Q14)與 cloudflared 設定
```

**Structure Decision**: 單一 Python 專案、打包成**一個 image**:FastAPI 同時提供伺服器產生的頁面、靜態檔與 API,同源,不用處理 CORS;`cloudflared` 跟 app 在同一台 Fly Machine,Cloudflare 是唯一入口(research R1)。SQLite 檔放在 Fly volume,不另開資料庫服務(R3)。

後端分層是 `routes → services → (domain | repos → db | verify)`:`services/` 是用例,往下呼叫兩種對外部的轉接——`repos/` 接資料庫、`verify/` 接 Turnstile;時鐘與驗證器由 `main.py` 注入,測試換成 SpecFormula 的時間控制與假驗證器(R2、R4)。`domain/` 放卡片狀態判斷與防釣魚規則這類純函式,單元測試不必起 app。

前端沒有建置步驟:`templates/` 每種頁面一份 Jinja2 範本,`static/` 一支 JS 模組處理送出、Turnstile 與瀏覽數回報(R8)。

## 分析流程規劃

> 本段排定分析的順序與每一步指派的 planner;分析由 Phase 3 照波段交給 sub agent 執行,產出寫在 Documentation 樹列的路徑:這次迭代才有的產出在 Plan 資料夾,系統現況的規格檔在 `specs/truth/` 就地新增或修改。

### 端點盤點

這次需求涉及 6 個端點。每個端點視為一個獨立系統,分析的對象是它對外的介面:

| # | 端點 | 介面 | 這次的變更 | 業務邏輯複雜 | 需求出處 |
|---|---|---|---|---|---|
| E1 | 前端(Jinja2 頁面 + 原生 JS) | 畫面與互動:頁面種類與狀態、進場動畫、欄位錯誤提示、回一張的預填、人機驗證元件的位置、介面詞彙 | 新增 | — | FR-001、FR-003、FR-004、FR-005、FR-007、FR-008、FR-011、FR-015、FR-017、NFR-002、NFR-009、SC-001、SC-002 |
| E2 | 後端(FastAPI) | HTTP 介面:頁面路由與連結預覽欄位、建卡、記瀏覽、下架的操作、拒絕原因、站長憑證、速率限制 | 新增 | 是(① FR-005、FR-006、FR-008、FR-016、FR-017) | FR-002、FR-003、FR-004、FR-006、FR-008、FR-009、FR-010、FR-012、FR-014、FR-016、FR-017、NFR-001、NFR-006、NFR-007、NFR-010、NFR-012 |
| E3 | 資料庫(SQLite) | 資料表、關聯、唯一性與狀態約束、限速紀錄的保存期限 | 新增 | — | FR-012、FR-013、NFR-005、NFR-012 |
| E4 | 第三方人機驗證(Cloudflare Turnstile) | siteverify 的請求與回應、錯誤碼、逾時、測試金鑰 | 新增 | — | NFR-007 |
| E5 | 社群平台連結預覽(LINE 爬蟲) | 爬蟲讀取的 Open Graph 欄位、抓頁時不執行 JS、預覽快取與 Page Poker 清除 | 新增 | — | FR-010、FR-017、SC-003、SC-008 |
| E6 | 部署與網路(Fly.io + Cloudflare 代理與 Tunnel) | 對外入口、HTTPS、不公開源站、卡片頁不快取、volume 掛載與快照、密鑰注入 | 新增 | — | NFR-005、NFR-008、NFR-011、NFR-012、SC-008 |

E2 符合判準①「有狀態機」:卡片有正常、已下架、已過期三種狀態,「打開卡片」在正常時顯示內容、瀏覽數加 1、提供回一張,在已下架或已過期時只顯示提示、不加瀏覽數;狀態隨站長下架與時間超過失效時間切換(總驗收旅程 4、5)。其餘三條判準未判定為符合。

### 分析波段

排序原則:**一個介面排在它所依賴的介面都分析完之後**;同一波裡的介面彼此不依賴,可以各開一個 sub agent 平行分析。

第三方端點的介面是對方定好的,我們只能照著接、不能改,所以它不依賴我們任何一個介面;
反過來,我們這邊碰到它的介面都要遷就它。因此**第三方端點排在最前面**,依賴它的介面往後推一波。

| Wave | 步驟 | 介面 | Planner | 平行 | 排在這一波的理由 |
|---|---|---|---|---|---|
| 1 | S1 | E4 第三方人機驗證 | api-plan | ✅ 與 S2 平行 | Turnstile 的 siteverify 已經定好,不依賴任何介面;後端建卡要照它的回應與錯誤設計 |
| 1 | S2 | E5 社群平台連結預覽 | 無合適的 planner | ✅ 與 S1 平行 | LINE 爬蟲讀取的 Open Graph 欄位與抓頁行為已經定好,不依賴任何介面;後端頁面路由要照它輸出預覽欄位 |
| 2 | S3 | E2 後端 HTTP 介面 | api-plan | — | 由 FR 推出;建卡要照 S1 的 siteverify 回應與錯誤,卡片頁的預覽欄位要照 S2 記下的 Open Graph 欄位 |
| 3 | S4 | E1 前端畫面與互動 | ui-plan | ✅ 與 S5、S6 平行 | 由使用者故事推出;頁面與路由照 S3 定下的頁面路由 |
| 3 | S5 | E2 後端 | design-plan | ✅ 與 S4、S6 平行 | 從 S3 定下的契約操作拉循序圖 |
| 3 | S6 | E6 部署與網路 | deploy-plan | ✅ 與 S4、S5 平行 | 要對外開哪些路徑、哪些頁面不快取、要注入哪些密鑰由 S3 決定;往外連 siteverify 照 S1 |
| 4 | S7 | E3 資料庫 | data-plan | — | 要存什麼由 S3 的操作決定,命名沿用 S5 的設計文件 |

共 4 個 wave、7 個步驟:Wave 1 兩個介面平行(S2 無合適的 planner,不交出去),Wave 2 一個介面,Wave 3 三個介面平行,Wave 4 一個介面。

## 待決問題

> Phase 3 每一波交回的待決問題都登記在這裡;有問題擋住下一波時,在下一波開始之前把所有還沒決定的一次問完,沒有擋住就等最後一波之後一起問。

| Q | 提出的步驟 | 問題與可選的做法 | 擋住 | 決定 |
|---|---|---|---|---|
| Q1 | S1 | 呼叫 siteverify 要不要帶訪客的 `remoteip`(官方列為選填):(a)不送,少交出一份資料(先採用)(b)送 `CF-Connecting-IP`,讓 Cloudflare 多比對一項 | — | (a)不送 |
| Q2 | S1 | siteverify 回 `internal-error` 或逾時要不要重試:(a)不重試,這次建卡失敗、請使用者再送一次,和 research R4「逾時或無法使用一律拒絕」一致(先採用)(b)在 3 秒總預算內帶同一個 `idempotency_key` 重試一次 | — | (a)不重試 |
| Q3 | S1 | 驗證通過後要不要比對回應的 `hostname`:(a)不比對,只看 `success`(先採用)(b)比對是否等於部署設定的網域,部署要多注入一個預期網域的設定,測試 secret 一律回 `example.com` 所以測試要能另設 | S6 | (a)不比對 |
| Q4 | S1 | 第三方契約的錯誤碼格式:Cloudflare 的失敗回應是 `{success, error-codes[], messages[]}`,沒有 `code` 欄位:(a)`Error` 只當錯誤碼一覽,實際回應另寫成 `SiteverifyFailure`(先採用)(b)改 api-plan 的檢查,讓第三方介面用自己的錯誤欄位 | — | (a)`Error` 只當錯誤碼一覽,實際回應另寫 `SiteverifyFailure` |
| Q5 | S1 | 實測和官方文件不一致:官方說測試 secret 只接受假 token,實測 `1x…AA` 對任意字串(含 2100 字元)都回 `success: true`,用測試 secret 測不出「真 token 被拒」與 2048 字元上限:(a)知悉,正式 secret 上線後的煙霧檢查再確認(先採用)(b)另把長度上限寫成後端自己的檢查 | — | (a)知悉,正式 secret 上線後的煙霧檢查再確認 |
| Q6 | S3 | 已被移除、已過期的卡片頁回哪個 HTTP 狀態碼(找不到一律 404):(a)回 200,以頁面狀態區分(先採用)(b)回 410 Gone;LINE 遇到非 200 會不會產生預覽未查證,選 (b) 可能讓總驗收旅程 4「預覽標題是 "這張卡已被移除"」不成立 | — | (a)回 200 |
| Q7 | S3 | 「回一張」指到的原卡不存在、已被移除或已過期時建卡怎麼處理(做卡頁一律忽略這種 `replyTo`、不預填):(a)拒絕建卡,`REPLY_TARGET_NOT_FOUND`、`REPLY_TARGET_REMOVED`、`REPLY_TARGET_EXPIRED`(先採用)(b)照常建卡、不記錄回覆關係 | S4、S5 | (a)拒絕建卡,三個 `REPLY_TARGET_*` 錯誤碼 |
| Q8 | S3 | 建卡請求沒有 `CF-Connecting-IP` 標頭時:(a)拒絕建卡,`SOURCE_UNKNOWN`,照 research R5「只有經 Cloudflare 進來才可信」,本機與測試要自帶標頭(先採用)(b)改用連線的 IP 當來源 | — | (a)拒絕建卡,`SOURCE_UNKNOWN` |
| Q9 | S3 | FR-012 的回卡數與全站回卡率要不要開 API:(a)不開,由資料庫查詢取得,交給 data-plan(先採用)(b)另加站長用的統計 API | — | (a)不開 API,由資料庫查詢取得(使用者知悉網站本身不提供統計) |
| Q10 | S3 | spec 沒定的文字:通用 `og:title`「羊.tw 賀卡」;已移除、已過期、找不到的 `og:description`「到羊.tw 做一張新的賀卡」、`og:image` 用網站通用預覽圖;正常卡的 `og:description` 用 FR-015 的提示句;每天上限的訊息沿用「建卡太頻繁,請稍後再試」:(a)照這樣(先採用)(b)使用者另訂 | S4 | (a)照這樣 |
| Q11 | S3 | 站長憑證怎麼送:(a)`Authorization: Bearer`,和環境變數 `ADMIN_TOKEN` 比對,伺服器沒設定時一律拒絕(先採用)(b)換別的標頭或變數名稱 | S6 | (a)`Authorization: Bearer` + `ADMIN_TOKEN`,未設定一律拒絕 |
| Q12 | S3 | 卡片同時被下架又已過期時顯示哪一種:(a)「已被移除」優先(先採用)(b)「已過期」優先 | S5 | (a)「已被移除」優先 |
| Q13 | S6 | deploy-plan 要 compose,Fly.io 用 fly.toml:(a)另給一份只供本機的等價 compose.yaml,正式照 fly.toml + Dockerfile(先採用)(b)不給 compose | — | (a)另給本機用的 compose.yaml |
| Q14 | S6 | 檔案位置和本文件 Source Code 樹不同:(a)Dockerfile 放 `deploy/Dockerfile`,fly.toml 留根目錄寫 `[build] dockerfile`(先採用)(b)照本文件放根目錄,檢查腳本在 Plan 資料夾找不到 Dockerfile | — | (a)`deploy/Dockerfile` |
| Q15 | S6 | 沒有公開服務就沒有 Fly 的健康檢查:(a)start.sh 每 30 秒打 `GET /` 與 cloudflared `/ready`,連續 3 次失敗整台重啟(先採用)(b)app 聽 0.0.0.0 或 6PN 改用 Fly `[checks]`,同組織私網連得到 app(c)不做 | — | (a)start.sh 自我檢查 |
| Q16 | S6 | Tunnel 由哪裡管理:(a)本機設定,ingress 寫在 repo 的 cloudflared.yml,用 `TUNNEL_TOKEN` 跑(先採用;用 token 執行時本機 ingress 是否生效未實測,上線煙霧檢查確認)(b)Cloudflare dashboard 管理 | — | (a)本機設定 ingress |
| Q17 | S6 | 子網域:(a)`card.羊.tw`,只出現在 GitHub variable `PUBLIC_BASE_URL`(先採用)(b)另選;不可選 `*.home.` 底下的名稱 | — | (a)`card.羊.tw` |
| Q18 | S6 | Cloudflare 端設定(proxied CNAME、Always Use HTTPS、卡片頁不加快取規則、建卡 1 條 rate limiting、Turnstile Hostname)不在 repo:(a)站長在 dashboard 手動設,清單寫在 cloudflared.yml 註解(先採用)(b)改用 Terraform | — | (a)dashboard 手動設定 |
| Q19 | S6 | 部署約定:變數 `APP_HOST`、`APP_PORT=8080`、`DATABASE_URL=sqlite:////data/yang-card.db`、`PUBLIC_BASE_URL`、`TURNSTILE_SITEKEY`、`TURNSTILE_SECRET`、`ADMIN_TOKEN`、`RATE_LIMIT_HMAC_KEY`;進入點 `app.main:app` 單一 worker;migration 由 app 啟動時執行;SpecFormula 只放 dev group;`/static` 自己回可快取的 `Cache-Control`:(a)照這組(先採用)(b)由 S5 另定再改部署檔 | — | (a)照這組,但限速密鑰名稱與進入點依 Q29 改成設計文件的寫法 |
| Q20 | S6 | repo 放哪:origin 是家裡 GitLab,research R1 定 GitHub + Actions:(a)GitLab push mirror 到 GitHub,在 GitHub Actions 部署(先採用)(b)改 GitLab CI 部署,和 R1、techstack.md 不一致 | — | (a)GitLab push mirror 到 GitHub,GitHub Actions 部署 |
| Q21 | S6 | Fly app 名稱全域唯一:(a)先用 `yang-card`(先採用)(b)註冊時改名並改 fly.toml | — | (a)先用 `yang-card` |
| Q22 | S6 | workflow 的測試指令暫定 `uv run behave tests/features` + `playwright install chromium`:(a)照這樣,/implement 定下 SpecFormulaRunner 實際指令後替換(先採用)(b)現在就留空 | — | (a)暫定,/implement 再替換 |
| Q23 | S6 | 正式模式缺任何必要設定就拒絕啟動整個服務,比 Q11 嚴:(a)start.sh 拒絕啟動(先採用)(b)只靠 app 層各自拒絕 | — | (a)正式模式缺設定就拒絕啟動 |
| Q24 | S6 | research R1 待驗證(`*.fly.dev` 打不進來、volume 快照還原演練):(a)列為上線後由使用者做的煙霧檢查(量測護欄 P2),不放進 CI(先採用)(b)放進 CI | — | (a)上線後煙霧檢查 |
| Q25 | S5 | 模式清單請使用者確認:設計文件套用 0 個模式;卡片狀態收進 `Card.status(now)` 加 `CardStatus` 列舉,人機驗證抽成 `HumanVerifier` 介面(初步精煉,不算模式);狀態模式缺「擴充新狀態不改既有程式」的來源需求、代理人模式缺存取控制以外的 Force,都掛著:(a)就是 0 個模式(先採用)(b)套狀態模式,要先照 Q26(b)補需求 | S7 | (a)0 個模式 |
| Q26 | S5 | 卡片狀態之後會不會增加(釐清紀錄提到「檢舉累計門檻自動隱藏」留到之後的 Plan,沒有對應的 FR、NFR):(a)不補需求,本 Plan 用列舉加四處判斷,以後加狀態時改 `Card.status` 與這四處(先採用)(b)回 specify 補一條 NFR「之後要能新增卡片狀態而不必修改既有用例」,再回 design-plan 套狀態模式 | S7 | (a)不補需求 |
| Q27 | S5 | FR-004「一個 emoji 算一個字」要以 grapheme 計,techstack 的依賴與 Python 標準庫都做不到:(a)回 technical-research 加 `regex` 套件(用 `\X` 切分)並登記進 techstack(先採用)(b)自寫簡化版,只處理 ZWJ、膚色與變體選擇字元,切分不完整時 FR-004 可能不成立 | — | (a)加 `regex`,已補 research R10 與 techstack(technical-research) |
| Q28 | S5 | 契約沒說 `HUMAN_CHECK_REQUIRED` 在建卡的哪一步檢查:(a)放在人機驗證那一步的開頭,token 空白就拒絕、不呼叫驗證器(先採用)(b)和請求格式一起在第一步檢查 | — | (a)人機驗證那一步的開頭 |
| Q29 | S5 | 設定名稱與啟動方式和 S6 對不上:設計文件用 `SOURCE_HASH_KEY`、`uvicorn --factory app.main:create_production_app`;S6 部署檔用 `RATE_LIMIT_HMAC_KEY`、`app.main:app`(Q19):(a)S6 照設計文件改,重做 S6 的設定檔(先採用)(b)設計文件照 S6 改 | — | (a)S6 照設計文件改(`SOURCE_HASH_KEY`、`app.main:create_production_app`),重做 S6 |
| Q30 | S4 | 審美方向:(a)春聯紙感,米色紙底、朱紅配金、卡面用襯線體(先採用)(b)現代扁平,紅色只當點綴(c)可愛插畫風、粉嫩色;要改只動 `ui/style.css` 的 `:root` | — | 重做:使用者回饋「UI 太複雜、圖片太土、欄位太多,希望直接看到卡片長相的呈現方式;『從誰』這個詞根本不會有人用」,重做 S4 |
| Q31 | S4 | 從「回一張」填寫期間原卡被下架或過期,送出被拒(`REPLY_TARGET_REMOVED`、`REPLY_TARGET_EXPIRED`)之後:(a)顯示契約訊息,前端拿掉回覆關係,再按一次送出就是一般的卡(b)保留 `replyToCardId`,使用者自己重新整理(c)直接帶到原卡的卡片頁;(a) 會讓 FR-012「從「回一張」建立的卡必須記錄它回覆的原卡」不成立 | — | (a)顯示訊息,使用者明確按「改成一般的卡再送出」才去掉回覆關係;使用者選定後就不再是從回一張建立,FR-012 照此解讀 |
| Q32 | S4 | 分享連結怎麼顯示:(a)照 API 回的 `shareUrl` 原樣顯示(如 `https://card.xn--ht0a.tw/c/…`)(先採用)(b)畫面顯示成 `card.羊.tw`、複製時仍用原值;`xn--` 對長輩可能像詐騙連結 | — | (a)照 `shareUrl` 原樣 |
| Q33 | S4 | 做好卡之後只有「複製」:(a)只有複製,加一句提示(先採用)(b)再加一顆 LINE 網址分享按鈕,對 SC-001 有利但要確認 LINE 內建瀏覽器的行為 | — | (a)只有複製 |
| Q34 | S4 | 前端要不要先檢查欄位:(a)只靠伺服器檢查,前端只顯示「字數/上限」(以字素計,超過變紅)不擋輸入(先採用)(b)前端先查必填、長度與網址,少用掉 Turnstile token,但前後端要維護同一份防釣魚規則 | — | (a)只靠伺服器檢查 |
| Q35 | S4 | 契約與總驗收都沒寫、原型先訂的前端文字(送出提示、斷線、做好卡、回一張標題與橫幅、「瀏覽數 N」、預覽佔位字、人機驗證方塊文字,原文見 `ui/index.html`、`ui/card.html`):(a)照原型(先採用)(b)使用者另訂 | — | (a)照原型,但依 Q30 重做時跟著改 |
| Q36 | S4 | 卡片頁取不到瀏覽數時(斷線,或打開後才被下架或過期):(a)卡片照常顯示、不顯示瀏覽數(先採用)(b)顯示「瀏覽數 —」(c)整頁改成已移除或已過期 | — | (a)不顯示瀏覽數 |
| Q37 | S4 | 人機驗證還沒完成就按送出:(a)按鈕照常可按,前端顯示「請先完成人機驗證」、不送請求(先採用)(b)驗證完成前按鈕不能按 | — | (a)提示「請先完成人機驗證」 |
| Q38 | S6 | 部署注入 `TURNSTILE_SITEKEY`(Q19,前端 Turnstile 元件要用,正式模式必填),但 `specs/truth/design/backend.md` 的 `Settings.from_env()` 不讀它,頁面範本拿不到 sitekey:(a)S5 在 `Settings` 補 `turnstile_sitekey`,由頁面路由交給範本,部署檔不改(先採用)(b)前端改用寫死或建置時注入,部署檔拿掉這個變數(c)維持現狀 | — | (a)S5 在 `Settings` 補 `turnstile_sitekey`,重做 S5 |
| Q39 | S7 | 時間欄怎麼存:(a)台灣時間 ISO 8601 文字 `YYYY-MM-DDTHH:MM:SS+08:00`,到秒、固定 +08:00,字串比大小即比先後(先採用;`Clock.now()` 存入前要去微秒、固定 +08:00)(b)整數 epoch 秒(c)UTC 文字 | — | (a)台灣時間 ISO 8601 文字到秒 |
| Q40 | S7 | 「目前節日」怎麼選:(a)取 `expires_at` 最晚的一筆,本 Plan 只有羊年(先採用)(b)節日表加 `starts_at` 或 `is_current` | — | (a)取 `expires_at` 最晚的一筆 |
| Q41 | S7 | 羊年節日與三個模板的初始資料由誰寫入:(a)migration 寫入 `yang-2027`(失效 `2027-03-31T23:59:00+08:00`)與模板 `yang-mimi`、`golden-yang`、`three-yang`(先採用;總驗收 Background 準備資料會撞主鍵,Step 要改成先清空或比對)(b)另寫初始資料腳本 | — | (a)migration 寫入 |
| Q42 | S7 | 原卡被刪時回卡的外鍵行為:(a)`restrict`,有回卡的原卡不能刪,保住 FR-012 統計;本 Plan 只下架不刪卡(先採用)(b)`set null` | — | (a)`restrict` |
| Q43 | S7 | research R3 待驗證「DBML 轉成 SQLite DDL」:實測 pydbml 轉出 PostgreSQL 寫法(`COMMENT ON`、`ALTER TABLE … ADD FOREIGN KEY`),SQLite 不能直接執行:(a)migration `.sql` 照 DBML 手寫(外鍵寫在 `CREATE TABLE` 內、文字主鍵加 `NOT NULL`、每條連線 `PRAGMA foreign_keys = ON`),規定寫在 DBML Project Note(先採用)(b)寫 DBML 轉 SQLite 的轉換腳本 | — | (a)migration 照 DBML 手寫 |
| Q44 | S4 | 欄位錯誤的文字:契約 `x-messages` 是「「給誰」必須填寫」「「從誰」最多 12 個字」這類句子,照做畫面會出現「從誰」(使用者已說「從誰這個詞根本不會有人用」):(a)前端依錯誤碼換成卡面說法(「寫上收件人的名字」「寫上你的名字」「寫一句祝福」「收件人最多 12 個字」「你的名字最多 12 個字」「祝福最多 50 個字」)並標紅該欄,契約不動(b)回 api-plan 把契約這六句 `x-messages` 改成卡面說法,並回 specify 把 spec.md US1 驗收情境 5 的「畫面指出「給誰」必須填寫」改成同樣的說法;與 spec.md US1 驗收情境 5「畫面指出「給誰」必須填寫」不一致 | — | (b)契約六句 `x-messages` 與 spec.md US1 驗收情境 5 都改成卡面說法(重做 S3、轉交 specify) |
| Q45 | S4 | 卡片上的署名寫法(契約卡片頁正常狀態寫顯示「給<給誰>」「從<從誰>」):(a)「給 阿嬤」與「— 小明」(b)「從 小明」(c)「小明 敬上」;(a)、(c) 與 spec.md US1 驗收情境 3「則看到該模板與「給阿嬤」「從小明」與祝福文字」不一致,選 (a) 或 (c) 要回 specify 改這句、回 api-plan 改契約的顯示描述 | — | (a)「給 阿嬤」與「— 小明」,spec.md US1 驗收情境 3 與契約顯示描述跟著改(重做 S3、轉交 specify) |
| Q46 | S4 | 卡片頁正常狀態要不要放「做一張新的」入口(契約 `x-page-states` 寫有,使用者要求畫面精簡):(a)不放,「回一張」本身就進做卡頁(先採用;要回 api-plan 拿掉契約這一項)(b)提示下方加不顯眼的文字連結 | — | (a)不放,契約拿掉這一項(重做 S3) |
| Q47 | S4 | 選模板的樣子(契約做卡頁寫列出模板的「名稱、預覽圖」):(a)只列名稱加配色小圓點,卡片本身就是預覽(先採用;要回 api-plan 改契約這一句);LINE 預覽用的模板圖(og:image)要照新的審美重畫(b)選擇列放預覽圖縮圖 | — | (a)只列名稱與配色,契約改這一句(重做 S3) |
| Q48 | S4 | 人機驗證的樣子:(a)Turnstile 用 interaction-only 模式,一般使用者看不到元件,按鈕下方只留一行小字「人機驗證中…」或「已通過人機驗證」(先採用)(b)一直顯示 Turnstile 元件(c)連小字也不顯示 | — | (a)interaction-only + 一行小字 |
| Q49 | S3 | 原型 `ui/mock.js` 還抄著舊的六句 `x-messages`,並用 `FIELD_TEXT` 在前端換句子,契約改完後這層替換多餘、註解不符(畫面文字相同):(a)S4 同步原型,改成直接顯示契約的 `message`,拿掉 `FIELD_TEXT` 與舊註解(先採用)(b)原型不動,/implement 照契約做 | — | (a)併入 S4 重做(使用者要求依設計研究重做原型),原型改成直接顯示契約的 `message` |
| Q50 | S3 | 契約裡仍有「給誰」「從誰」當規格內部的欄位指稱(`og:title` 佔位 `<從誰>給<給誰>的<節日名稱>賀卡`、已移除/已過期的 `mustNotContain`、欄位說明),畫面不會出現這兩個詞:(a)不改,符合 spec.md 釐清紀錄「給誰、從誰只留作規格內部的欄位名稱」(先採用)(b)全部換成收件人、寄件人名字 | — | (a)不改 |
| Q51 | S3 | 做卡頁「模板只列名稱與配色」,但配色在 DBML 與 API 都沒有欄位:(a)配色屬前端靜態樣式,依 `templateId` 寫在 CSS,之後新增模板要一起加 CSS(先採用)(b)模板加配色欄,回 data-plan 與 design-plan | — | (a)配色寫在 CSS,依 `templateId` 對應 |
| Q52 | S4 | 第二版原型被使用者退回:「這個UI 一點都不新年也沒有羊的元素,也沒有賀年卡的感覺,請你上網作一下功課」;依設計研究(`brief.md` 與三個方向樣張)選審美方向:(a)紅包開卡 + 三個模板各用一種畫法(羊咩咩拜年=Riso 套色可愛羊、金羊納福=燙金單線羊頭、三羊開泰=剪紙斗方)(先採用)(b)全用紅包燙金(c)剪紙斗方(d)Riso 套色 | — | (a)紅包開卡 + 三模板各一種畫法,重做 S4 |
| Q53 | S4 | 卡片頁先看到紅包、要點「開」才看到卡片:(a)點「開」才拆,拆紅包就是 FR-005 的進場動畫;spec FR-005 補「先以紅包呈現、點開後」,SC-002 改量「看見寫著收件人的紅包 ≤ 2 秒」(動畫約 1.95 秒另計);dsl-refine 在前端步驟補一步點「開」(b)紅包出現幾秒後自動拆開(c)不用點,載入就自動播拆紅包;(a) 與 spec.md FR-005「打開分享連結時,系統必須顯示這張卡的模板、給誰、從誰與祝福,並以進場動畫呈現」、SC-002「卡片頁在模擬 4G 網路下,看見卡片內容的時間不超過 2 秒」不一致 | — | (a)點「開」才拆;spec FR-005、NFR-004、SC-002、US1 驗收情境 3 跟著改 |
| Q54 | S4 | 瀏覽數什麼時候記:(a)照契約,正常狀態頁面載入就記,只看到紅包沒拆也算(b)拆開紅包才記,回 api-plan 改 `recordCardView` 的呼叫時機;(a) 與 spec.md FR-006「卡片每在瀏覽器中被顯示一次,瀏覽數加 1」不一致(紅包未拆時卡片還沒顯示) | — | (b)拆開紅包才記,重做 S3、S4 |
| Q55 | S4 | 做卡頁的收件人寫在紅包袋上(Q52),契約 `getMakeCardPage` 寫「卡面上的收件人」:(a)照 Q52,回 api-plan 改契約這句,回 specify 把 US2 獨立測試改成「紅包袋上已填收件人」(b)收件人改回卡面上;(a) 與 spec.md US2 獨立測試「做卡頁卡面已填收件人「小明」、署名「阿嬤」」不一致 | — | (a)收件人寫在紅包袋上;改契約(重做 S3)與 spec US2 獨立測試 |
| Q56 | S4 | 字型:楷體、宋體在 Android 上通常沒有,缺時三羊開泰與金羊納福會退回黑體:(a)先用系統字型堆疊(先採用;建議之後走 b)(b)自架同源常用字子集字型(woff2 + `font-display: swap`),字檔大小會影響 SC-002(c)全部用黑體 | — | (a)先用系統字型堆疊,之後再評估自架子集字型 |
| Q57 | S4 | LINE 預覽圖規格未查證:現為 PNG 1200×630(116~470 KB),羊在中央 630×630、被裁成方形仍在,圖上沒有使用者文字,路徑 `/static/og/<templateId>.png` 與 `/static/og/site.png`:(a)照這樣,上線後貼進 LINE 煙霧檢查(先採用)(b)改 JPEG 或縮小 | — | (a)照現在規格,上線煙霧檢查 |
| Q58 | S4 | 混色、SVG 雜訊濾鏡與 3D 翻轉在低階 Android 的 LINE 內建瀏覽器未實機測:(a)保留,上線前實機確認(先採用)(b)雜訊改成同源靜態材質圖 | — | (a)保留,上線前實機確認 |
| Q59 | S3 | spec.md 還有兩處寫打開或重新整理就算一次瀏覽(US1 驗收情境 4、〈邊界情況〉),和 Q54 不一致:(a)改成「打開並拆開」「重新整理後再拆開紅包,每次都算一次」(先採用)(b)不改,由 dsl-refine 解讀 | — | (a)依 Q54 的決定照改 spec.md |
| Q60 | S3 | FR-015 的非官方提示在紅包還沒拆時要不要顯示:(a)紅包下方與拆開後的卡片下方都固定顯示(先採用)(b)拆開後才顯示 | — | (a)維持使用者已同意的 UI(紅包下方已顯示提示) |
| Q61 | S4 | 瀏覽數在拆紅包的哪個時間點記:(a)按下「開」的那一刻,回應通常在動畫播完前回來;按了馬上關也算一次(先採用;符合 spec.md 釐清紀錄「瀏覽數在拆開紅包時才加 1」)(b)動畫播完、卡片完整出現時才記 | — | (a)按下「開」的那一刻 |
| Q62 | S4 | 卡片頁 12 字長署名遇到左下「春」字貼紙或下方角花:(a)裝飾讓位,署名在旁邊折成兩行、字級不變(先採用)(b)依字數縮小署名字級、保持一行 | — | (a)裝飾讓位,署名折兩行 |
| Q63 | S4 | 做卡頁 12 字署名的輸入欄只看得到約 9 個字,其餘要捲動(原本就有):(a)這次不動(先採用)(b)署名欄依字數縮小字級 | — | (b)署名欄依字數縮小字級,12 字都看得到(重做 S4 小改) |
| Q64 | S4 | 祝福輸入框高度的正式做法:(a)照搬原型,換字級後約 0.2 秒內每個畫格重量一次(先採用)(b)CSS `field-sizing: content`,不支援時退回 JS,要先查 iOS LINE 內建瀏覽器支援度 | — | (a)照搬原型的 JS 量測 |
| Q65 | S4 | 卡片頁專用的長署名留白 CSS(`.tpl-*:not(.is-editing) .card-from`)也套到做卡頁(外層 `make-stage` 帶 `tpl-*` 又沒有 `is-editing`),做卡頁署名列左側多墊 6~22cqw:(a)原型維持現狀,/implement 時把這幾條限定在卡片頁(先採用)(b)現在就修,做卡頁署名列位置會變 | — | (a)原型維持,/implement 時限定在卡片頁 |
| Q66 | S4 | 署名欄縮字沿用收件人欄的分級(4 字以下 s、5~7 字 m、8 字以上 l=`.7em`),8 字時其實放得下大一點的字:(a)維持,與收件人欄一致(先採用)(b)署名另訂門檻 | — | (a)維持,與收件人欄一致 |
| Q67 | S4 | 含 emoji 的 12 字署名在三羊開泰、羊咩咩拜年只剩約 3.5~4.5px 餘裕,實機字型不同可能又要捲:(a)維持,上線前實機確認(先採用)(b)l 級改約 `.68em`,或改成量實際字寬縮字 | — | (a)維持,上線前實機確認 |
| Q68 | tasks | 契約、設計與原型要求、但這次沒有任何 Scenario 逼得出來的行為:建卡的請求格式與 `SOURCE_UNKNOWN`、三欄必填與長度(FR-003、FR-004,spec.md US1 驗收情境 5、6)、`TEMPLATE_NOT_FOUND`、`REPLY_TARGET_*`(Q7、Q31)、`HUMAN_CHECK_*` 與 429 的 `Retry-After`、每天 50 張上限與 7 天前紀錄的刪除(NFR-012)、research R6 完整的防釣魚規則(Feature File 只有 1 筆全形網址)、正式環境的組裝(`TurnstileVerifier`、`create_production_app`、`Settings.from_env`)、找不到頁(FR-007,spec.md US1 驗收情境 7)、`views-offline`(Q36)、`ADMIN_CREDENTIAL_INVALID`、正常卡的 `og:description` 與 HTML 的 robots meta;沒有它們正式站不能上線(沒有正式驗證器與組裝):(a)回 spec-by-example 補 Example 再跑 dsl-refine、gherkin-and-dsl,補好後照〈補任務不重編既有的編號〉在對應 phase 尾端補任務,這份 tasks.md 先不排(b)不回上游,照契約、設計與原型實作,寫進最相關 phase 的 🟢(T005、T008、T014、T017、T023)與 ⚙,不寫測試,比照 `features/退回清單.md` 的決定;能自動量的另以 📏 量(T030、T032、T035、T037、T038)(先採用)(c)這次迭代不做,列入下一次 | — | (b)照契約做、不寫測試,寫進對應 🟢 任務,能量的另用 📏;完成報告逐項列出沒有 Scenario 保護的行為,只做契約寫到的、不順手加(2026-12-07 kevin-twin 代為決定,本人授權) |
| Q69 | tasks | 兩個端點與 acceptance 各用一個 Behave 行程,Feature File 在 `specs/truth/features/<端點>/`、Step Definition 不能放進 `specs/`:(a)`tests/backend/`、`tests/frontend/`、`tests/acceptance/` 各放一個 runner 類別(後端繼承 `SpecFormulaRunner`),在 `setup_paths` 把 `steps_dir`、`environment_file` 指到自己的資料夾,以 `uv run python -m behave -r tests.<端點>.runner:<類別>` 執行(已在 session 暫存區以 behave 1.3.3 實測 dry-run 可行);專案此刻還沒有測試資料夾,〈端點〉表的「測試支援資料夾」先寫「無」,implement 以各任務點名的檔為準(先採用)(b)用 SpecFormula 的 `specformula.dsl.source` 把 Feature File 鏡像進 `tests/` 底下的 cache 再跑(每個端點一份 behave.ini,要 `cd`;命令列傳單一檔案時 cache 會指到那個檔,單檔 Runner 不可行)(c)用 behave 的 `BEHAVE_STAGE`,在 repo 根目錄放 `backend_steps/`、`backend_environment.py` 等 | — | (a)每端點一個 runner 類別(2026-12-07 kevin-twin 代為決定) |
| Q70 | tasks | 前端 JS 的檔案拆法:techstack.md 與 research R8 寫「一支 JS 模組處理送出、Turnstile 與瀏覽數回報」,原型拆成 `make.js`、`card.js`、`art.js`、`mock.js`:(a)`app/static/app.js` 一支處理送出、Turnstile 與瀏覽數回報,卡面插畫照原型另放 `app/static/art.js`(只畫圖、不碰網路),`mock.js` 不搬(先採用)(b)全部併成一支(c)照原型拆檔,回 technical-research 改 techstack 的寫法 | — | (a)`app.js` 加只畫圖的 `art.js`(2026-12-07 kevin-twin 代為決定) |
| Q71 | tasks | 📏 量測腳本與 SC-006 樣本放哪:(a)`tests/measure/` 進 repo,之後的迭代可以重量;SC-006 的驗收樣本搬進 `tests/measure/samples/sc006/`(research 寫明 /implement 時要搬進 repo)(先採用)(b)腳本只放 session 暫存區,量完不進 repo,只留 `measurements.md` 的數字 | — | (a)`tests/measure/` 進 repo;樣本搬進前確認沒有真人的 LINE ID 或電話(已查:research R6 的驗收樣本取自公開來源,LINE ID 已被來源遮蔽),有的話換成同格式假值(2026-12-07 kevin-twin 代為決定) |
| Q72 | tasks | SC-002「模擬 4G」spec.md 沒有定網路參數與樣本數:(a)Playwright Chromium 以 CDP 套 Chrome DevTools 的「Slow 4G」預設(較保守)、停用快取,三個模板的卡片頁各量 5 次,取最大值和 2 秒比較(先採用)(b)「Fast 4G」預設(c)取中位數比較 | — | (a)Slow 4G、停用快取、每模板 5 次取最大值(2026-12-07 kevin-twin 代為決定) |
| Q73 | tasks | SC-006 要釣魚樣本每類至少 5 筆,research R6 的驗收樣本 LINE ID 只有 2 筆、電話 0 筆(research〈待驗證〉R6),而且樣本放在 session 暫存區、會被清掉:(a)T029 照現有樣本量,每類實際筆數寫進 `measurements.md`,未達 5 筆的類別判為「樣本不足、未驗收」,由使用者上線前補收(研究寫明要交給沒看過規則的人收集)(先採用)(b)量測前請使用者先補收樣本(c)由 AI 另外收集(違反 P7 調整用與驗收用分開的精神,收集者看過規則) | — | (a)照現有樣本量,未達 5 筆的類別判「樣本不足、未驗收」,列進完成報告由 Kevin 上線前補收;不由 AI 自行收集(P7)(2026-12-07 kevin-twin 代為決定) |
| Q74 | tasks | 時間預算:spec.md 的時間預算是 2 小時(不含等待使用者),estimate_tasks 估合計 1173 分、關鍵路徑 779 分,加已用規劃約 600 分,遠超預算:(a)不砍,全做,超出照實記錄在完成報告(b)只做 P1(US1),延後 US2、US3(c)先做後端,前端與 acceptance 延後 | — | (a)不砍,全做;超出照實記錄,實作期間盯範圍不擴張(2026-12-07 kevin-twin 代為決定,本人授權) |
| Q75 | tasks | `/analyze` 第 1 輪 A1、A2:spec.md 有 3 個驗收情境沒有 Scenario,也不在 Q68 的清單(US1 驗收情境 1 列出 3 個模板、US2 驗收情境 3 改名後仍記錄回覆、US3 驗收情境 4 下架不存在的卡回 404 `CARD_NOT_FOUND`),另外沒有任何任務確認正式組裝打 `/__test__/clock` 是 404:(a)比照 Q68(b) 加進 T017、T020、T014 的補做說明,時鐘端點的 404 加進 T035 的量測(b)回 spec-by-example 補 Example | — | (a)比照 Q68(b) 同一原則補進 T014、T017、T020 與 T035,完成報告列為沒有 Scenario 保護的行為(2026-12-07,沿用 kevin-twin 對 Q68 的決定) |
| Q76 | implement T017 | 前端的 `app.js`、`style.css` 與預覽圖從 `/static` 載入,後端段合併後沒有任何程式掛載 `/static`,T017 的檔案清單沒有 `app/main.py`:(a)把 `app/main.py`(只加 `/static` 掛載)補進 T017(b)另開 Setup 任務(c)停下等本人 | — | (a)補進 T017,只加那一行掛載(2026-12-07 kevin-twin 代為決定) |
| Q77 | implement T004 | 後端 dsl.md〈測試接縫〉寫每個情境建全新的 SQLite 暫存檔、情境結束檢查在丟掉暫存檔前執行;實況(已讀 SpecFormula 0.0.1a2 原始碼查證)是整個行程共用一個暫存檔、每個情境結束時清空全部資料表,且 SpecFormula 的 `after_scenario` 先於專案的執行:(a)現在把 dsl.md 的描述改成實況,不改 Feature File(b)這次不改,下次迭代對齊 | — | (a)已改 `specs/truth/features/backend/dsl.md` 測試接縫與 `建卡紀錄仍是 {張數} 筆` 的說明(2026-12-07 kevin-twin 代為決定) |
| Q78 | implement T017 | 做卡頁列出節日的模板:設計文件模3 的 `TemplateRepo.current_festival()`、`list_templates()` 沒有建,`app/repos/templates.py` 不在 T017 點名範圍,`CardService._current_festival_templates` 直接讀 `TemplateRepo._engine` 查 SQL(跨層存取私有屬性):(a)現在補任務加這兩個方法(b)交給 design-verify 的架構修正輪一併修(c)不修 | — | (b)交 design-verify 修正輪,委派時直接點名這一處;修正輪沒修掉就列進完成報告(2026-12-07 kevin-twin 代為決定) |
| Q79 | implement T016 | 前端假 Turnstile 元件照 dsl.md 寫,真元件 render callback、reset、送出被拒後重取 token 的順序沒有實測:(a)一次性探針,本機 Playwright 載入官方 `api.js` 配官方公開測試 sitekey `1x00000000000000000000AA`,探針放 session 暫存區,不碰正式金鑰、不改 Cloudflare 設定(b)不做,列未驗證 | — | (a)做一次性探針;結果和假元件對不上時登記待決問題,不直接改測試(2026-12-07 kevin-twin 代為決定) |
| Q80 | implement T023 | Q79 探針結果(2026-12-07,本機 Playwright Chromium、官方 `api.js?render=explicit`、公開測試 sitekey):render 後容器立刻有空的 `cf-turnstile-response` 欄位,約 1.7 秒後欄位先有值、callback 後觸發;reset 同步清空欄位、約 1.7 秒後再給 token 與 callback;重新整理從 render 重來;測試 token 就是 `XXXX.DUMMY.TOKEN.XXXX`,和假元件的順序一致。另外發現:頁面有 `id="turnstile"` 的元素時,`api.js` 沒載入(被擋或斷線)的情況下 `window.turnstile` 是那個 div,`app.js` 的 `typeof turnstile === "undefined"` 判斷不成立,接著 `turnstile.render` 丟 TypeError,「人機驗證無法使用」的處理走不到:(a)在 T023(已點名 `app/static/app.js`)把判斷改成 `typeof window.turnstile?.render !== "function"`,並把探針結果回填到 `tests/frontend/support/turnstile_fake.js` 的檔頭註解,不寫測試(比照 Q68(b))(b)不修,列進完成報告 | — | (a)補進 T023,只改那一個判斷與假元件註解(2026-12-07,沿用 kevin-twin 對 Q76 的原則) |
| Q81 | implement T038 | 〔交付確認〕39/39 任務完成、後端 26、前端 30、跨端點 5 個 Scenario 全綠、本機部署煙霧過;SC-006 照 Q73 判樣本不足、未驗收。是否交付這次迭代?(a)交付,spec.md 改已交付並在本機提交一筆 commit,不 push、不開 MR,未驗證項目列進完成報告(b)不交付,先補 SC-006 樣本再交付(c)不交付,回去改其他地方 | — | (a)交付;SC-006 樣本、SC-002 實網、手機版面、Cloudflare 快取列進完成報告的未驗證,上線前由使用者補(2026-12-07,kevin-twin 代為決定) |
| Q82 | implement T038 | 〔交付確認〕design-verify 完整跑(E2 後端)〈交你判斷〉判1~判10:判1 `app/settings.py`、判2 `app/db/migrate.py`、判3 測試組裝(analysis A6)、判5 設計沒寫的三個函式、判6 `/static` 掛載、判10 循序圖沒畫取節日與模板,(a)回寫設計文件(b)不回寫;判4 `AdminGuard` 每次請求新建,(a)改設計照程式(b)修正輪改程式;判7 建卡與建卡紀錄不在同一交易,(a)接受(b)開下一個 Plan;判8 子套件沒有 `__init__.py`;判9 修1 讓走不到的邊界改回空清單 | — | 判1、2、3、5、6、10 選(a)以 design-verify 回寫決定寫進 `specs/truth/design/backend.md`,truth-changes.md 不另加列(整檔已是 ADD);判4 選(a)改設計;判7 選(a)接受、列進完成報告;判8 不處理;判9 接受(2026-12-07,kevin-twin 代為決定) |
