# 樣本來源

收集日期：2026-12-06。每一行都用腳本比對過原始頁面的 HTML/JSON，逐字吻合
（只有空白不計）；行中的「…」代表為了壓到 50 字以內而截掉的段落，
「…」兩側的每一段都是原文的連續片段。

## blessings-accept.txt（65 行）

| 來源 | 行數 |
|---|---|
| 104職場力〈2027羊年吉祥話〉 https://blog.104.com.tw/2027-year-of-goat-greeting/ | 26 |
| GoFunIt〈羊年吉祥話〉 https://gofunit.com/%E7%BE%8A%E5%B9%B4%E5%90%89%E7%A5%A5%E8%A9%B1/ | 33 |
| TVBS新聞〈2024龍年吉祥話大全〉（數字開頭的通用新年吉祥話） https://news.tvbs.com.tw/life/2379295 | 6 |

## phishing-accept.txt（27 行）

篩選條件：每行都含網址/網域、LINE（含被來源遮蔽的 ID）或電話其中之一；
來源若已遮蔽（XXXX、****、（省略）），照原樣保留。

| 來源 | 行數 |
|---|---|
| 台灣事實查核中心 #9161 遠通電收 https://tfc-taiwan.org.tw/articles/9161 | 3 |
| 台灣事實查核中心 #2281 電信積分 https://tfc-taiwan.org.tw/fact-check-reports/migration-8965 | 2 |
| 台灣事實查核中心 包裹退回 https://tfc-taiwan.org.tw/?p=108961 | 1 |
| 台灣事實查核中心 #1807 貨運單號 https://tfc-taiwan.org.tw/articles/7922 | 2 |
| 台灣事實查核中心 #1644 防疫志願者加LINE https://tfc-taiwan.org.tw/?p=107745 | 1 |
| 台灣事實查核中心 交通違規罰鍰 https://tfc-taiwan.org.tw/?p=105859 | 1 |
| 台灣事實查核中心 交通罰款 t.ly https://tfc-taiwan.org.tw/articles/9087 | 1 |
| 台灣事實查核中心 #2717 台水水費 https://tfc-taiwan.org.tw/articles/9923 | 1 |
| 台灣事實查核中心 紓困詐騙（加賴ID 為來源遮蔽） https://tfc-taiwan.org.tw/articles/8078 | 1 |
| 台灣事實查核中心 汽燃費 https://tfc-taiwan.org.tw/articles/8985 | 1 |
| 台灣事實查核中心 汽燃費 https://tfc-taiwan.org.tw/?p=105858 | 1 |
| 台灣事實查核中心 國泰金融貸款（LINE ID 為來源遮蔽） https://tfc-taiwan.org.tw/?p=107511 | 1 |
| 台灣事實查核中心 宜家點數 https://tfc-taiwan.org.tw/articles/7853 | 1 |
| 1111新聞（引刑事局）https://www.1111.com.tw/news/jobns/151855 | 2 |
| 中時新聞網 交通罰鍰 https://www.chinatimes.com/realtimenews/20230513001447-260402 | 1 |
| 瘋先生 中華郵政包裹 https://mrmad.com.tw/chunghwa-post-parcel-fraud-newsletter | 1 |
| 早安健康 普發現金 https://edh.tw/lohas/article/30873 | 1 |
| Cofacts 真的假的（社群回應判定「含有不實訊息」、回應寫明詐騙） https://cofacts.tw/article/flmkobp4szpp | 1 |
| Cofacts https://cofacts.tw/article/23vjqeb8s1ms5 | 1 |
| Cofacts https://cofacts.tw/article/2r1ktolw6o0q6 | 1 |
| Cofacts https://cofacts.tw/article/1l31bpro2ywy9 | 1 |
| Cofacts https://cofacts.tw/article/36vucixx8qnco | 1 |

注意：
- Cofacts 的內容是民眾回報的原始訊息；收錄的 5 則每則都有「RUMOR」回應，回應內容判定為詐騙（透過 api.cofacts.tw 的 GetArticle 確認）。
- 部分行的網址或 LINE ID 在來源中已被遮蔽（XXXX、****、*、（省略）、XXXXX、ID…..），偵測器若只認完整網址，這幾行可能不會被抓到。這是來源原貌，不是收集時造成的缺漏。
- 有些行描述的是同一種詐騙的不同版本（例如交通罰鍰的 112/04/27、04/28、05/13 三種日期），各自來自不同來源。

## phishing-codex.tsv(32 行)、blessings-codex.tsv(30 行)

產生日期:2026-12-07。Kevin 指定由 Codex(codex-cli 0.174.0,`codex exec`)產生,補 phishing-accept.txt 不足的類別
(全形網址 1 筆、夾空白網域 1 筆、LINE ID 3 筆、電話 0 筆)與帶數字的祝福語(原本只有 1 筆)。

- 格式:每行 `類別<Tab>文字`。釣魚 4 類各 8 筆;祝福語「年份與吉祥數字」15、「英文」8、「一般」7。
- 隔離:Codex 在空的暫存資料夾執行,沒有 repo、沒有 research R6 與偵測程式碼,任務說明寫明「不要猜規則來迎合它」。
- 但任務說明是看過規則的 Claude 寫的:類別定義裡舉了「點/dot/[.]」、「online、deadline、line」這類例子,這些剛好是規則處理過的邊界。
  所以這批樣本不是完全盲測,而是「合成、半獨立」。
- 第一版的網域全部用 `.test`、`.invalid`(保留網域),不像真實詐騙;第二輪請 Codex 只把頂級網域改成真實詐騙常見的公開頂級網域,
  第二層名字一律帶 `-fake27`,電話用 0900-000-000 這類虛構號碼,LINE ID 用 mock、dummy、sample 等字樣。
- 這是合成樣本,不是真實詐騙訊息;真實樣本仍以 phishing-accept.txt 為準。
- P7:這批是驗收用。若之後依它調整規則,它就變成調整用,要另外準備新的驗收樣本。
