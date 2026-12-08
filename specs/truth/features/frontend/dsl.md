# 前端 DSL

> 範圍:前端(Jinja2 伺服器產生的頁面 + 原生 JS)的做卡頁(含模板選項、必填與字數上限的提示)、建卡成功的分享畫面、卡片頁的紅包與拆開後的卡面、已被移除、已過期與找不到的頁面、「回一張」的預填,是這個端點唯一的一份句型定義(Truth)。`specs/truth/features/frontend/` 底下每一個 Feature File 用到的句型都在這裡。
> 案例 ID 以各 Feature File 的案例 ID 標籤為準,一律帶 plan 前綴(例如 `@001-US1-FE-01`);需求與研究編號也一樣,對應 `specs/plans/<NNN>-…/` 的 spec.md、research.md。介面細節的來源見「介面來源」。

## 介面來源

句型用到的每一項介面,都要標明依據是正式產出還是假設。正式產出(Plan 的 `plan.md` 與 `ui/` 原型,Truth 的 `contracts/`、`data/`)出來之後,把「假設」逐列對齊並改成「正式」。路徑一律從 `specs/` 寫起。

| 介面項目 | 來源 | 依據 |
|---|---|---|
| 做卡頁:模板選擇 `#tpl-picker`(每個模板一個 `label.tpl-option`,裡面是視覺隱藏的 `input[type=radio][name="templateId"]` 與模板名稱;選模板是點文字等於模板名稱的那個 `label`)、紅包袋上的收件人 `#toName`、卡面的祝福 `#blessing` 與署名 `#fromName`、送出按鈕 `#submit`、錯誤提示 `.notice-error`、出錯的欄位 `aria-invalid="true"` | 正式 | `specs/plans/001-greeting-card/ui/index.html`、`specs/plans/001-greeting-card/ui/make.js` |
| 建卡成功畫面:`[data-state="created"]` 與分享連結 `#share-url`(`<input readonly>`,比對它的 `value`) | 正式 | `specs/plans/001-greeting-card/ui/index.html` 的「建卡成功」區塊 |
| 活動已結束畫面:`[data-state="ended"]` 的 `#ended-title`,不顯示表單 | 正式 | `specs/plans/001-greeting-card/ui/index.html`;`specs/truth/contracts/card.openapi.yaml` 的 `getMakeCardPage` 的「活動已結束」狀態 |
| 「回一張」預填:`/?replyTo=<cardId>`,`#toName` 是原卡的從誰、`#fromName` 是原卡的給誰,送出時帶 `replyToCardId` | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `getMakeCardPage`;`specs/plans/001-greeting-card/ui/make.js` |
| 卡片頁的紅包 `#hb`(袋面 `[data-hb-to]`)、「開」`#open`、卡面 `#card`(`[data-card-to]`、`[data-card-blessing]`、`[data-card-from]`)、模板 class `tpl-<templateId>`、瀏覽數 `#views`、「回一張」`#reply`(`<a href="/?replyTo=<cardId>">`,在同一頁導覽,不開新分頁)、提示 `.safety-notice`(卡片頁只有一個) | 正式 | `specs/plans/001-greeting-card/ui/card.html`、`specs/plans/001-greeting-card/ui/card.js` |
| 已被移除、已過期、找不到頁面:`[data-state="removed"]`、`[data-state="expired"]`、`[data-state="not-found"]` 的標題與「做一張新的」連到 `/`;已被移除、已過期回 200,找不到回 404 | 正式 | `specs/plans/001-greeting-card/ui/card.html`;`specs/truth/contracts/card.openapi.yaml` 的 `getCardPage` 的 `x-page-states` |
| 拆開紅包時才呼叫一次 `POST /api/cards/{cardId}/views`;已被移除、已過期的頁面不呼叫;記瀏覽失敗時頁面進入 `views-offline` 狀態,顯示 `.views[data-state="views-offline"]`、不顯示 `#views` | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `getCardPage`、`recordCardView`;`specs/plans/001-greeting-card/ui/card.html` |
| 建卡 `POST /api/cards` 的請求本文與錯誤回應的 `message`、`field`;必填與字數上限的錯誤提示 `.notice-error[data-state="to-name-required"]` 等六種狀態 | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `createCard` 與 `Error` |
| 站長下架 `POST /api/admin/cards/{cardId}/takedown`(前置用) | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `takedownCard` |
| 資料表 `cards`、`festivals`、`templates`(前置寫入與 ② 讀取) | 正式 | `specs/truth/data/card.dbml` |
| Playwright(Python)經 Behave 操作瀏覽器 | 正式 | `specs/truth/techstack.md` 的「測試」列 |
| 以 Uvicorn 子行程跑測試用 app 工廠(假人機驗證器、暫存 SQLite、`PUBLIC_BASE_URL=https://yang.test`、亂數 `ADMIN_TOKEN`) | 假設 | `specs/plans/001-greeting-card/features/系統分析假設.md`「測試用 app 工廠」「前端測試的伺服器」列;techstack 量測護欄 P1 只寫了本機 Uvicorn 子行程 |
| 測試用時鐘端點 `GET`、`POST /__test__/clock`(只掛在測試用 app 工廠) | 假設 | `specs/plans/001-greeting-card/features/系統分析假設.md`「測試用時鐘端點」列;契約沒有,也不得出現在正式環境 |
| Turnstile 前端元件:做卡頁以 `https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit` 載入,JS 模組呼叫 `turnstile.render('#turnstile', { sitekey, appearance: 'interaction-only', callback, 'error-callback', 'expired-callback' })`;拿到 token 時 `#turnstile` 裡的 `input[name="cf-turnstile-response"]` 有值。測試以 Playwright 攔截換成假元件 | 假設 | `specs/plans/001-greeting-card/features/系統分析假設.md`「Turnstile 假元件」列;techstack 量測護欄 P3 只寫測試用假驗證器 |
| 打開不存在的分享連結:`GET /c/<不存在的識別碼>` 回 404 的找不到頁面 `[data-state="not-found"]` | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `getCardPage` 的 `404`;`specs/plans/001-greeting-card/ui/card.html` |
| 每位訪客一個瀏覽器 context,帶自己的 `CF-Connecting-IP` | 假設 | `specs/plans/001-greeting-card/features/系統分析假設.md`「訪客來源位址」列 |

## 展開說明

只列「換了說法」的 acceptance 步驟:左欄是該次迭代 `specs/plans/<NNN>-…/features/acceptance/` 的原文,中欄是本端點的句型,右欄說明為什麼這樣換。照字面就能對上的步驟不列。整條旅程在本端點都沒有對應行為時,加一列 `@<NNN>-旅程N | 本端點沒有對應 | 原因`(`check_trace.py` 依此判定本端點不需覆蓋該旅程)。完全無法展開的步驟不寫在這裡,也不寫進 Feature File,改列在退回清單,由使用者決定要不要回 `spec-by-example`。
依迭代分開列:每次迭代一個小節,只在這次的小節加列;別次迭代的小節是那一次 acceptance 的換法紀錄,不改。

### 001 羊年賀卡

| acceptance 步驟 | 本端點的寫法 | 說明 |
|---|---|---|
| 一個 acceptance Example 裡的多個 When 與 Then | 拆成多個端點 Example:每個被驗證的面向各自一個 Rule;只留被測的那一個 When,其餘動作改成 Given(`已…`) | acceptance 是流程顆粒度,端點層的 Act 只有一句 |
| `"小明" 拿到 "小明給阿嬤" 這張卡的分享連結` | Then `"{訪客}" 看到 "{卡片名稱}" 這張卡的分享連結` | 前端驗的是畫面上出現的分享連結 |
| `"小明給阿嬤" 的卡在 LINE 的預覽標題是 "…",預覽圖是…`、`"國稅局給全體市民" 的卡在 LINE 的預覽標題是 "這張卡已被移除"` | 本端點沒有對應 | 預覽資訊是伺服器輸出給爬蟲的 HTML 欄位,瀏覽器畫面上看不到,在後端驗 |
| `"阿嬤" 打開 "小明給阿嬤" 的卡`(正常的卡) | 前置用 Given `"{訪客}" 已打開 "{卡片名稱}" 的卡`,被測的動作用 When `"{訪客}" 拆開紅包` | 打開分享連結先看到紅包,拆開才看到卡面、才記瀏覽(001-FR-005、Q54) |
| `"訪客" 打開 "國稅局給全體市民" 的卡`、`"阿公" 打開 "小華給阿公" 的卡`(已被移除、已過期) | When `"{訪客}" 打開 "{卡片名稱}" 的卡` | 這兩種狀態的頁面沒有紅包可拆,打開就是被測的動作 |
| `"小明給阿嬤" 的卡瀏覽數是 1`(拆開時) | Then `"{訪客}" 看到這張卡的瀏覽數是 {次數}` | 前端驗畫面上拆開後顯示的瀏覽數 |
| `"國稅局給全體市民" 的卡瀏覽數是 1`、`"小華給阿公" 的卡瀏覽數是 1`(下架或過期後打開) | Then `"{卡片名稱}" 的卡瀏覽數仍是 {次數},這次打開沒有記瀏覽` | 這兩種頁面不顯示瀏覽數;前端的等價是頁面沒有送出記瀏覽的請求 |
| `"阿嬤" 在 "小明給阿嬤" 的卡按 "回一張"` | 被測時照字面用 When;前置用 Given `"{訪客}" 已從 "{卡片名稱}" 的卡按了 "回一張"`;拆開後提供「回一張」另用 Then `"{訪客}" 看到可以按的 "{按鈕}"` | 「回一張」按鈕在拆開紅包後出現(001-FR-011),是拆開這一步跟著變的欄位 |
| `"阿嬤給小明" 的卡是回覆 "小明給阿嬤" 的卡` | Then `"{訪客}" 送出的卡標明回覆 "{卡片名稱}" 的卡` | 前端的等價是送出的建卡請求帶著原卡識別碼 |
| `"小明給阿嬤" 的卡回卡數是 1` | 本端點沒有對應 | 回卡數不顯示在任何畫面上,在後端驗 |
| `"小明" 打開 "阿嬤給小明" 的卡`、`"小明" 看到模板 "金羊納福" 的卡,寫著:` | Given `有一張用模板 "{模板}" 做的卡:` 建好阿嬤回的卡,再走 Given `已打開` 與 When `拆開紅包` | 前一步建出的卡在端點層改成前置資料,只留拆開當被測的動作 |
| `前一個動作被拒絕,原因是 "卡片文字不能含網址或聯絡方式"`、`前一個動作被拒絕,原因是 "建卡太頻繁,請稍後再試"` | Then `"{訪客}" 看到原因 "{原因}"`;另一條 Rule 用 `"{訪客}" 看到 "{欄位}" 欄被標出有錯` | 畫面顯示回應的 `message`,並標出 `field` 指的那一欄;標欄位是同一步驟跟著變的欄位 |
| `"郵局給親愛的用戶" 的卡不存在`、`"阿明給二舅" 的卡不存在` | Then `"{訪客}" 沒有看到分享連結` | 前端的等價是畫面沒有出現建卡成功與分享連結 |
| `時間過了 1 分鐘`、`時間來到台灣時間 "2027-04-01 00:00"` | Given `時間過了 {分鐘} 分鐘`;過期改用 Given `"{卡片名稱}" 的卡已經 "過了節日的卡片失效時間"` | 時間推進只是前置 |
| `"站長" 下架 "國稅局給全體市民" 的卡` | Given `"{卡片名稱}" 的卡已經 "被站長下架"` | 前端沒有管理畫面(001-FR-016),下架只是前置 |
| `"路人" 沒有站長憑證就下架 "國稅局給全體市民" 的卡`、`前一個動作被拒絕,原因是 "沒有站長權限"` | 本端點沒有對應 | 前端沒有下架的畫面,在後端驗 |
| `"訪客" 看到 "這張卡已被移除" 與做新卡的入口,沒有 "回一張"`、`"阿公" 看到 "這張卡已過期" 與做新卡的入口,沒有 "回一張"` | Then `"{訪客}" 看到 "{提示}"`、`"{訪客}" 看到做新卡的入口`、`"{訪客}" 沒有看到 "{按鈕}"`,另加 `"{訪客}" 沒有看到下列卡片文字:` | 提示、入口與沒有回一張可以各自錯,各一條 Rule;不顯示卡片內容是 001-FR-008、001-FR-017 寫明、同一步驟跟著變的欄位 |
| `"小華" 用模板 "三羊開泰" 做一張卡:`(活動結束後)、`前一個動作被拒絕,原因是 "羊年賀卡活動已結束"` | When `"{訪客}" 打開做卡頁`,Then `"{訪客}" 看到 "{提示}"` 與 `"{訪客}" 沒有看到做卡的表單` | 活動結束後做卡頁不顯示表單(`getMakeCardPage` 的「活動已結束」),畫面上沒有可以送出的地方 |
| `"阿嬤" 選模板 "金羊納福",寫祝福 "你也羊年快樂" 送出` | 被測時照字面用 When;前置用 Given `"{訪客}" 已從 "{卡片名稱}" 的卡按了 "回一張"` | 「回一張」進到做卡頁是送出的前置 |

## 驗證層次

每個 Then 不只看畫面上有沒有某段字。下面四層是撰寫 Step Definition 時的最低要求,各句型的「測試撰寫語意」以 ①②③ 標出它要做哪幾層;④ 不寫在句型裡,每個情境結束時一律執行。

| 層 | 驗什麼 | 抓得到的錯(舉例) |
|---|---|---|
| ① 畫面 | 以 Playwright 找到原型定義的元素,確認看得見(visible)而且文字完全相同;否定的 Then 確認元素不存在或看不見 | 錯誤訊息被畫面自己改寫、卡面把署名放到收件人、紅包沒拆就先顯示瀏覽數 |
| ② 伺服器狀態 | 直接讀測試伺服器的 SQLite 暫存檔,確認畫面上的結果在資料庫裡也成立 | 畫面顯示瀏覽 1 次但資料庫還是 0、分享連結的識別碼在資料庫找不到 |
| ③ 網路請求 | 讀這個動作期間瀏覽器送出的請求紀錄:該送的請求恰好送一次、帶對的本文,不該送的沒有送 | 已過期的頁面仍呼叫記瀏覽、回一張送出時沒帶 `replyToCardId` |
| ④ 情境結束檢查 | 見「情境結束檢查」:主控台錯誤、對外請求、CSP 違規、使用者文字當成網頁內容 | JS 例外被吞掉、測試時偷偷連到 Cloudflare、內嵌腳本被 CSP 擋下 |

## 測試接縫

| 接縫 | 狀態 | 用途 |
|---|---|---|
| Playwright(Python)同步 API,在 Behave 的 Step Definition 裡操作 Chromium;每位訪客一個 browser context(`reduced_motion="no-preference"`、`extra_http_headers` 帶這位訪客的 `CF-Connecting-IP`) | 要新增 | 做動作、驗 ① ③ ④ |
| 測試伺服器:每個情境開始前以子行程啟動 `uvicorn --factory app.testing:create_test_app --host 127.0.0.1 --port <N>`,環境變數 `DATABASE_URL` 指向新的 SQLite 暫存檔、`PUBLIC_BASE_URL=https://yang.test`、亂數的 `ADMIN_TOKEN` 與 `SOURCE_HASH_KEY`;port 由測試行程先向作業系統要一個空的 port,以 `--port <N>` 傳入;`DATABASE_URL` 寫成 `sqlite:///<暫存檔的絕對路徑>`,`create_test_app` 啟動時自己套用 migration(含預先寫入的節日與模板);就緒條件是 10 秒內 `GET /__test__/clock` 回 200,逾時即情境失敗。子行程的標準輸出與標準錯誤持續讀走,不讀它們判斷就緒 | 要新增 | 跑被測的頁面與 API |
| 測試用時鐘端點:`POST /__test__/clock` 本文 `{ "now": "YYYY-MM-DDTHH:MM:SS+08:00" }` 設定時鐘,回 204;`GET /__test__/clock` 回 `{ "now": "YYYY-MM-DDTHH:MM:SS+08:00" }`,比對時把兩邊都解析成時間點再比相等;只有測試用 app 工廠掛這兩條路由,正式的 `create_production_app` 沒有 | 要新增 | 設定與推進時間 |
| 測試行程直接以 SQLAlchemy 開同一個 SQLite 暫存檔 | 要新增 | 寫入前置的卡片、驗 ② |
| Turnstile 假元件:以 `context.route("https://challenges.cloudflare.com/**")` 回一段假的 `api.js`,只提供介面來源寫的那一種整合:定義 `window.turnstile` 的 `render`、`reset`、`getResponse`、`remove`;`render(容器, 選項)` 的容器可以是選擇器字串或元素,回傳 widgetId;`reset`、`getResponse`、`remove` 接受 widgetId 或不帶參數(不帶就是最後一個);`render` 在容器裡放一個 `input[name="cf-turnstile-response"]`,下一個事件迴圈把它的值設成 `XXXX.DUMMY.TOKEN.XXXX` 並呼叫 `選項.callback`;`reset` 清空後同樣再給一次。伺服器端是假驗證器 | 要新增 | 不連外網也能送出 |
| 內容寫法的代換:`用模板 "{模板}" 做一張卡:` 的 Step Definition 在填入輸入欄之前,依共用定義「內容寫法」把 Data Table 每一格的記號換成實際字元;句子參數不放記號 | 要新增 | 送出空值、只有空白與超過字數上限的欄位 |
| 請求紀錄:每個 context 監聽 `request` 與 `requestfinished`,依送出順序記下序號、方法、網址、請求本文、回應的狀態碼與回應本文(JSON 解析後) | 要新增 | 驗 ③ 與 ④ E2 |
| 站長操作與時鐘的 HTTP client:Playwright 的 `APIRequestContext`,不帶任何訪客的 `CF-Connecting-IP`;站長憑證取自啟動子行程時產生的環境變數,只放進 `Authorization` 標頭,不印、不寫進任何紀錄 | 要新增 | `被站長下架` 的前置與設定時鐘 |

測試以黑箱方式跑:測試程式不引用 `app/` 的任何模組,只透過瀏覽器、HTTP 與 SQLite 暫存檔和被測系統互動;每個 Behave 行程只開一個 Chromium,每個情境開關自己的 context。情境結束檢查 E1~E4 掛在 Behave 的 `after_scenario`,不論前面步驟成敗都執行,不過時丟出 `AssertionError` 讓情境失敗;回收放在 `finally`:關閉所有 context、終止並回收 Uvicorn 子行程(不留殭屍行程)、刪掉暫存檔(含 `-wal`、`-shm`)。前端與後端各自用一個 Behave 行程跑自己的資料夾,兩邊的 Step Definition 不在同一個行程註冊。

## 共用定義

句型參數與「測試撰寫語意」用到下面這幾個詞,意思以這裡為準。

| 詞 | 意思 |
|---|---|
| 內容寫法 | 只用在 `用模板 "{模板}" 做一張卡:` 的 Data Table 與 Examples 格子(其他句型的表格照字面):`〔空〕` 是空字串、`〔半形空白〕` 是 U+0020、`〔全形空白〕` 是 U+3000、`〔Tab〕` 是 U+0009,記號可以連著寫;整格是「一個字×正整數」時,把那個字重複正整數次(`好×13` 是 13 個「好」、`😀×51` 是 51 個 😀),「一個字」指使用者看到的一個字(字素,以 Unicode UAX #29 擴充字素叢集為準,即 Python `regex` 的 `\X`);其他格子照字面。輸入欄填的是代換後的字串 |
| 句型參數 | 字串參數一律用雙引號包住,例如 `"阿嬤" 拆開紅包`;整數參數不加引號,例如 `瀏覽數是 1`;Data Table 與 Examples 的格子不加引號 |
| 訪客 | 句子裡的人名是訪客代稱,不代表收件人或寄件人;第一次出現時建立這位訪客的 browser context,同一個情境裡沿用;來源位址照列舉值「訪客」 |
| 卡片名稱 | `<從誰>給<給誰>`,例如「小明給阿嬤」;由 `有一張用模板 "{模板}" 做的卡:` 或建卡成功時記下名稱對應的卡片識別碼,之後的句子以名稱找回識別碼;找不到即步驟失敗 |
| 現在 | 最後一次設定給測試用時鐘端點的時間;`現在是台灣時間` 把 `YYYY-MM-DD HH:MM` 轉成 `YYYY-MM-DDTHH:MM:00+08:00` 送出 |
| 等到出現 | 正向的 Then 把它的 ①②③ 一起反覆檢查直到全部成立,超過「等待畫面上限」仍不成立即失敗;③ 的時間窗是從前一個動作開始到檢查的當下,同一種請求有多筆時「恰好一次」照字面算,讀回應內容時取最後一筆 |
| 文字完全相同 | 元素的 `textContent` 去掉頭尾空白(含換行)後,和預期的字串完全相同;中間的空白不動 |
| 看得見的一個 | 「有一個看得見的 X」指看得見的 X 恰好一個;同一頁裡隱藏的其他狀態(例如另外兩種提示頁的 `h1`)不算 |
| 確認沒有 | 否定的 Then 先等「沒出現判定時間」,再檢查沒有符合的元素或請求;檢查請求時的時間窗是「從前一個動作開始,到這個 Then 的等待結束為止」,不是只到動作結束 |
| 動作紀錄 | 每個 When 記下:句子原文、訪客、句子裡的卡片名稱(有的話)、動作開始時的請求紀錄序號與 `cards` 筆數、`用模板…做一張卡:` 代換後要填入的給誰、從誰、祝福三個字串、動作結束時的請求紀錄序號與網址、「等不到」的條件(有的話)。When 裡每一段等待(頁面 `load`、等 token、找元素、最後的畫面狀態)各自用等待畫面上限,任何一段逾時都記成等不到。Given 不記 |
| 等不到 | When 等的畫面狀態超過「等待畫面上限」都沒出現時,When 不失敗,在動作紀錄記下「等不到:<條件>」;接在這個 When 之後的每一個 Then 一律斷言失敗,失敗訊息以「When 等不到:<條件>」開頭,後面才是這個 Then 自己的預期與實際。頁面打不開(連線被拒、HTTP 5xx)不算等不到,是步驟失敗 |
| 前一個動作 | 一句 Then 的前一個動作,是這個 Example 裡排在它前面、離它最近的那個 When 的動作紀錄 |
| 前置失敗 | Given 的檢查沒過時,丟出訊息以「前置狀態建立失敗:」開頭的 `AssertionError` 讓情境失敗,和 Then 的失敗分開回報。Given 的 ① 一樣「等到出現」,上限用該句型的等待畫面上限,到了仍沒出現就是前置失敗 |
| 目前的頁面 | 這位訪客最後開的那一頁(在頁內導覽到別的網址仍算同一頁);開新頁時舊頁不關。「目前的卡片頁」「目前的做卡頁」都是指它 |
| 這張卡 | 沒有卡片名稱參數的句子裡,指目前的頁面網址 `/c/<卡片識別碼>` 的那張卡 |
| 資料欄位的格式 | 以 `specs/truth/data/card.dbml` 為準:時間欄(`cards.created_at`、`festivals.expires_at`)是台灣時間文字 `YYYY-MM-DDTHH:MM:SS+08:00`;祝福在 `cards.blessing`;模板名稱在 `templates.name`;卡片屬於哪個節日看 `cards.template_id` → `templates.festival_id` |

## 情境結束檢查

每個情境最後一律執行,任一項不過即情境失敗。

| # | 檢查 | 做法 |
|---|---|---|
| E1 | 主控台錯誤 | 每個 context 的每一頁,`pageerror` 事件數為 0,`console` 的 `error` 事件數為 0;「Failed to load resource」以訊息的 `location.url` 對回請求紀錄:那個請求的狀態碼是契約為該操作在 `responses` 宣告過的任一個時不算(例如建卡的 400、429,找不到頁的 404),對不回請求或狀態碼沒宣告的都算 |
| E2 | 沒有對外請求 | 請求紀錄裡每一個 `http`、`https` 請求的主機都是測試伺服器(`127.0.0.1:<port>`);被假元件攔下的 `challenges.cloudflare.com` 不算;`data:`、`blob:`、`about:` 不算請求 |
| E3 | CSP 違規 | 每一頁載入時注入的 `securitypolicyviolation` 監聽器,經 `context.expose_binding` 即時把違規回報給測試行程(頁內導覽後也不會遺失),記下的違規數為 0 |
| E4 | 使用者文字不成為網頁內容 | 情境結束時還開著、網址是 `/c/<卡片識別碼>` 的每一頁(做卡頁的卡面預覽是輸入欄,不檢查),在它的 `#card` 裡(沒有 `#card` 或沒有某個欄位的視為通過,存不存在由其他 Then 管),沒有任何元素是從卡片的給誰、從誰、祝福文字產生的(只檢查卡面三個欄位的子節點都是文字節點;001-US1-FE-40 的祝福含 HTML 與腳本樣式,正確的系統子節點仍只有文字節點) |

## 列舉值

句型裡標為列舉的參數,只能用下表「值」欄的值。

| 參數 | 值 | 對應的畫面或請求 | 對應的狀態 |
|---|---|---|---|
| 訪客 | 小明 | `CF-Connecting-IP: 203.0.113.1` | — |
| 訪客 | 阿嬤 | `CF-Connecting-IP: 203.0.113.2` | — |
| 訪客 | 阿明 | `CF-Connecting-IP: 203.0.113.3` | — |
| 訪客 | 小華 | `CF-Connecting-IP: 203.0.113.4` | — |
| 訪客 | 阿公 | `CF-Connecting-IP: 203.0.113.5` | — |
| 訪客 | 訪客 | `CF-Connecting-IP: 203.0.113.6` | — |
| 訪客 | 冒充者 | `CF-Connecting-IP: 203.0.113.66` | — |
| 節日 | 羊年 | — | `festivals.name` 為 `羊年`(`festival_id` 為 `yang-2027`) |
| 模板 | 羊咩咩拜年 | 模板選項的 label 文字;卡面 class `tpl-yang-mimi` | `templates.template_id` 為 `yang-mimi` |
| 模板 | 金羊納福 | 模板選項的 label 文字;卡面 class `tpl-golden-yang` | `templates.template_id` 為 `golden-yang` |
| 模板 | 三羊開泰 | 模板選項的 label 文字;卡面 class `tpl-three-yang` | `templates.template_id` 為 `three-yang` |
| 欄位 | 收件人 | `#toName`(紅包袋上的收件人) | 建卡回應的 `field` 為 `toName` |
| 欄位 | 署名 | `#fromName`(卡面的署名) | 建卡回應的 `field` 為 `fromName` |
| 欄位 | 祝福 | `#blessing` | 建卡回應的 `field` 為 `blessing` |
| 變成 | 被站長下架 | — | 以 `Authorization: Bearer <測試的 ADMIN_TOKEN>` 呼叫 `takedownCard`,回 200;`cards.removed` 為 1 |
| 變成 | 過了節日的卡片失效時間 | — | 把時鐘設成這張卡所屬節日的 `festivals.expires_at` 加 1 分鐘(羊年是 `2027-04-01T00:00:00+08:00`);`GET /__test__/clock` 讀回相同 |

## Given 句型

Given 也要驗:每一句做完都以 ① 或 ② 確認前置狀態真的建立了,沒建好就是前置失敗;Given 等不到也是前置失敗。

| 句型 | Gherkin 參數 | Data Table | 預設參數 | 測試撰寫語意 | 用到它的案例 |
|---|---|---|---|---|---|
| `節日 "{節日}" 的卡片失效時間是台灣時間 "{失效時間}",模板有:` | • `節日`:列舉(節日)<br>• `失效時間`:字串,台灣時間 `YYYY-MM-DD HH:MM` | • `模板`(必填):列舉(模板),依排列順序 | 無 | 不寫入資料,只確認 migration 預先寫入的資料:② `festivals` 有一筆 `name` 等於節日、`expires_at` 等於失效時間轉成 `YYYY-MM-DDTHH:MM:00+08:00`;屬於這個節日的 `templates` 依 `sort_order` 排列,名稱恰好依序等於表格每一列 | 001-US1-FE-01、001-US1-FE-03、001-US1-FE-04、001-US1-FE-05、001-US1-FE-06、001-US1-FE-07、001-US1-FE-08、001-US1-FE-09、001-US1-FE-10、001-US1-FE-11、001-US1-FE-12、001-US1-FE-13、001-US1-FE-14、001-US1-FE-15、001-US1-FE-16、001-US1-FE-18、001-US1-FE-20、001-US1-FE-24、001-US1-FE-26、001-US1-FE-30、001-US1-FE-31、001-US1-FE-32、001-US1-FE-33、001-US1-FE-34、001-US1-FE-35、001-US1-FE-36、001-US1-FE-37、001-US1-FE-38、001-US1-FE-39、001-US1-FE-40、001-US1-FE-41、001-US1-FE-42、001-US1-FE-43、001-US2-FE-02、001-US2-FE-22、001-US2-FE-27、001-US2-FE-28、001-US2-FE-29、001-US2-FE-44、001-US2-FE-45、001-US3-FE-17、001-US3-FE-19、001-US3-FE-21、001-US3-FE-23、001-US3-FE-25 |
| `現在是台灣時間 "{時間}"` | • `時間`:字串,台灣時間 `YYYY-MM-DD HH:MM` | 不支援 | 無 | `POST /__test__/clock` 送出轉好的時間。② `GET /__test__/clock` 讀回的 `now` 和送出的是同一個時間點 | 001-US1-FE-01、001-US1-FE-03、001-US1-FE-04、001-US1-FE-05、001-US1-FE-06、001-US1-FE-07、001-US1-FE-08、001-US1-FE-09、001-US1-FE-10、001-US1-FE-11、001-US1-FE-12、001-US1-FE-13、001-US1-FE-14、001-US1-FE-15、001-US1-FE-16、001-US1-FE-18、001-US1-FE-20、001-US1-FE-24、001-US1-FE-26、001-US1-FE-30、001-US1-FE-31、001-US1-FE-32、001-US1-FE-33、001-US1-FE-34、001-US1-FE-35、001-US1-FE-36、001-US1-FE-37、001-US1-FE-38、001-US1-FE-39、001-US1-FE-40、001-US1-FE-41、001-US1-FE-42、001-US1-FE-43、001-US2-FE-02、001-US2-FE-22、001-US2-FE-27、001-US2-FE-28、001-US2-FE-29、001-US2-FE-44、001-US2-FE-45、001-US3-FE-17、001-US3-FE-19、001-US3-FE-21、001-US3-FE-23、001-US3-FE-25 |
| `時間過了 {分鐘} 分鐘` | • `分鐘`:整數 | 不支援 | 無 | 把「現在」加上分鐘數,`POST /__test__/clock` 送出。② 讀回相同 | 001-US1-FE-03 |
| `有一張用模板 "{模板}" 做的卡:` | • `模板`:列舉(模板) | • `給誰`(必填):收件人<br>• `從誰`(必填):寄件人<br>• `祝福`(必填):祝福文字 | 無 | 以 SQLAlchemy 在 `cards` 寫入一筆:`card_id` 是新產生的 22 個 URL 安全字元、`template_id` 照列舉值、三個文字照表格、`views` 0、`removed` 0、`reply_to_card_id` 空、`created_at` 是現在;記下卡片名稱 `<從誰>給<給誰>` 對應這個識別碼。② 讀回這筆,每一欄相同 | 001-US1-FE-11、001-US1-FE-12、001-US1-FE-13、001-US1-FE-14、001-US1-FE-15、001-US1-FE-16、001-US1-FE-18、001-US1-FE-20、001-US1-FE-24、001-US1-FE-26、001-US1-FE-38、001-US1-FE-39、001-US1-FE-40、001-US1-FE-41、001-US2-FE-02、001-US2-FE-22、001-US2-FE-27、001-US2-FE-28、001-US2-FE-29、001-US2-FE-44、001-US2-FE-45、001-US3-FE-17、001-US3-FE-19、001-US3-FE-21、001-US3-FE-23、001-US3-FE-25 |
| `"{訪客}" 已打開 "{卡片名稱}" 的卡` | • `訪客`:列舉(訪客)<br>• `卡片名稱`:字串 | 不支援 | • 等待畫面上限 5000 毫秒 | 在這位訪客的 context 開新頁,前往 `/c/<卡片識別碼>`,等到紅包 `#hb` 出現。① 袋面 `[data-hb-to]` 的文字等於這張卡的給誰,`#open` 看得見,卡面 `#card` 看不見 ③ 這段期間沒有送出 `POST /api/cards/<卡片識別碼>/views` | 001-US1-FE-11、001-US1-FE-12、001-US1-FE-13、001-US1-FE-14、001-US1-FE-15、001-US1-FE-16、001-US1-FE-40、001-US1-FE-41、001-US2-FE-29 |
| `"{訪客}" 已拆開 "{卡片名稱}" 的紅包` | • `訪客`:列舉(訪客)<br>• `卡片名稱`:字串 | 不支援 | • 等待畫面上限 5000 毫秒 | 先照 `已打開` 做一次,再按 `#open`,等到卡面 `#card` 出現、`#views` 顯示數字(上限到了即前置失敗)。① 卡面的給誰、從誰、祝福等於這張卡 ② `cards.views` 比拆開前多 1 ③ 恰好送出一次 `POST /api/cards/<卡片識別碼>/views`,回 200 | 001-US1-FE-26、001-US1-FE-38、001-US2-FE-27、001-US3-FE-25 |
| `"{訪客}" 已重新整理目前的頁面` | • `訪客`:列舉(訪客) | 不支援 | • 等待畫面上限 5000 毫秒 | 在這位訪客目前的頁面(卡片頁)重新載入,等到紅包 `#hb` 出現(上限到了即前置失敗)。① 卡面 `#card` 看不見,`#open` 看得見 ② 重新載入期間沒有送出 `POST /api/cards/<卡片識別碼>/views` | 001-US1-FE-38 |
| `"{訪客}" 已從 "{卡片名稱}" 的卡按了 "回一張"` | • `訪客`:列舉(訪客)<br>• `卡片名稱`:字串 | 不支援 | • 等待畫面上限 5000 毫秒 | 先照 `已拆開` 做一次,再按 `#reply`,等到做卡頁的表單 `#maker` 看得見(上限到了即前置失敗)。① 網址是 `/?replyTo=<卡片識別碼>`;`#toName` 的值等於這張卡的從誰、`#fromName` 的值等於這張卡的給誰 | 001-US2-FE-02、001-US2-FE-28、001-US2-FE-44、001-US2-FE-45 |
| `"{訪客}" 已把做卡頁的 "{欄位}" 改成 "{值}"` | • `訪客`:列舉(訪客)<br>• `欄位`:列舉(欄位)<br>• `值`:字串 | 不支援 | • 等待畫面上限 5000 毫秒 | 在這位訪客目前的做卡頁,把列舉值對應的輸入欄清空後填入值。① 那一欄的值等於值,另外兩欄的值不變 | 001-US2-FE-44、001-US2-FE-45 |
| `"{訪客}" 在過去 1 分鐘內已經做了 {張數} 張卡` | • `訪客`:列舉(訪客)<br>• `張數`:整數,1 以上 | 不支援 | 無 | 把時鐘設成現在減 30 秒;用這位訪客 context 的 `request`(帶同一個 `CF-Connecting-IP`)呼叫 `POST /api/cards` `張數` 次,本文是 `templateId` `three-yang`、`toName` `測試收件人<第幾張>`、`fromName` 訪客、`blessing` `新年快樂`、`turnstileToken` `XXXX.DUMMY.TOKEN.XXXX`,每次都要回 201;再把時鐘設回現在。② `cards` 恰好多了 `張數` 筆,`GET /__test__/clock` 讀回現在 | 001-US1-FE-03、001-US1-FE-07、001-US1-FE-08 |
| `"{卡片名稱}" 的卡已經 "{變成}"` | • `卡片名稱`:字串<br>• `變成`:列舉(變成) | 不支援 | 無 | 照列舉值「變成」那一列的做法讓這張卡變成那個狀態;被站長下架時站長憑證只從環境變數取,不寫進任何輸出。② 照列舉值的狀態欄確認 | 001-US3-FE-17、001-US1-FE-18、001-US3-FE-19、001-US1-FE-20、001-US3-FE-21、001-US2-FE-22、001-US3-FE-23、001-US1-FE-24、001-US3-FE-25、001-US1-FE-26 |

## When 句型

When 只負責做動作與記錄,不做判斷,等不到結果也不失敗、記下「等不到」交給 Then;這段期間的請求由請求紀錄記進動作紀錄。

| 句型 | Gherkin 參數 | Data Table | 預設參數 | 測試撰寫語意 | 用到它的案例 |
|---|---|---|---|---|---|
| `"{訪客}" 用模板 "{模板}" 做一張卡:` | • `訪客`:列舉(訪客)<br>• `模板`:列舉(模板) | • `給誰`(必填):收件人<br>• `從誰`(必填):寄件人<br>• `祝福`(必填):祝福文字 | • 等待畫面上限 5000 毫秒 | 在這位訪客的 context 開新頁前往 `/`;在 `#tpl-picker` 點 label 是模板名稱的選項;`#toName` 填給誰、`#blessing` 填祝福、`#fromName` 填從誰;等到 `#turnstile input[name="cf-turnstile-response"]` 有值(假 Turnstile 給出 token)後按 `#submit`;等到 `[data-state="created"]` 或任一個 `.notice-error` 看得見,或到等待上限為止(逾時記下等不到) | 001-US1-FE-01、001-US1-FE-03、001-US1-FE-04、001-US1-FE-05、001-US1-FE-06、001-US1-FE-07、001-US1-FE-08、001-US1-FE-30、001-US1-FE-32、001-US1-FE-33、001-US1-FE-34、001-US1-FE-35、001-US1-FE-36、001-US1-FE-37 |
| `"{訪客}" 選模板 "{模板}",寫祝福 "{祝福}" 送出` | • `訪客`:列舉(訪客)<br>• `模板`:列舉(模板)<br>• `祝福`:字串 | 不支援 | • 等待畫面上限 5000 毫秒 | 在這位訪客目前的做卡頁,在 `#tpl-picker` 點這個模板,`#blessing` 清空後填祝福,不改 `#toName`、`#fromName`;等假 Turnstile 給出 token 後按 `#submit`;等到 `[data-state="created"]` 或任一個 `.notice-error` 看得見,或到等待上限為止 | 001-US2-FE-02、001-US2-FE-28、001-US2-FE-44、001-US2-FE-45 |
| `"{訪客}" 拆開紅包` | • `訪客`:列舉(訪客) | 不支援 | • 等待畫面上限 5000 毫秒 | 在這位訪客目前的卡片頁按 `#open`;等到卡面 `#card` 看得見,而且 `#views` 顯示數字或 `.views[data-state="views-offline"]` 看得見,或到等待上限為止 | 001-US1-FE-11、001-US1-FE-12、001-US1-FE-13、001-US1-FE-14、001-US1-FE-15、001-US1-FE-16、001-US1-FE-38、001-US1-FE-40、001-US1-FE-41、001-US2-FE-29 |
| `"{訪客}" 打開 "{卡片名稱}" 的卡` | • `訪客`:列舉(訪客)<br>• `卡片名稱`:字串 | 不支援 | • 等待畫面上限 5000 毫秒 | 在這位訪客的 context 開新頁前往 `/c/<卡片識別碼>`,等到頁面 `load` 事件,再等到紅包 `#hb`、`[data-state="removed"]`、`[data-state="expired"]`、`[data-state="not-found"]` 其中一個看得見,或到等待上限為止 | 001-US1-FE-18、001-US1-FE-20、001-US1-FE-24、001-US1-FE-26、001-US1-FE-39、001-US2-FE-22、001-US3-FE-17、001-US3-FE-19、001-US3-FE-21、001-US3-FE-23、001-US3-FE-25 |
| `"{訪客}" 打開卡片識別碼 "{卡片識別碼}" 的分享連結` | • `訪客`:列舉(訪客)<br>• `卡片識別碼`:字串,照原樣放進路徑 | 不支援 | • 等待畫面上限 5000 毫秒 | 在這位訪客的 context 開新頁前往 `/c/<卡片識別碼>`(不經過卡片名稱),等到頁面 `load` 事件,再等到紅包 `#hb`、`[data-state="removed"]`、`[data-state="expired"]`、`[data-state="not-found"]` 其中一個看得見,或到等待上限為止 | 001-US1-FE-42、001-US1-FE-43 |
| `"{訪客}" 在 "{卡片名稱}" 的卡按 "回一張"` | • `訪客`:列舉(訪客)<br>• `卡片名稱`:字串 | 不支援 | • 等待畫面上限 5000 毫秒 | 在這位訪客目前顯示這張卡的頁面按 `#reply`,等到做卡頁 `#maker` 看得見,或到等待上限為止 | 001-US2-FE-27 |
| `"{訪客}" 打開做卡頁` | • `訪客`:列舉(訪客) | 不支援 | • 等待畫面上限 5000 毫秒 | 在這位訪客的 context 開新頁前往 `/`,等到 `#maker` 或 `[data-state="ended"]` 看得見,或到等待上限為止 | 001-US1-FE-09、001-US1-FE-10、001-US1-FE-31 |

## Then 句型

| 句型 | Gherkin 參數 | Data Table | 預設參數 | 測試撰寫語意 | 用到它的案例 |
|---|---|---|---|---|---|
| `"{訪客}" 看到 "{卡片名稱}" 這張卡的分享連結` | • `訪客`:列舉(訪客)<br>• `卡片名稱`:字串,`<從誰>給<給誰>` | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① `[data-state="created"]` 看得見,`#share-url`(`<input readonly>`)的 `value` 符合 `^https://yang\.test/c/[A-Za-z0-9_-]{22}$` ② 網址最後的識別碼在 `cards` 找得到,它的 `from_name`、`to_name` 等於卡片名稱的從誰與給誰;記下卡片名稱對應這個識別碼 ③ 前一個動作恰好送出一次 `POST /api/cards`,回 201 | 001-US1-FE-01、001-US1-FE-03、001-US2-FE-02、001-US2-FE-45 |
| `"{訪客}" 看到剛送出的這張卡的分享連結` | • `訪客`:列舉(訪客) | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① `[data-state="created"]` 看得見,`#share-url` 的 `value` 符合 `^https://yang\.test/c/[A-Za-z0-9_-]{22}$` ② 網址最後的識別碼在 `cards` 找得到,它的 `to_name`、`from_name`、`blessing` 等於前一個動作代換後填入的給誰、從誰、祝福去除前後空白後的值(和後端一致,以 Python `str.strip()` 為準,含 U+3000 全形空白與 Tab) ③ 前一個動作恰好送出一次 `POST /api/cards`,回 201 | 001-US1-FE-30 |
| `"{訪客}" 看到做卡頁的模板選項:` | • `訪客`:列舉(訪客) | • `模板`(必填):列舉(模板),依畫面上的順序 | • 等待畫面上限 5000 毫秒 | 等到出現。① `#tpl-picker` 裡看得見的 `label.tpl-option` 恰好和表格一樣多,文字依序完全等於表格每一列的模板名稱;每個選項裡的 `input[name="templateId"]` 的值是列舉值的模板識別碼 | 001-US1-FE-31 |
| `"{訪客}" 沒有看到分享連結` | • `訪客`:列舉(訪客) | 不支援 | • 沒出現判定時間 1000 毫秒 | 確認沒有。① `[data-state="created"]` 與 `#share-url` 都看不見,做卡頁 `#maker` 仍看得見 ② `cards` 的筆數和前一個動作開始時記下的筆數相同 | 001-US1-FE-06、001-US1-FE-07、001-US1-FE-34、001-US1-FE-37 |
| `"{訪客}" 看到原因 "{原因}"` | • `訪客`:列舉(訪客)<br>• `原因`:字串,契約錯誤碼的 `message` 原文 | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① 恰好一個 `.notice-error` 看得見,文字完全等於原因 ③ 前一個動作送出的 `POST /api/cards` 的回應 `message` 也等於原因 | 001-US1-FE-04、001-US1-FE-08、001-US1-FE-32、001-US1-FE-35 |
| `"{訪客}" 看到 "{欄位}" 欄被標出有錯` | • `訪客`:列舉(訪客)<br>• `欄位`:列舉(欄位) | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① 列舉值對應的輸入欄 `aria-invalid` 為 `true`;`#toName`、`#blessing`、`#fromName` 裡另外兩欄的 `aria-invalid` 不是 `true`(沒有這個屬性也算) ③ 前一個動作的建卡回應 `field` 等於列舉值的 `field` | 001-US1-FE-05、001-US1-FE-33、001-US1-FE-36 |
| `"{訪客}" 看到 "{提示}"` | • `訪客`:列舉(訪客)<br>• `提示`:字串,畫面上的標題原文 | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① 這位訪客目前的頁面有一個看得見的 `h1`,文字完全等於提示(已被移除、已過期、找不到、活動已結束四種頁面的標題) | 001-US1-FE-09、001-US1-FE-18、001-US1-FE-42、001-US3-FE-17 |
| `"{訪客}" 沒有看到做卡的表單` | • `訪客`:列舉(訪客) | 不支援 | • 沒出現判定時間 1000 毫秒 | 確認沒有。① `#tpl-picker`、`#toName`、`#blessing`、`#fromName`、`#submit` 都不存在或看不見 | 001-US1-FE-10 |
| `"{訪客}" 看到模板 "{模板}" 的卡,寫著:` | • `訪客`:列舉(訪客)<br>• `模板`:列舉(模板) | • `給誰`(必填):收件人<br>• `從誰`(必填):寄件人<br>• `祝福`(必填):祝福文字 | • 等待畫面上限 5000 毫秒 | 等到出現。① 卡面 `#card` 看得見,它或它的上層帶模板列舉值的 `tpl-<templateId>` class;`[data-card-to]`、`[data-card-from]`、`[data-card-blessing]` 的文字分別完全等於給誰、從誰、祝福;紅包 `#hb` 已看不見 | 001-US1-FE-11、001-US1-FE-40、001-US1-FE-41 |
| `卡片下方寫著 "{提示}"` | • `提示`:字串 | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① 前一個動作紀錄的訪客目前的卡片頁,看得見的 `.safety-notice` 恰好一個,文字完全等於提示,位置在卡面 `#card` 下方(`boundingBox` 的上緣不高於卡面的下緣) | 001-US1-FE-12、001-US1-FE-13 |
| `"{訪客}" 看到這張卡的瀏覽數是 {次數}` | • `訪客`:列舉(訪客)<br>• `次數`:整數 | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① `#views` 看得見,文字等於次數 ② 這張卡的 `cards.views` 等於次數 ③ 前一個動作恰好送出一次 `POST /api/cards/<卡片識別碼>/views`,回應 `views` 等於次數 | 001-US1-FE-14、001-US1-FE-15、001-US1-FE-16、001-US1-FE-38 |
| `"{訪客}" 看到可以按的 "{按鈕}"` | • `訪客`:列舉(訪客)<br>• `按鈕`:字串,按鈕或連結的文字 | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① 目前的頁面恰好一個看得見、沒有停用、文字等於按鈕的 `a` 或 `button`;按鈕是「回一張」時它是 `a#reply`,`href` 解析後(只比路徑與查詢字串)是 `/?replyTo=<這張卡的識別碼>` | 001-US2-FE-29 |
| `"{訪客}" 看到做新卡的入口` | • `訪客`:列舉(訪客) | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① 目前的頁面有一個看得見、文字為「做一張新的」的連結,解析後的網址是 `/`(已被移除、已過期與找不到三種頁面) | 001-US1-FE-20、001-US1-FE-43、001-US3-FE-19 |
| `"{訪客}" 沒有看到 "{按鈕}"` | • `訪客`:列舉(訪客)<br>• `按鈕`:字串,按鈕或連結的文字 | 不支援 | • 沒出現判定時間 1000 毫秒 | 確認沒有。① 目前的頁面沒有看得見、文字等於按鈕的 `a` 或 `button`;按鈕是「回一張」時,`#reply` 也不存在或看不見 | 001-US3-FE-21、001-US2-FE-22 |
| `"{訪客}" 沒有看到下列卡片文字:` | • `訪客`:列舉(訪客) | • `文字`(必填):每列一段 | • 沒出現判定時間 1000 毫秒 | 確認沒有。① 目前頁面看得見的文字(`innerText`)與 `document.title` 都不含任何一列的文字 | 001-US3-FE-23、001-US1-FE-24 |
| `"{卡片名稱}" 的卡瀏覽數仍是 {次數},這次打開沒有記瀏覽` | • `卡片名稱`:字串<br>• `次數`:整數 | 不支援 | • 沒出現判定時間 1000 毫秒 | 確認沒有。③ 從前一個動作開始到這個 Then 的 1000 毫秒等完為止,這位訪客(前一個動作紀錄的訪客)沒有送出 `POST /api/cards/<卡片識別碼>/views` ② `cards.views` 等於次數 | 001-US1-FE-26、001-US1-FE-39、001-US3-FE-25 |
| `"{訪客}" 看到做卡頁已經填好給 "{給誰}"、從 "{從誰}"` | • `訪客`:列舉(訪客)<br>• `給誰`、`從誰`:字串 | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現。① 做卡頁 `#maker` 看得見,紅包袋上的 `#toName` 值等於給誰、卡面署名 `#fromName` 值等於從誰,`#blessing` 是空的;網址帶 `replyTo` 等於前一個動作那張卡的識別碼 | 001-US2-FE-27 |
| `"{訪客}" 送出的卡標明回覆 "{卡片名稱}" 的卡` | • `訪客`:列舉(訪客)<br>• `卡片名稱`:字串,原卡 | 不支援 | • 等待畫面上限 5000 毫秒 | 等到出現建卡成功。③ 前一個動作恰好送出一次 `POST /api/cards`,本文的 `replyToCardId` 等於原卡的識別碼,回 201 ② 回應的 `cardId` 在 `cards` 的 `reply_to_card_id` 等於原卡的識別碼 | 001-US2-FE-28、001-US2-FE-44 |
