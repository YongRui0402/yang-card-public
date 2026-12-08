# Gherkin 與 DSL 評審:specs/truth/features(001 補展開,commit c03b513)

- 日期:2026-12-08
- 範圍:只評 c03b513 新增的部分。
  - 後端 Example:001-US1-BE-27 ~ 001-US3-BE-43,分布在 specs/truth/features/backend/建卡.feature、下架.feature、瀏覽數.feature、卡片預覽.feature。
  - 前端 Example:001-US1-FE-30 ~ 001-US2-FE-45,分布在 specs/truth/features/frontend/做卡.feature、看卡.feature、回一張.feature。
  - 兩份 dsl.md 這次新增或改動的句型、共用定義「內容寫法」,以及測試接縫(`before_step` 代換、`路人.token`、前端的代換)。
  - 舊的部分已經在 `specs/plans/001-greeting-card/features/gherkin-and-dsl-評審.md` 評過,這次不重評。
- 追溯來源:沒有測試計畫。對照的是 `specs/plans/001-greeting-card/spec.md`、`specs/truth/contracts/card.openapi.yaml`、`specs/truth/data/card.dbml` 與 truth-changes.md。九份檔在 truth-changes.md 都登記成 dsl-refine 的整檔 ADD。
- 專案憲法:1 條,`constitution/dsl-refine/feature.md`〈後端端點的步驟可以直接寫 SpecFormula ISA 句型〉[must],沒有取代任何 Skill 規範。

> **評審期間 HEAD 有變動**:另一個 session 在 10:52 之後又提交了 228d396、39c7aa9、c128afa 三個 commit(實跑紅燈時發現問題後修的)。工作區也還有沒提交的 `app/domain/contact_info.py` 與一個 log 檔,那是對方的工作,本評審沒有碰。
> 本報告的判定以使用者指定的 c03b513 為準,另外在每一項標出 HEAD 的現況。
> 試寫 subagent 讀的是當下的工作區。後端那位讀到的 `下架.feature` 已經是 228d396 改過的版本(BE-42 寫 403),前端的 Feature File 與 dsl.md 在這之後都沒有再改。

## 判定

**⛔ 不能開始寫 Step Definition(以 c03b513 而言)**:必修 2 項、建議 11 項。有任何必修就不能開始。

擋住的兩項必修:

- **G1**:`下架.feature` 的 BE-42 預期「拿錯憑證回 401」,但契約 `takedownCard` 規定憑證不符要回 **403** `ADMIN_CREDENTIAL_INVALID`。照契約做對的系統,BE-42 一定紅燈。
  - HEAD 現況:**228d396 已修好**,BE-42 改成 403,dsl.md 也補了 `站長下架一張卡(403)回應` 句型。
- **G2**:`建卡.feature` 的 BE-29、BE-30 第 6 列「中獎請撥 2345 6789」預期要被擋。這跟 spec.md 的邊界情況一致(連續 8 位以上的數字就算電話),但契約(第 176 行「規則照 001-R6」)、techstack 與 research R6 規定電話要以 `0` 或 `+886` 開頭。照 Truth 契約做的系統會放行這一列,BE-29、BE-30 會紅燈。
  - HEAD 現況:39c7aa9 已經把產品碼照 spec.md 改了,而且 SC-006 的樣本仍是誤擋 0。但**契約描述、research R6、techstack 第 35 行仍寫 R6 舊的電話規則**,Truth 之間還是互相矛盾。這一項要等使用者拍板,見〈待使用者決定〉。

以 HEAD 而言:G1 已解;G2 只差同步 Truth 文件。其餘 11 項都是建議,換一種寫法也不會改變任何現有 Example 的通過與否,所以不擋。G2 的文件同步完成後,就可以繼續實作。

### 待使用者決定(使用者不在線上,照建議做法繼續評)

1. **G2 的電話規則以哪一份為準?**
   - 建議:以 spec.md 為準。spec.md 是需求,而且已經由使用者確認;產品碼在 39c7aa9 也已經照它改,實測沒有增加誤擋。
   - 做法:回 technical-research 修 R6 比對規則第 5 項,改成「連續 8 位以上的數字,中間可以夾空白或連字號」,並重跑驗收樣本。再回 api-plan 改契約第 176~177 行的描述,techstack 第 35 行跟著改。
   - 另一種選法:維持 R6,刪掉 BE-29、BE-30 第 6 列,並改寫 spec.md 的邊界情況。
2. 退回清單第 4 項(字數提示 `#counter` 要不要列進驗收)仍標「待使用者決定」。本評審不處理,只是提醒。

## 腳本檢查

`check_gherkin_dsl.py --features backend --features frontend` 共檢查步驟 706 句、句型 62 個;必修 0 項、建議 0 項,沒有解析失敗的檔。

| 標準 | 嚴重度 | 項數 |
|---|---|---|
| 解析 | 必修 | 0 |
| D1 | 必修 | 0 |
| D2 | 必修 | 0 |
| D3 | 必修 | 0 |
| D4 | 必修 | 0 |
| B3 | 建議 | 0 |
| B7 | 建議 | 0 |
| A7 | 建議 | 0 |

## 問題

| ID | 標準 | 嚴重度 | 位置 | 摘要 | 修法 |
|---|---|---|---|---|---|
| G1 | C5 | 必修 | specs/truth/features/backend/下架.feature:47-55(BE-42);backend/dsl.md:164 `站長下架一張卡(401)回應`、:15 介面來源 | 句型語意寫「憑證不對也是 401 `ADMIN_CREDENTIAL_INVALID`」,BE-42 也預期 401。但契約 `takedownCard` 的 401 只給「沒帶憑證」用,憑證不符是 403。照契約做對的系統在 BE-42 會失敗;E1 也抓不到,因為 401 是宣告過的狀態碼 | BE-42 的 Then 改成 `站長下架一張卡(403)回應`;dsl.md 新增 403 句型,401 句型拿掉「憑證不對」那段;介面來源補上 403(**HEAD 228d396 已照這樣改**) |
| G2 | 試寫(規格衝突) | 必修 | specs/truth/features/backend/建卡.feature:133(BE-29)、:164(BE-30)「祝福含夾空白的 8 位數字」 | spec.md:123 說連續 8 位以上的數字就是電話;契約 card.openapi.yaml:176、techstack:35、research R6 第 5 項只認 `0` 或 `+886` 開頭。照 Truth 契約做的系統會放行「中獎請撥 2345 6789」,BE-29 會建出一張卡、BE-30 會回 201 | 待使用者決定(見上)。建議照 spec.md 修 R6、契約描述與 techstack;不改 Feature File(HEAD 39c7aa9 已改產品碼,但文件還沒同步) |
| G3 | A2(措辭) | 建議 | specs/truth/features/backend/下架.feature:16、:36 | 兩條 Rule 標題都寫「沒有站長憑證的下架…」,底下卻新增了「拿錯的憑證」(BE-41、BE-42)。原子性沒問題,只是標題沒涵蓋新的資料,而 G1 修完之後兩者的回應碼也不一樣 | :16 改成「沒有站長憑證或憑證不對的下架,卡片必須維持原狀」;BE-42 另立 Rule「憑證不對的下架,必須回原因」,或把 :36 改成「沒有站長權限的下架,必須回原因」 |
| G4 | A4 | 建議 | backend/瀏覽數.feature:60(BE-38,和 :14 的 Outline 步驟相同);backend/建卡.feature:89(BE-28 和 BE-05)、:48(BE-27 和 BE-01);frontend/看卡.feature:104、:116(FE-40、FE-41) | 同一條 Rule 底下,換成佔位符之後步驟完全相同、只差資料的 Example,各自複製了一份 | BE-38 併進現有 Outline,另開一個帶 `@001-規格 @001-US1-BE-38 @001-FR-008` 的 Examples 區塊。FE-40、FE-41 合成一個 Outline、兩個 Examples 區塊(tag 不同)。BE-28 與 BE-05、BE-27 與 BE-01 也可以比照合併 |
| G5 | A3 | 建議 | specs/truth/features/frontend/看卡.feature:80 FE-38「阿嬤重新整理後第三次拆開小明的卡」 | 標題寫「重新整理」,但步驟是用「已打開」或「已拆開」每次開一個**新分頁**。用 sessionStorage 去重的錯誤系統,在新分頁照樣加 1,FE-38 會通過;spec.md 邊界情況要抓的「重新整理後再拆」沒有被驗到 | 二選一:(a) 新增 Given `"{訪客}" 重新整理目前的頁面`(`page.reload()`,等到 `#hb`),改成「拆開→重新整理→拆開」;(b) 標題改成「阿嬤第三次打開並拆開小明的卡」,承認驗的是新分頁 |
| G6 | A6 | 建議 | specs/truth/features/backend/卡片預覽.feature:28(BE-40) | Given 直接寫進的 fromName `<i>小明</i>&amp;` 是 14 個字,超過 FR-004 與 card.dbml `from_name` 的 12 字上限,經由 API 建不出這種狀態。後端試寫者也提出同一點(B14) | 改成 12 字以內、仍然有標籤與實體的值,例如 `<i>明</i>&lt;`(12 字)或 `<i>明&amp;`(9 字);預期標題跟著改 |
| G7 | C5 | 建議 | specs/truth/features/frontend/dsl.md:99 動作紀錄、:177 `看到剛送出的這張卡的分享連結` | ② 要比對「前一個動作代換後填入的值(去除前後空白)」,但動作紀錄的欄位裡沒有填入的值,也沒定義「前後空白」包含哪些字元。另外 When 沒有讀回輸入欄的值;若實作加了 `maxlength`,`fill` 會被截斷,FE-30、FE-35 失敗時看不出原因 | 動作紀錄加一欄:代換後要填的三個字串,以及 `fill` 後讀回的 `value`;「去除前後空白」寫明和後端一致(例如 Python `str.strip()`,含 U+3000) |
| G8 | C3 | 建議 | specs/truth/features/frontend/dsl.md:90 共用定義「內容寫法」、:78 測試接縫 | 共用定義說「Data Table 與 Examples 的格子」都適用;測試接縫卻說只有 `用模板…做一張卡:` 會代換。後端則是 `before_step` 代換所有表格。同一個詞,前後端的範圍不一樣,前端兩處也互相矛盾(這次的 Example 沒有用到,所以不影響結果) | 前端改成和後端一樣,在 `before_step` 代換所有 Data Table;或者在共用定義寫明「只適用於 `用模板…做一張卡:` 的表格」 |
| G9 | C4 | 建議 | specs/truth/features/frontend/dsl.md:154 `"{訪客}" 已把做卡頁的 "{欄位}" 改成 "{值}"` | 預設參數寫「無」,但共用定義「前置失敗」規定 Given 的 ① 要「等到出現」,上限用句型自己的等待畫面上限。這一句沒有上限可用;試寫者被迫借用 5000 毫秒 | 預設參數補「等待畫面上限 5000 毫秒」 |
| G10 | C5 | 建議 | specs/truth/features/frontend/dsl.md:116 E4 | 括號裡寫「這次的資料不含 HTML」,但這次新增的 FE-40 正好是 HTML 與 `<script>`。檢查方法本身仍然正確(子節點都要是文字節點),只是說明已經過時,讀的人會以為 E4 不涵蓋 FE-40 | 刪掉這句括號,改成「FE-40 的祝福含 HTML 與腳本樣式;正確的系統三個欄位的子節點仍只有文字節點」 |
| G11 | C5、C9 | 建議 | specs/truth/features/backend/dsl.md:97 ISA 表格、:100 內容寫法、:83-84 測試接縫 | 這幾點都沒寫:①代換後的空字串與只有空白的值,ISA 會照原樣送出,還是省略或 strip;②資料準備遇到空字串格子會跳過,改用欄位預設值;③「一個字×N」和〔…〕記號混用時誰先換;④`路人.token` 怎麼寫進 SpecFormula 變數、怎麼不經由 `config` 確認它和站長憑證不同;⑤每個情境換 `ADMIN_TOKEN` 的機制;⑥SpecFormula 的 runner 在 before 系列 hook 先跑自己的、再跑專案的。試寫者為這些做了 B1~B7 的假設 | 照本評審在 SpecFormula `479b12a1` 原始碼查到的行為寫進 dsl.md:API 呼叫會照原樣送 `""` 與空白字串(`api_call._coerce_body_value` 只在判斷型別時 strip);資料準備會跳過 `""`(`entity_setup.setup`);hook 是 SpecFormula 先、專案後(`SpecFormulaRunner._wrap_hook`)。另外寫明代換順序,以及 `路人.token` 是讀變數 `站長.token` 來比對 |
| G12 | C3 | 建議 | specs/truth/features/backend/dsl.md:99 共用定義「訪客的來源位址」、:123 列舉值「訪客」 | 共用定義說位址「對照見列舉值『訪客』」,但列舉只有阿明(.3)。這次的 Example 又多用了 .4、.5、.66,其中 .5 和 .66 在前端分別是阿公與冒充者,在後端卻是阿嬤、阿明這類送卡人 | 後端列舉補齊用到的位址,或把共用定義改成「ISA 表格直接寫 203.0.113.0/24 的任意位址,不對照列舉」 |
| G13 | C2 | 建議 | specs/truth/features/backend/dsl.md:100、frontend/dsl.md:90「一個字×正整數」 | 「一個字」以字素為準,但沒指定切字素的依據(Unicode 哪一版的 UAX #29、用哪個函式庫)。這次的 `👨‍👩‍👧` 不論用哪種實作都算 1 個字,所以不影響結果 | 寫明「以 Unicode UAX #29 擴充字素叢集為準(Python `regex` 的 `\X`)」 |

## 既有違反

| 條文或標準 | 檔案 | 位置 |
|---|---|---|
| 無 | 無 | 無 |

九份檔在 truth-changes.md 都登記成 dsl-refine 的整檔 ADD,所以依規範沒有既有違反。

但使用者限定只評這次新增的部分,所以試寫者對**舊句型**提出的假設,本報告不判成問題,只列出來給下一輪參考:

- 前端 F4:`[data-hb-to]`、`[data-card-to]`、`[data-card-from]` 是否只放名字。契約 `getCardPage` 的描述寫「給 <收件人>」「— <寄件人名字>」,可能互相衝突;牽涉到舊的 FE-11,也牽涉到新的 FE-38、40、41。
- 前端 F2、F5~F10、F16~F23:舊句型的等待、序號、網址比法、E1 的對法、子行程的工作目錄等。另外 `#maker` 沒有列進介面來源。
- 後端 B8~B12:回應紀錄的結構、`context.sf.http` 與 `context.sf.db` 的介面、節日資料怎麼寫回、`<title>` 的空白。

HEAD 上 `/bdd` 已經實跑(後端 78、前端 73、總驗收 5 個 Scenario 都是綠燈),這些點在現行實作裡已經各自有了答案。

## 落地試寫

- 試寫的句型:
  - 後端:
    - `before_step` 內容寫法代換
    - `路人.token` 接縫
    - `(UID="$路人.token") 站長下架一張卡, call table:`、`(UID="$站長.token") 站長下架一張卡, call table:`
    - `(No Actor) 建立一張賀卡, call table:`
    - `建立一張賀卡(400)回應, with table:`
    - `站長下架一張卡(401)回應, with table:`、`站長下架一張卡(404)回應, with table:`(試寫者另外補了 403)
    - `建卡紀錄仍是 {張數} 筆`
    - `準備一個賀卡, with table:`、`應該存在一個賀卡, with table:`
    - `社群平台抓取卡片 "{卡片識別碼}" 的分享連結`、`預覽標題是 "{標題}"`
    - 情境結束檢查 E1~E3
  - 前端:
    - Given:`已把做卡頁的 "{欄位}" 改成 "{值}"`、`已從…按了 "回一張"`、`已拆開…的紅包`、`已打開…的卡`、`有一張用模板…做的卡:`
    - When:`用模板…做一張卡:`(含代換)、`選模板…,寫祝福…送出`、`打開卡片識別碼…的分享連結`、`打開做卡頁`、`拆開紅包`
    - Then:`看到剛送出的這張卡的分享連結`、`看到做卡頁的模板選項:`、`看到…這張卡的分享連結`、`沒有看到分享連結`、`看到原因`、`看到…欄被標出有錯`、`看到 "{提示}"`、`看到做新卡的入口`、`看到模板…的卡,寫著:`、`看到這張卡的瀏覽數是`、`瀏覽數仍是…,這次打開沒有記瀏覽`、`送出的卡標明回覆…的卡`
    - 情境結束檢查 E1、E4
- 整段試寫的 Example:
  - 後端:
    - 建卡.feature BE-32 Outline(6 列實際送出的 JSON)、BE-35 Outline(代換後的字素數)、BE-28「阿嬤從回一張把署名改成外婆再回卡給小明」
    - 卡片預覽.feature BE-40
    - 下架.feature BE-41、BE-42、BE-43
  - 前端:
    - 看卡.feature FE-38「阿嬤重新整理後第三次拆開小明的卡」、FE-40、FE-42
    - 回一張.feature FE-44、FE-45
    - 做卡.feature FE-35 Outline、FE-30 Outline
- 試寫的程式:
  - `/tmp/claude-session/q3/review/trial-backend/`
  - `/tmp/claude-session/q3/review/trial-frontend/`
  - 試寫指示:`/tmp/claude-session/q3/review/試寫指示-backend.md`、`/tmp/claude-session/q3/review/試寫指示-frontend.md`
  - 和上一輪評審一樣,允許試寫者讀 dsl.md 指名為正式來源的契約與 card.dbml

| # | 句型 | 被迫的假設 | 會受影響的 Example | 判成的問題 |
|---|---|---|---|---|
| B1 | 全部 hook | runner 包裝專案 hook,before 系列 SpecFormula 先跑;`context.sf` 在 before_all 就可以用 | 無(本評審查了 SpecFormula `479b12a1` 的 `SpecFormulaRunner._wrap_hook`,確實是 SpecFormula 先、專案後) | G11 建議 |
| B2 | `路人.token` 接縫 | `context.sf.variables` 是 dict,鍵是 `路人.token` | 無 | G11 建議 |
| B3 | `路人.token` 接縫 | 讀變數 `站長.token` 來比對,保證兩者不同 | 無 | G11 建議 |
| B4 | `(UID="$站長.token") 站長下架一張卡` | 每個情境換 `ADMIN_TOKEN` 由 bridge 或 app 工廠負責 | 無(兩種合理做法都能讓 BE-26、BE-43 通過) | G11 建議 |
| B5 | `before_step` 代換 | ISA 在步驟執行時才讀 `context.table` | 無(已查證:Behave 1.3 `Step.run` 先跑 before_step,才設 `context.table`;SpecFormula `payload_view` 讀的是 `context.table`) | — |
| B6 | `(No Actor) 建立一張賀卡`(BE-32) | 空字串與只有空白的值照原樣送出 | 無(已查證 `api_call._coerce_body_value` 照原樣送出;這是 SpecFormula 的行為,不是寫 Step Definition 的人能選的) | G11 建議(把行為寫進 dsl.md) |
| B7 | 內容寫法 | 「×N」先判斷,不支援和〔…〕混用;正整數不收前導 0 | 無(本範圍沒有混用) | G11 建議 |
| B8~B12 | 回應紀錄、`sf.http`、`sf.db`、節日寫回、`<title>` 空白 | (舊介面,略) | 無 | 範圍外(見〈既有違反〉的說明) |
| B13 | 建卡的位址 | 照表格字面送;E3 從紀錄收集位址 | 無 | G12 建議 |
| B14 | `準備一個賀卡`(BE-40) | DDL 沒有長度 CHECK,14 字照樣寫得進去 | 無(通過與否不變,只是前置是 API 建不出來的狀態) | G6 建議 |
| F1 | `已把做卡頁的…改成…` | ① 的等待上限借用 5000 毫秒 | 無(FE-44、FE-45 的輸入欄在前一個 Given 已經等到看得見) | G9 建議 |
| F11 | `用模板…做一張卡:` | 用 `regex` 的 `\X` 切字素 | 無(`好`、`😀`、`👨‍👩‍👧` 在各種實作都算 1 個字素) | G13 建議 |
| F12 | `有一張用模板…做的卡:`、`看到模板…的卡,寫著:` | 這兩句的表格不做代換 | 無(這次的 Example 沒用到記號) | G8 建議 |
| F13 | `看到剛送出的這張卡的分享連結` | 動作紀錄多加一欄 `filled` | 無(改從請求紀錄的本文取,結果一樣) | G7 建議 |
| F14 | `看到剛送出的這張卡的分享連結` | 「去除前後空白」用 `str.strip()` | 無(FE-30 的資料沒有前後空白) | G7 建議 |
| F15 | `用模板…做一張卡:` | When 不檢查填入後的值 | 無(原型是 `novalidate`、沒有 `maxlength`;有 `maxlength` 的系統本來就違反 FR-004,讓它失敗是對的,只是失敗訊息看不出原因) | G7 建議 |
| F2~F10、F16~F23 | 舊句型 | (略) | — | 範圍外(見〈既有違反〉的說明) |
| — | 試寫者額外指出 | FE-38 標題寫「重新整理」,做法卻是開新分頁 | FE-38:用 sessionStorage 去重的錯誤系統也會通過 | G5 建議 |

另外,本評審自己核對了下面幾點,都沒有問題:

- 新 Example 的錯誤碼與 `message` 都等於契約的 `x-messages`。
- 5 個 22 字元的卡片識別碼都符合 `CardId`。
- BE-27、BE-38 的「失效時間當下仍可用」和 Truth 的 `now > expires_at` 一致。
- BE-29、BE-30 第 1~5 列與 BE-31 的資料,照 R6 與 spec.md 判出的結果一致。
- 原型 `index.html` 是 `novalidate`、沒有 `maxlength`,前端 FE-32~37 的 ③(要送出 `POST /api/cards`)和原型一致。
- BE-40 的 `<i>…` 格子在 SpecFormula `479b12a1` 不會被當成 `<欄位` 擷取:只有欄名以 `>` 開頭時才會檢查值。

## 沒有發現問題的標準

解析、D1、D2、D3、D4、B3、B7、A7、A1、A5、B1(依憲法)、B2、B4、B5、B6、C1、C6、C7、C8、憲法〈後端端點的步驟可以直接寫 SpecFormula ISA 句型〉

## 處理結果(2026-12-08)

| 編號 | 處理 |
|---|---|
| G1 | 已修(228d396):BE-42 改 403,dsl.md 新增 `(403)回應` 句型 |
| G2 | 以 spec.md 為準:產品碼已改(39c7aa9);research R6 第 5 項與第 3 點、契約 createCard 描述同步改成「連續 8 位以上的數字」。techstack 第 35 行只引用 R6,不用改。待使用者確認 |
| G3 | 已修:兩條 Rule 改成「沒有站長憑證或憑證不對的下架…」 |
| G4 | 不改:合併成 Outline 只是減少重複,不影響驗證的內容 |
| G5 | 採 (a):新增 Given `"{訪客}" 已重新整理目前的頁面`,FE-38 改成「拆開兩次→重新整理→拆開」。對照組:同一分頁用 sessionStorage 去重時 FE-38 轉紅 |
| G6 | 已修:fromName 改成 `<i>明</i>&lt;`(12 字) |
| G7 | 已修:動作紀錄加上代換後要填的三個字串;「去除前後空白」寫明以 Python `str.strip()` 為準 |
| G8 | 已修:前端「內容寫法」寫明只用在 `用模板…做一張卡:` 的表格 |
| G9 | 已修:預設參數補上等待畫面上限 5000 毫秒 |
| G10 | 已修:E4 的說明改成涵蓋 FE-40 |
| G11 | 不改:SpecFormula 的內部行為寫進 dsl.md 會綁住套件版本;這次的 Example 不受影響 |
| G12 | 已修:共用定義改成 ISA 表格直接寫位址、不同位址代表不同來源,列舉只列要對照雜湊的阿明 |
| G13 | 已修:兩份 dsl.md 寫明以 UAX #29 擴充字素叢集(`regex` 的 `\X`)為準 |
