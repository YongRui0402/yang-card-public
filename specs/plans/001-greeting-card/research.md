# Phase 0 Research: 羊年賀卡

**Feature**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md) | **Date**: 2026-12-06

使用者指定的技術方向:

- 部署:傾向直接掛在 GitHub(GitHub Pages 這類),但不是絕對,也可以租一台虛擬機;研究後使用者選定 Fly.io Free plan,Google Cloud e2-micro 為備選。
- 優先順序:效能考量不高,以資安、方便維護與開發為主。
- 開發流程:要走 AI x BDD 第五章的工作流(業務 Gherkin → 介面 Gherkin/DSL → BDD 紅綠重構)。

每個「理由」都標出證據類型:**實測**(附量測環境)、**估算**(附依據)、**查證**(附來源)、**判斷**(推論)。探針與樣本放在 session 暫存區(`sfprobe/`、`r6/`、`yang-card-tune/`、`yang-card-samples/`),不進 repo;R6 的規則與樣本要在 /implement 時搬進 repo 的測試資料,並在 SC-006 的 📏 任務重測。

---

## R1. 部署架構:前端與後端放哪裡(使用者指定、NFR-008、NFR-011、SC-008)

**決策**:

- **主機**:Fly.io Free plan,單一 app、單一 `shared-cpu-1x` 256MB Machine(`fly deploy --ha=false`),區域 `nrt`(東京);SQLite 放在 1 GB 的 Fly volume。
  - 備選:Google Cloud e2-micro(Always Free,美國區),Fly.io 條款改變或額度不夠時改用;容器與 SQLite 檔原樣搬過去。
- **對外入口**:網站一律經 Cloudflare 進來。Fly app 不宣告公開的 HTTP 服務,同一台 Machine 裡跑 `cloudflared`,以 Cloudflare Tunnel 把 羊.tw 的子網域接到本機的 app;源站沒有可以繞過 Cloudflare 直接打的入口。
- **前後端合一**:同一個 FastAPI 行程提供頁面(伺服器端產生 HTML)、靜態檔與 API,不拆成 GitHub Pages 前端加另一個後端。
- **程式碼與部署**:程式碼放 GitHub(作業要求的學院組織),GitHub Actions 以 `flyctl deploy` 部署;`FLY_API_TOKEN` 只放 Actions 的 secret。
- **花費防護**:在 Fly 設 spend alert(每月 $4 的 90% 與 100% 寄信)。

**理由**:

- 查證([GitHub 社群討論 #54257](https://github.com/orgs/community/discussions/54257)、[Cloudflare Pages headers 文件](https://developers.cloudflare.com/pages/configuration/headers/)):GitHub Pages 只放靜態檔,不能設定回應標頭;CSP 只能用 meta tag,`frame-ancestors` 這類指令無法用 meta 設定。
- 判斷:FR-010、FR-017 要求每張卡的連結預覽標題各不相同,社群平台的爬蟲不執行 JS,只能由伺服器依卡片產生 HTML;FR-006、NFR-006、FR-016 還需要伺服器端狀態。GitHub Pages 只能放其中的靜態部分,仍然要另一個後端,反而多一套部署與跨網域設定。
- 查證([Cloudflare Tunnel 文件](https://developers.cloudflare.com/tunnel)):`cloudflared` 只建立往外的加密連線,源站可以封鎖所有往內的流量,只透過 Cloudflare 存取;Tunnel 免費。
- 查證([Fly.io Free plan 文件](https://docs.fly.io/about/free-plan)、[Fly.io 定價](https://fly.io/pricing/?view=full)、[changelog 2026-11-23](https://fly.io/changelog/introducing-the-free-plan.md)):綁信用卡後每月 $5 用量,涵蓋 Machines、volume 與快照、流量;最多 3 台 Machine、每個 volume 最大 5GB;超過 $5 會自動轉 Pay As You Go,**整個月改以標準價計費,沒有花費上限**,只能設 spend alert;不綁卡只有一次性 $1、7 天到期。官方 pricing 頁一處寫「所有組織都要綁卡」,和 Free plan 頁「不綁卡有 $1」不一致。
- 查證([Fly.io volume snapshots](https://docs.fly.io/volumes/snapshots)):volume 預設每日自動快照,保留 5 天,可設 1 到 60 天;快照前 10GB 免費。
- 估算(Fly 定價頁:`nrt` shared-cpu-1x 256MB $2.87/月 + volume $0.15/GB/月):每月約 $3.02,低於 $5;剩約 $1.98 的額度,以亞太出站 $0.04/GB 計,約可再承受 49GB 的源站出站流量。靜態檔由 Cloudflare 快取,源站只出 HTML 與 API 回應。
- 判斷:不用 Tower。這是讓陌生人匿名建立內容的公開服務,放在家裡內網,一旦被攻破,同一台機器上有 Vaultwarden 與 GitLab,爆炸半徑太大;Tower 停機時網站也跟著停。
- 判斷:Fly.io 是 PaaS,作業系統的修補由平台負責,沒有 SSH 要加固,比自管一台 VM 少一整類維護工作與攻擊面;這是使用者「資安與方便維護優先」最在意的兩點。換掉它的成本低:只有一個容器與一個 SQLite 檔。
- 查證(Flavio Copes〈Every hosting provider's free tier, side by side〉,2026-12 查核):Render 免費方案閒置 15 分鐘休眠且檔案系統不保存;Oracle Always Free 依官方文件,7 天內 CPU 第 95 百分位低於 20% 視為閒置、可能被回收([Oracle 文件](https://docs.oracle.com/iaas/Content/FreeTier/resourceref.htm)),低流量的賀卡站平常正好是這種狀態。
- 判斷:對照同類的自架服務 PrivateBin(匿名貼文、分享連結)與 Shlink(短網址):兩者都以單一後端行程 + 資料庫部署,前面接反向代理處理 TLS,濫用防護(限速、驗證)放在應用程式裡;本決策同一個形狀,只是反向代理換成 Cloudflare。

**考慮過的替代方案**:

- GitHub Pages 前端 + 另一個後端:不能設回應標頭、每張卡的預覽仍要後端產生,多一套部署與跨網域設定。
- Cloudflare Workers + D1:沒有主機要顧,但後端要改用 TypeScript,SpecFormula TS 版是 alpha,D1 怎麼接 SpecFormula 的資料驗證沒有驗證過,開發與 BDD 都比較不方便。
- Tower + Cloudflare Tunnel:免費且已有基礎設施,但公開服務放進家裡內網的爆炸半徑太大。
- Google Cloud e2-micro:永久免費且條款穩定,但要自己維護一台 VM(作業系統更新、防火牆、SSH);列為備選。
- Oracle Always Free:低流量會被判為閒置而回收。
- Render 免費方案:休眠且不保存檔案,SQLite 無法使用。

## R2. 後端語言、框架與 BDD 測試框架(使用者指定、FR-001~FR-017)

**決策**:

- **後端**:Python 3.12 + FastAPI 0.165 + Uvicorn,同一個行程提供頁面、靜態檔與 API。
- **BDD**:Behave 1.3 + SpecFormula Python 0.0.1a2(`specformula-bdd[behave]`、`specformula-bridge[fastapi]`、`specformula-testcontainer`),以 `SpecFormulaRunner` 執行;後端的 Feature File 優先用 `isa.yml` 宣告的 ISA 句型(API 呼叫、回應驗證、資料準備、資料驗證、時間控制),不另寫 Step Definition,ISA 表達不了的句子才手寫 step。
  - 安裝來源:SpecFormula 沒有發布到套件庫,以 git 依賴固定在 `SpecFormula/specformula-dev-framework` 的 commit `479b12a1` 的 `specformula-python/packages/*`;CI 用唯讀的 GitHub token 取得。
  - 退路:SpecFormula 在某個情境卡住時,該情境改用一般 Behave 手寫 step,不換框架。

**理由**:

- 實測(桌機,Python 3.12.14,specformula-python @479b12a1 的 5 個套件以 editable 路徑安裝,FastAPI 0.165.2、Behave 1.3.3、SQLAlchemy 2.1.10):最小的 FastAPI + SQLite 專案,`isa.yml` 設 `db_type: embedded`,只寫 Feature File 與 `environment.py`,**一行 Step Definition 都沒寫**,「建立賀卡 → 驗 201 回應 → 驗 `cards` 表有這筆」3 步全綠,約 8 秒(含安裝)。
- 實測(同上,對照組):把預期的 `views` 從 0 改成 1,同一個情境變成 1 failed;測試真的在驗資料,不是空跑全綠。
- 實測(同上):bootstrap 後環境變數只有 `DB_EMBEDDED_URL`,app 用它連 SpecFormula 建好的暫存 SQLite 檔。
- 實測(桌機,官方 e2e `test_runner_integration.py`):官方 e2e 用 PostgreSQL,在桌機因 `psycopg2` 要從原始碼編譯(缺 `pg_config`)而裝不起來;本專案用 SQLite,不需要這組依賴。
- 查證(PyPI 與 npm registry 查詢 `specformula-bdd`、`specformula-core`、`@specformula/core` 皆回 404):SpecFormula 沒有發布,只能從私有 repo 安裝。
- 查證(`specformula-python/packages/specformula-bridge/src/specformula/bridge/time.py`:`MockClock`):bridge 接受應用程式提供的時鐘物件(`set_mock_time`、`reset_time`),R5 的速率限制與 FR-008 的過期判斷可以由測試推進時間。
- 判斷:Python 是使用者前面道館(1A2B、watchlater-notes)用過的語言,第五章示範的 Behave 也是 Python;Java 參考實作最成熟,但 JVM 在 256MB 的 Machine 上吃緊,也跟使用者既有的堆疊不同。

**考慮過的替代方案**:

- SpecFormula Java(Cucumber + Spring Boot):最成熟,但 JVM 記憶體需求不適合 256MB Machine,使用者也沒有 Java 的既有專案。
- SpecFormula TypeScript(配 Cloudflare Workers):alpha,D1 的資料驗證接線沒有驗證過。
- 純 Behave 手寫 Step Definition:可行,但每一句都要自己寫,失去 dsl.md 直接對到 ISA 的好處;留作退路。

## R3. 資料儲存(NFR-005、FR-013)

**決策**:SQLite(WAL 模式)放在 Fly volume,應用程式以 SQLAlchemy 2.1 Core 存取,不用 ORM;schema 以編號的 `.sql` migration 管理,同一份 DDL 也是 SpecFormula 的資料規格。備份靠 Fly volume 每日快照,保留天數設為 14 天。

**理由**:

- 實測(R2 的探針):SpecFormula 的 `embedded` 在 Python 端就是 SQLite 暫存檔,測試用的資料庫引擎和正式環境相同,不會出現「測試用 SQLite、正式用 Postgres」的方言差異。
- 查證([Fly.io volume snapshots](https://docs.fly.io/volumes/snapshots)):每日自動快照、保留天數可設 1 到 60 天,前 10GB 免費。
- 估算(卡片一列約 200 bytes × 春節目標 1,000 張的 100 倍):100,000 張約 20MB,1 GB volume 綽綽有餘。
- 判斷:單一 Machine、單一寫入者,SQLite 足夠;少一個資料庫服務就少一個要維護與防護的東西。

**考慮過的替代方案**:

- Fly Managed Postgres:要另外付費,超出 $5 額度;多一個服務要顧。
- Cloudflare D1:隨 R1 否決 Workers 一起否決。

## R4. 人機驗證(NFR-007)

**決策**:用 Cloudflare Turnstile。前端放 Turnstile widget,建卡時把 token 一起送出;後端以 `TURNSTILE_SECRET` 呼叫 siteverify 驗證,逾時 3 秒或服務無法使用時一律拒絕建卡(不略過驗證)。驗證器是可替換的元件:BDD 測試注入一律通過的假驗證器,不連 Cloudflare;驗證失敗、服務無法使用與 token 空白三種情況,改以 Cloudflare 官方測試金鑰在 📏 量測驗。

**理由**:

- 查證([Turnstile testing 文件](https://developers.cloudflare.com/turnstile/troubleshooting/testing/)):測試用 secret `1x0000000000000000000000000000000AA` 一律通過、`2x0000000000000000000000000000000AA` 一律失敗;測試用 sitekey 產生假 token `XXXX.DUMMY.TOKEN.XXXX`;測試 secret 只接受假 token,正式 secret 只接受真 token;測試 sitekey 在 localhost 也能用。
- 查證([Turnstile server-side validation 文件](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/)):token 要由伺服器呼叫 siteverify 驗證。
- 判斷:測試若真的呼叫 siteverify,就依賴外部網路且違反量測護欄 P3;注入假驗證器讓「驗證失敗」也能在本機測。spec 的邊界情況明定驗證服務無法使用時不得略過驗證,所以逾時視同失敗。

**考慮過的替代方案**:Google reCAPTCHA(要再多一個廠商與隱私考量,Cloudflare 已經是網域與代理的供應商)、hCaptcha(同前)、自寫題目(對腳本沒用)。

## R5. 速率限制與 IP 保存(NFR-006、NFR-012、SC-007)

**決策**:

- **應用程式自己計數**:每次建卡成功記一筆 `(來源雜湊, 時間)`;建卡前查同一來源最近 60 秒與最近 24 小時的筆數,達到 5 筆或 50 筆就拒絕。時間取自可注入的時鐘(R2 的 `MockClock`),測試可以推進時間。
- **來源怎麼認**:取 Cloudflare 帶進來的 `CF-Connecting-IP`。只有在 R1 的「源站只能經 Cloudflare 進來」成立時才可信;不經 Tunnel 的部署不得沿用這個做法。
- **不存原始 IP**:來源雜湊 = HMAC-SHA256(伺服器密鑰, IP);超過 7 天的紀錄在每次寫入時一併刪除。
- **外層防護**:Cloudflare 免費方案的 1 條 rate limiting rule 用在建卡 API,門檻設得比應用程式寬,只擋明顯的洪水流量。

**理由**:

- 查證([Cloudflare rate limiting 升級說明](https://developers.cloudflare.com/waf/reference/legacy/old-rate-limiting/upgrade)):免費方案只有 1 條 rate limiting rule。
- 判斷:只靠 Cloudflare 的規則,BDD 測不到「第 6 張被擋、過一分鐘再成功」(總驗收旅程 3);門檻也不在 repo 裡,改了沒有紀錄。應用程式計數才能用 SpecFormula 的時間控制在本機測。
- 判斷:HMAC 讓資料庫外洩時無法直接還原出 IP,同時仍能判斷「同一來源」;刪除條件放在寫入時,不需要另一個排程行程。

**考慮過的替代方案**:只用 Cloudflare WAF 規則(BDD 測不到、只有 1 條)、存原始 IP 加排程清除(多一個排程,外洩時直接是 IP)。

## R6. 防釣魚文字判斷規則(FR-014、SC-006)

**決策**:給誰、從誰、祝福三欄各自照下面的定義判斷,任一欄命中就拒絕建卡,原因是「卡片文字不能含網址或聯絡方式」。

1. **正規化**(依序):
   1. Unicode NFKC 正規化(全形字母、數字、`．`、`－`、`：` 轉成半形),再轉小寫。
   2. 把代替點號的寫法換成 `.`:`點`、`dot`(不分大小寫)、`(.)`、`[.]`、`。`、`﹒`、`·`。
   3. 拿掉夾在兩個「半形字母、數字或 `.`」之間的空白(`W W W . p r i z e . c o m` → `www.prize.com`)。
2. **比對**(依序檢查,第一個命中就停):
   1. 網址開頭:`(https?|hxxps?)` 後面接 `:`、`//`(中間允許空白),或 `www` 後面接 `.`(中間允許空白)。
   2. 網域:`[a-z0-9-]+` 可重複接 `.[a-z0-9-]+`,最後接 `.` 與頂級網域,頂級網域後面不能再接英文字母;`.` 兩側允許空白。頂級網域清單:com、net、org、edu、gov、tw、cc、io、me、co、ly、gl、xyz、top、info、shop、link、app、vip、icu、club、site、online、live、cn、hk、jp、us、uk、biz、pro、asia、tk、ml、ga、cf、gq、work、fun、store、tech、cloud、page、dev、ai、to。
   3. LINE ID:`line`(前面不能緊接英文字母)或 `賴`,後面可接 `id`、`:` 或 `:`、`@`(都可省略,中間允許空白),再接 3 個以上的 `[a-z0-9._-]`。
   4. @ 帳號:`@` 後面(允許空白)接 3 個以上的 `[a-z0-9._-]`。
   5. 電話:連續 8 位以上的數字,數字之間允許空白或 `-`;`+886` 開頭時(`+` 與 `886` 之間允許空白)後面接 7 位以上。(2026-12-08 照 spec.md 邊界情況修正:原本只認 `+886` 或 `0` 開頭、後接 8 到 9 個數字,「2345 6789」這類不以 0 開頭的 8 位號碼會放行;001-US1-BE-29、BE-30 實跑紅燈發現)
3. **不擋的**:年份與吉祥數字(`2027`、`8888`、`365`)不到 8 位,不會命中電話;一般英文祝福(`online`、`deadline`)因為 `line` 前面緊接字母而不命中 LINE ID。

**理由**:

- 實測(桌機 Python 3.14.4,`r6/detect.py` 最終版,調整用樣本 `yang-card-tune/`):

| 樣本 | 用途 | 筆數 | 結果 |
|---|---|---|---|
| `phishing-tune.txt`(自擬:半形與全形網址、夾空白網域、`點com`、LINE ID、@ 帳號、電話) | 調整用 | 25 | 25 筆全部擋下 |
| `blessings-tune.txt`(自擬:含年份、吉祥數字、英文) | 調整用 | 30 | 0 筆誤擋 |
| `extra.txt`(`online`、`deadline`) | 調整用 | 2 | 0 筆誤擋 |

- 實測(同上;規則定案後才第一次打開,樣本由另一個 agent 從公開來源收集,見 `yang-card-samples/SOURCES.md`):

| 樣本 | 用途 | 筆數 | 結果 |
|---|---|---|---|
| `phishing-accept.txt`(台灣事實查核中心 13 篇、新聞 4 篇、Cofacts 5 則的真實詐騙簡訊) | 驗收用 | 27 | 27 筆全部擋下 |
| `blessings-accept.txt`(104、gofunit、TVBS 的新年與羊年吉祥話) | 驗收用 | 65 | 0 筆誤擋 |

- 判斷:中間版本的 LINE ID 規則沒有「`line` 前面不能緊接字母」,`online shopping` 經空白合併後會命中;定案版加上這個條件後,上表兩組數字都由定案版重跑。
- 判斷:驗收用的詐騙樣本 27 筆中 23 筆靠網址開頭或網域命中;LINE ID 只有 2 筆(ID 被來源遮蔽),電話 0 筆。SC-006 要求這兩類各至少 5 筆,目前只有調整用樣本涵蓋,列進待驗證。

**考慮過的替代方案**:只擋 `http`/`www`(全形、`點com`、夾空白的網域都會漏)、外部內容審查 API(多一個服務與費用,且仍要自己處理全形與夾空白)、所有英文字母都擋(英文祝福會被誤擋)。

## R7. LINE 預覽與瀏覽數(FR-006、FR-010、FR-017、SC-003、SC-008)

**決策**:

- 卡片頁由伺服器產生 HTML,`og:title`、`og:description`、`og:image` 依卡片狀態填入:正常卡用「<從誰>給<給誰>的羊年賀卡」與模板預覽圖;下架的卡標題是「這張卡已被移除」;不存在或過期的卡用通用標題,不帶任何卡片文字。
- 瀏覽數不在伺服器回應卡片頁時加,而是收件人拆開紅包時由前端 JS 呼叫一次「記一次瀏覽」的 API(只打開沒拆不計數,spec.md FR-006);社群平台的爬蟲只抓 HTML、不執行 JS,不會被計入,不必辨識 User-Agent。
- 卡片頁回應 `Cache-Control: no-store`,Cloudflare 不快取卡片頁,下架立刻對打開卡片的人生效;靜態檔照常快取。
- LINE 已快取的預覽由站長在下架後用 LINE 官方的 Page Poker 手動清除(spec.md 已改)。

**理由**:

- 查證([LINE Page Poker 清除快取說明](https://israynotarray.com/en/misc/2022/03/04/clear-line-link-preview-cache-with-page-poker/)、[kocpc 說明](https://www.koc.com.tw/archives/402160)):LINE 以 Page Poker 清除連結預覽快取,結果頁會顯示抓到的 OG 欄位;沒有找到 LINE 公開的快取時效;清除後已經送出的訊息可能仍保留舊預覽。
- 判斷:伺服器只能控制「重新抓取時拿到什麼」;已快取的預覽不在控制範圍內,所以 spec.md 的 FR-017、SC-008 已改成限定網站回應的預覽資訊(使用者 2026-12-06 同意)。
- 判斷:用前端回報瀏覽數,比維護一份爬蟲 User-Agent 清單可靠;代價是關掉 JS 的訪客不計入,對賀卡站可以接受。

**考慮過的替代方案**:伺服器回應時加瀏覽數並排除爬蟲 User-Agent(清單要維護、漏一個就多算)、每張卡動態產生預覽圖(spec 已決定用模板圖)。

## R8. 前端做法與 XSS 防護(NFR-002、NFR-009、NFR-010)

**決策**:

- 頁面用 Jinja2 範本在伺服器產生(做卡頁、卡片頁、已移除/已過期/找不到),加一支原生 JS 模組處理送出、Turnstile 與瀏覽數回報;動畫用 CSS。不用 SPA 框架,沒有前端建置步驟。
- XSS:Jinja2 開啟自動跳脫;JS 只用 `textContent` 寫入使用者文字,不用 `innerHTML`;回應加 CSP:`default-src 'self'; script-src 'self' https://challenges.cloudflare.com; frame-src https://challenges.cloudflare.com; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`。
- 不被收錄:卡片頁回應 `X-Robots-Tag: noindex` 並在 HTML 加 `<meta name="robots" content="noindex">`;網站不提供卡片清單與搜尋。
- 前端的 BDD 用 Behave + Playwright(Python)操作瀏覽器,前端、後端與 acceptance 各用一個 Behave 行程與各自的 runner,Step Definition 分開放。

**理由**:

- 判斷:頁面只有 5 種,互動只有「送出表單」「回一張」「回報瀏覽」;SPA 框架與建置步驟帶來的依賴與供應鏈風險,比它省下的工作多。
- 判斷:伺服器產生 HTML 本來就是 R7 的需要(預覽資訊要在 HTML 裡);同一份範本同時服務使用者與爬蟲,只有一條產生頁面的路徑。
- 判斷:CSP 的 Turnstile 網域取自 Turnstile 前端腳本的載入位置,實際需要的來源要在接上 widget 後用瀏覽器主控台確認(待驗證)。

**考慮過的替代方案**:React/Vue SPA(多建置步驟與依賴,卡片頁仍要伺服器產生預覽資訊)、HTMX(互動太少,用不到)。

## R9. 量測護欄(SC-001~SC-008、NFR-004、NFR-006)

**決策**:techstack.md 的「量測護欄」寫入下列 7 條,判定者為 AI(使用者尚未複核)。

- P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除。
- P2:不連正式站(羊.tw 子網域)與 Fly 上的正式 app;上線後的手動煙霧檢查(打開一張測試卡、貼進 LINE 看預覽)由使用者執行,不在 CI 跑。
- P3:人機驗證在測試中一律用假驗證器;需要碰 Turnstile 時只用官方測試金鑰,正式 secret 不進 repo 與測試。
- P4:SC-002 用 Playwright 模擬 4G 網路在本機量,結果註明「只代表本機」。
- P5:SC-004 是上線後的營運指標,由流量監控在春節期間量,不在 CI 量。
- P6:任何 token、密鑰與站長憑證只放環境變數、CI secret 與 Vaultwarden;要確認時只印長度或 sha256 前 8 碼。
- P7:SC-006 用 R6 的樣本檔驗收,調整用與驗收用分開,驗收用的樣本不拿來調規則。

**理由**:

- 判斷:這是第一次迭代,techstack.md 還沒有量測護欄;草案在研究項清單提出時一併給使用者看過,使用者同意開始取得證據(2026-12-06)。P1 改成 Uvicorn 與 SpecFormula `embedded`、P7 補上 R6 樣本,是依 R2 與 R6 的結論細化。
- 判斷:SC-004 依賴真實使用者,測試環境量不出來。

**考慮過的替代方案**:在正式站上量 SC-002 與 SC-007(會打到真實使用者的資料與 Cloudflare 規則,且限速會擋到自己)、CI 裡呼叫 Turnstile 測試金鑰(依賴外部網路,測試會因網路不穩而時紅時綠)。

## R10. 字數以字素計算(FR-004)

**決策**:給誰、從誰與祝福的字數一律以字素(grapheme cluster)計算,用 `regex` 套件的 `\X` 切分;不用 Python 的 `len()`。

**理由**:

- 判斷:FR-004 規定「一個 emoji 算一個字」;膚色、ZWJ 組合、國旗與組合重音在 Unicode 裡由多個碼位組成,`len()` 算的是碼位。
- 實測(桌機 Python 3.12,`regex` 2026.12.2,探針 `r10/probe.py`):9 組樣本(`羊年快樂`、`🐑`、`👍🏽`、`👨‍👩‍👧`、`❤️`、`🇹🇼`、`é`、`e` + 組合重音、`2027 羊年`)以 `\X` 計數 9 組全對;同一組以 `len()` 計數有 5 組算錯(`👨‍👩‍👧` 算成 5、`👍🏽`/`❤️`/`🇹🇼`/組合重音算成 2)。
- 判斷:techstack 的 5 個後端依賴與 Python 標準庫都沒有字素切分;自寫只處理 ZWJ、膚色與變體選擇字元的簡化版會漏掉國旗與組合重音,FR-004 可能不成立(system-analysis 的 Q27)。

**考慮過的替代方案**:自寫簡化版切分(會漏掉國旗與組合重音)、`grapheme` 套件(多年未更新,Unicode 版本落後)。

## 對技術堆疊的變更

這次迭代對 [specs/truth/techstack.md](../../truth/techstack.md) 的修改;逐項的清單登記在 [truth-changes.md](./truth-changes.md)。

- 新引入:Fly.io(單一 Machine + volume)、Cloudflare Tunnel 與 Cloudflare 代理、GitHub Actions 部署(R1);Python 3.12、FastAPI、Uvicorn、Behave、SpecFormula Python(R2);SQLite 與 SQLAlchemy Core(R3);Cloudflare Turnstile(R4);應用程式內的速率限制與 IP 雜湊(R5);防釣魚文字判斷規則(R6);伺服器產生的預覽資訊與前端回報瀏覽數(R7);Jinja2、原生 JS、Playwright(R8);量測護欄 P1~P7(R9);`regex` 字素切分(R10)
- 推翻既有決定:無
- 不改變技術堆疊:無

## 待驗證

| 來源 | 待驗證 | 驗證方式 / 時機 | 擋計畫? |
|---|---|---|---|
| R1 | Fly.io 是否真的要綁卡才有每月 $5(官方兩頁說法不一致) | 使用者註冊 Fly.io 時確認;deploy-plan 之前 | 否 |
| R1 | `cloudflared` 跑在 Fly Machine 裡、app 不宣告公開服務時,`*.fly.dev` 確實打不進來 | deploy-plan 的部署驗證,從外網直接打 `*.fly.dev` 應該失敗 | 否 |
| R1 | Fly volume 快照能還原出可用的 SQLite 檔 | 上線前做一次還原演練 | 否 |
| R2 | SpecFormula 的時間控制接上 FastAPI 的可注入時鐘,能推進過期與速率限制的情境 | /bdd 第一個用到時間的情境(總驗收旅程 3、5) | 否 |
| R2 | CI 以唯讀 token 從私有 repo 安裝 SpecFormula | deploy-plan 的 CI 設定 | 否 |
| R3 | data-plan 的 DBML 轉成 SpecFormula 讀得懂的 SQLite DDL | data-plan | 否 |
| R6 | 驗收樣本的 LINE ID 只有 2 筆(ID 被遮蔽)、電話 0 筆,未達 SC-006 每類 5 筆 | 上線前補收真實的 LINE ID 與電話詐騙訊息各 5 筆以上,另交給沒看過規則的人收集,在 SC-006 的 📏 任務重測 | 否 |
| R7 | LINE 爬蟲抓預覽時不執行 JS、不增加瀏覽數 | 上線後煙霧檢查:貼連結進 LINE,確認瀏覽數不變 | 否 |
| R8 | Turnstile 需要的 CSP 來源只有 `challenges.cloudflare.com` | 接上 widget 後看瀏覽器主控台有沒有 CSP 錯誤 | 否 |

## 修訂紀錄

- R10:2026-12-06 新增(字素計數),來自 system-analysis 的 Q27(S5 design-plan 發現 FR-004 的 emoji 計數沒有對應的技術)。
