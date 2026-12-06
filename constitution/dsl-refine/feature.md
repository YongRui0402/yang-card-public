# Rule 1 [must] - 後端端點的步驟可以直接寫 SpecFormula ISA 句型
- `specs/truth/features/backend/` 的 Feature File,有 ISA 原生句型可用的步驟(時間控制、資料準備、API 呼叫、回應驗證、資料庫驗證)直接寫 SpecFormula ISA 的指令格式,不另包成業務句子
- 這些步驟裡只容許下列技術字眼:ISA 指令格式本身(`(No Actor)`、`(UID="$變數")`、`<summary>(NNN)回應`、`call table`、`with table`、`現在時間為`、`準備一個…`、`應該存在一個…`、`應該不存在一個…`)、HTTP 狀態碼、`specs/truth/contracts/` 契約裡的欄位名與錯誤碼、`H:`、`P:`、`Q:`、`B:` 欄位前綴、SpecFormula 限制式(`&matches()`、`&isNull()`、`&isNotNull()` 等)與 `>變數`、`<欄位` 擷取;API 呼叫與回應驗證的 summary 照契約的 operation summary 原文
- 密碼、token 這類機密在步驟與表格裡一律以 `$變數` 引用(例如 `(UID="$站長.token")`),不寫原值
- 沒有 ISA 原生句型、要手寫 Step Definition 的步驟,以及前端與其他端點的 Feature File,仍只用業務語言
- 為什麼:研究 001-R2 與 techstack 定了後端用 SpecFormula ISA 原生句型,目的是讓後端情境不寫 Step Definition、直接依契約與 DDL 執行;把它們包成業務句子,就得為每一句另寫 Step Definition,ISA 的好處就沒了。PM 讀業務流程改看總驗收與前端的 Feature File

## good example
- 後端建卡**直接寫 ISA 指令**,狀態碼、契約欄位與錯誤碼只出現在 ISA 的格式與表格裡;站長憑證**以變數引用**
```gherkin
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing | turnstileToken        |
        | 203.0.113.3        | three-yang | 二舅   | 阿明     | 新年快樂 | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(429)回應, with table:
        | code                    | message              |
        | RATE_LIMITED_PER_MINUTE | 建卡太頻繁,請稍後再試 |
      When (UID="$站長.token") 站長下架一張卡, call table:
```

## bad example
- 同一個情境,**手寫的句子也寫進技術字眼**,站長憑證**寫成原值**;手寫句子沒有 ISA 可依循,PM 讀不懂,憑證也進了 repo
```gherkin
      Then 社群平台抓到的回應 200,og:title 為 "小明給阿嬤的羊年賀卡"
      When (UID="Zx9…實際的站長 token…") 站長下架一張卡, call table:
```
