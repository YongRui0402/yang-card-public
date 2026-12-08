Feature: 建立賀卡
  訪客不需登入,以模板、給誰、從誰與祝福呼叫建卡 API;成功時拿到這張卡的分享連結,卡片存進資料庫,從「回一張」建的卡記下它回覆的原卡。
  給誰、從誰或祝福沒填或超過字數上限、卡片文字含網址或聯絡方式、同一來源一分鐘內建太多張、節日的卡片失效時間已過時,卡片不建立,回應說明原因與出錯的欄位。

  Background:
    Given 節日 "羊年" 的卡片失效時間是台灣時間 "2027-03-31 23:59",模板有:
      | 模板       |
      | 羊咩咩拜年 |
      | 金羊納福   |
      | 三羊開泰   |

  Rule: 建卡成功時,必須回這張卡的分享連結

    @001-旅程1 @001-US1-BE-01 @001-FR-002
    Example: 小明用羊咩咩拜年做卡給阿嬤
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing                 | turnstileToken        |
        | 203.0.113.1        | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(201)回應, with table:
        | cardId                             | shareUrl                                       | H:Location                                     |
        | &matches(^[A-Za-z0-9_-]{22}$)      | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$)  | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$)  |

    @001-旅程1 @001-US2-BE-02 @001-FR-002
    Example: 阿嬤從回一張回卡給小明
      Given 現在時間為 "2027-01-20T10:05:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName | blessing                 | views | removed | createdAt                 |
        | xiaoming-to-grandma-01 | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | 1     | 0       | 2027-01-20T10:00:00+08:00 |
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId  | toName | fromName | blessing     | turnstileToken        | replyToCardId          |
        | 203.0.113.2        | golden-yang | 小明   | 阿嬤     | 你也羊年快樂 | XXXX.DUMMY.TOKEN.XXXX | xiaoming-to-grandma-01 |
      Then 建立一張賀卡(201)回應, with table:
        | cardId                             | shareUrl                                       | H:Location                                     |
        | &matches(^[A-Za-z0-9_-]{22}$)      | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$)  | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$)  |

    @001-旅程3 @001-US1-BE-03 @001-NFR-006
    Example: 阿明一分鐘前做了 5 張,過了一分鐘再做成功
      Given "阿明" 在台灣時間 "2027-01-22T19:59:30+08:00" 已經建了 5 張卡
      And 現在時間為 "2027-01-22T20:01:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing          | turnstileToken        |
        | 203.0.113.3        | three-yang | 二舅   | 阿明     | 新年快樂,羊羊得意 | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(201)回應, with table:
        | cardId                             | shareUrl                                       | H:Location                                     |
        | &matches(^[A-Za-z0-9_-]{22}$)      | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$)  | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$)  |

    @001-規格 @001-US1-BE-27 @001-FR-009
    Example: 小華在羊年卡片失效時間的當下做卡給阿公
      Given 現在時間為 "2027-03-31T23:59:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing     | turnstileToken        |
        | 203.0.113.4        | three-yang | 阿公   | 小華     | 阿公身體健康 | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(201)回應, with table:
        | cardId                             | shareUrl                                       | H:Location                                     |
        | &matches(^[A-Za-z0-9_-]{22}$)      | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$)  | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$)  |

  Rule: 建卡成功時,必須存下送出的模板與文字

    @001-旅程1 @001-US1-BE-04 @001-FR-002
    Example: 小明用羊咩咩拜年做卡給阿嬤
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing                 | turnstileToken        |
        | 203.0.113.1        | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | XXXX.DUMMY.TOKEN.XXXX |
      Then 應該存在一個賀卡, with table:
        | templateId | toName | fromName | blessing                 | views | removed | replyToCardId | createdAt                 |
        | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | 0     | 0       | &isNull()     | 2027-01-20T10:00:00+08:00 |

  Rule: 從回一張建的卡,必須記下它回覆的原卡

    @001-旅程1 @001-US2-BE-05 @001-FR-012
    Example: 阿嬤從回一張回卡給小明
      Given 現在時間為 "2027-01-20T10:05:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName | blessing                 | views | removed | createdAt                 |
        | xiaoming-to-grandma-01 | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | 1     | 0       | 2027-01-20T10:00:00+08:00 |
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId  | toName | fromName | blessing     | turnstileToken        | replyToCardId          |
        | 203.0.113.2        | golden-yang | 小明   | 阿嬤     | 你也羊年快樂 | XXXX.DUMMY.TOKEN.XXXX | xiaoming-to-grandma-01 |
      Then 建立一張賀卡(201)回應, with table:
        | replyToCardId          |
        | xiaoming-to-grandma-01 |
      And 應該存在一個賀卡, with table:
        | templateId  | toName | fromName | blessing     | replyToCardId          |
        | golden-yang | 小明   | 阿嬤     | 你也羊年快樂 | xiaoming-to-grandma-01 |
      And 卡片 "xiaoming-to-grandma-01" 的回卡數是 1

    @001-規格 @001-US2-BE-28 @001-FR-012
    Example: 阿嬤從回一張把署名改成外婆再回卡給小明
      Given 現在時間為 "2027-01-20T10:05:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName | blessing                 | views | removed | createdAt                 |
        | xiaoming-to-grandma-01 | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | 1     | 0       | 2027-01-20T10:00:00+08:00 |
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId  | toName | fromName | blessing     | turnstileToken        | replyToCardId          |
        | 203.0.113.2        | golden-yang | 小明   | 外婆     | 你也羊年快樂 | XXXX.DUMMY.TOKEN.XXXX | xiaoming-to-grandma-01 |
      Then 建立一張賀卡(201)回應, with table:
        | replyToCardId          |
        | xiaoming-to-grandma-01 |
      And 應該存在一個賀卡, with table:
        | templateId  | toName | fromName | blessing     | replyToCardId          |
        | golden-yang | 小明   | 外婆     | 你也羊年快樂 | xiaoming-to-grandma-01 |
      And 卡片 "xiaoming-to-grandma-01" 的回卡數是 1

  Rule: 卡片文字含網址或聯絡方式時,卡片必須不被建立

    @001-旅程2 @001-US1-BE-06 @001-FR-014
    Example: 冒充郵局在祝福裡塞全形網址
      Given 現在時間為 "2027-01-21T09:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName     | fromName | blessing                              | turnstileToken        |
        | 203.0.113.66       | three-yang | 親愛的用戶 | 郵局     | 包裹異常請至 ｐｏｓｔ－ｔｗ．ｃｏｍ 處理 | XXXX.DUMMY.TOKEN.XXXX |
      Then 應該不存在一個賀卡, with table:
        | toName     | fromName |
        | 親愛的用戶 | 郵局     |

    @001-規格 @001-US1-BE-29 @001-FR-014
    Scenario Outline: <情況>
      Given 現在時間為 "2027-01-21T09:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing | turnstileToken        |
        | 203.0.113.66       | three-yang | <給誰> | <從誰>   | <祝福>   | XXXX.DUMMY.TOKEN.XXXX |
      Then 建卡紀錄仍是 0 筆

      Examples:
        | 情況                     | 給誰         | 從誰           | 祝福                             |
        | 祝福含半形網址           | 阿嬤         | 小明           | 紅包在這裡 https://bit.ly/yang27 |
        | 祝福的網域夾空白與符號   | 阿嬤         | 小明           | 包裹異常請至 abc . com 處理      |
        | 從誰是全形網域           | 阿嬤         | ｌｉｎｅ．ｍｅ | 新年快樂                         |
        | 祝福含 LINE ID           | 阿嬤         | 小明           | 有事加我 LINE ID:yang2027        |
        | 給誰是夾連字號的電話     | 0912-345-678 | 小明           | 新年快樂                         |
        | 祝福含夾空白的 8 位數字  | 阿嬤         | 小明           | 中獎請撥 2345 6789               |

  Rule: 卡片文字含網址或聯絡方式時,必須回原因與出錯的欄位

    @001-旅程2 @001-US1-BE-07 @001-FR-014
    Example: 冒充郵局在祝福裡塞全形網址
      Given 現在時間為 "2027-01-21T09:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName     | fromName | blessing                              | turnstileToken        |
        | 203.0.113.66       | three-yang | 親愛的用戶 | 郵局     | 包裹異常請至 ｐｏｓｔ－ｔｗ．ｃｏｍ 處理 | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(400)回應, with table:
        | code                     | message                      | field    |
        | CONTACT_INFO_NOT_ALLOWED | 卡片文字不能含網址或聯絡方式 | blessing |

    @001-規格 @001-US1-BE-30 @001-FR-014
    Scenario Outline: <情況>
      Given 現在時間為 "2027-01-21T09:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing | turnstileToken        |
        | 203.0.113.66       | three-yang | <給誰> | <從誰>   | <祝福>   | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(400)回應, with table:
        | code                     | message                      | field  |
        | CONTACT_INFO_NOT_ALLOWED | 卡片文字不能含網址或聯絡方式 | <欄位> |

      Examples:
        | 情況                     | 給誰         | 從誰           | 祝福                             | 欄位     |
        | 祝福含半形網址           | 阿嬤         | 小明           | 紅包在這裡 https://bit.ly/yang27 | blessing |
        | 祝福的網域夾空白與符號   | 阿嬤         | 小明           | 包裹異常請至 abc . com 處理      | blessing |
        | 從誰是全形網域           | 阿嬤         | ｌｉｎｅ．ｍｅ | 新年快樂                         | fromName |
        | 祝福含 LINE ID           | 阿嬤         | 小明           | 有事加我 LINE ID:yang2027        | blessing |
        | 給誰是夾連字號的電話     | 0912-345-678 | 小明           | 新年快樂                         | toName   |
        | 祝福含夾空白的 8 位數字  | 阿嬤         | 小明           | 中獎請撥 2345 6789               | blessing |

  Rule: 不含網址或聯絡方式的文字,卡片必須建立

    @001-規格 @001-US1-BE-31 @001-FR-014
    Scenario Outline: <情況>
      Given 現在時間為 "2027-01-21T09:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName   | fromName | blessing | turnstileToken        |
        | 203.0.113.5        | three-yang | <給誰>   | <從誰>   | <祝福>   | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(201)回應, with table:
        | cardId                        | shareUrl                                      |
        | &matches(^[A-Za-z0-9_-]{22}$) | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$) |

      Examples:
        | 情況                 | 給誰     | 從誰   | 祝福              |
        | 祝福含年份           | 阿嬤     | 小明   | 2027 羊年行大運   |
        | 祝福含吉祥數字       | 阿嬤     | 小明   | 祝你 8888 發發發  |
        | 祝福含 7 位數字      | 阿嬤     | 小明   | 幸運號碼 1234567  |
        | 從誰是官方機關名稱   | 全體市民 | 國稅局 | 新年快樂          |

  Rule: 同一來源一分鐘內已建 5 張時,第 6 張必須不被建立

    @001-旅程3 @001-US1-BE-08 @001-NFR-006
    Example: 阿明一分鐘內做第 6 張
      Given "阿明" 在台灣時間 "2027-01-22T19:59:30+08:00" 已經建了 5 張卡
      And 現在時間為 "2027-01-22T20:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing          | turnstileToken        |
        | 203.0.113.3        | three-yang | 二舅   | 阿明     | 新年快樂,羊羊得意 | XXXX.DUMMY.TOKEN.XXXX |
      Then 應該不存在一個賀卡, with table:
        | toName | fromName | createdAt                 |
        | 二舅   | 阿明     | 2027-01-22T20:00:00+08:00 |
      And 建卡紀錄仍是 5 筆

  Rule: 同一來源一分鐘內已建 5 張時,必須回原因

    @001-旅程3 @001-US1-BE-09 @001-NFR-006
    Example: 阿明一分鐘內做第 6 張
      Given "阿明" 在台灣時間 "2027-01-22T19:59:30+08:00" 已經建了 5 張卡
      And 現在時間為 "2027-01-22T20:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing          | turnstileToken        |
        | 203.0.113.3        | three-yang | 二舅   | 阿明     | 新年快樂,羊羊得意 | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(429)回應, with table:
        | code                    | message                |
        | RATE_LIMITED_PER_MINUTE | 建卡太頻繁,請稍後再試 |

  Rule: 節日的卡片失效時間過後,卡片必須不被建立

    @001-旅程5 @001-US1-BE-10 @001-FR-009
    Example: 小華四月想再做一張給阿公
      Given 現在時間為 "2027-04-01T00:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing     | turnstileToken        |
        | 203.0.113.4        | three-yang | 阿公   | 小華     | 阿公身體健康 | XXXX.DUMMY.TOKEN.XXXX |
      Then 應該不存在一個賀卡, with table:
        | toName | fromName | blessing     |
        | 阿公   | 小華     | 阿公身體健康 |

  Rule: 節日的卡片失效時間過後建卡,必須回原因

    @001-旅程5 @001-US1-BE-11 @001-FR-009
    Example: 小華四月想再做一張給阿公
      Given 現在時間為 "2027-04-01T00:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing     | turnstileToken        |
        | 203.0.113.4        | three-yang | 阿公   | 小華     | 阿公身體健康 | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(409)回應, with table:
        | code           | message            |
        | FESTIVAL_ENDED | 羊年賀卡活動已結束 |

  Rule: 給誰、從誰或祝福去除前後空白後為空,必須回原因與出錯的欄位

    @001-規格 @001-US1-BE-32 @001-FR-003
    Scenario Outline: <情況>
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing | turnstileToken        |
        | 203.0.113.5        | yang-mimi  | <給誰> | <從誰>   | <祝福>   | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(400)回應, with table:
        | code     | message | field  |
        | <錯誤碼> | <訊息>  | <欄位> |

      Examples:
        | 情況         | 給誰                     | 從誰                     | 祝福                     | 錯誤碼             | 訊息             | 欄位     |
        | 給誰是空的   | 〔空〕                   | 阿明                     | 新年快樂                 | TO_NAME_REQUIRED   | 寫上收件人的名字 | toName   |
        | 給誰只有空白 | 〔半形空白〕〔全形空白〕 | 阿明                     | 新年快樂                 | TO_NAME_REQUIRED   | 寫上收件人的名字 | toName   |
        | 從誰是空的   | 阿嬤                     | 〔空〕                   | 新年快樂                 | FROM_NAME_REQUIRED | 寫上你的名字     | fromName |
        | 從誰只有空白 | 阿嬤                     | 〔半形空白〕〔全形空白〕 | 新年快樂                 | FROM_NAME_REQUIRED | 寫上你的名字     | fromName |
        | 祝福是空的   | 阿嬤                     | 阿明                     | 〔空〕                   | BLESSING_REQUIRED  | 寫一句祝福       | blessing |
        | 祝福只有空白 | 阿嬤                     | 阿明                     | 〔半形空白〕〔全形空白〕 | BLESSING_REQUIRED  | 寫一句祝福       | blessing |

  Rule: 給誰、從誰或祝福去除前後空白後為空,卡片必須不被建立

    @001-規格 @001-US1-BE-33 @001-FR-003
    Scenario Outline: <情況>
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing | turnstileToken        |
        | 203.0.113.5        | yang-mimi  | <給誰> | <從誰>   | <祝福>   | XXXX.DUMMY.TOKEN.XXXX |
      Then 建卡紀錄仍是 0 筆

      Examples:
        | 情況         | 給誰                     | 從誰                     | 祝福                     |
        | 給誰是空的   | 〔空〕                   | 阿明                     | 新年快樂                 |
        | 給誰只有空白 | 〔半形空白〕〔全形空白〕 | 阿明                     | 新年快樂                 |
        | 從誰是空的   | 阿嬤                     | 〔空〕                   | 新年快樂                 |
        | 從誰只有空白 | 阿嬤                     | 〔半形空白〕〔全形空白〕 | 新年快樂                 |
        | 祝福是空的   | 阿嬤                     | 阿明                     | 〔空〕                   |
        | 祝福只有空白 | 阿嬤                     | 阿明                     | 〔半形空白〕〔全形空白〕 |

  Rule: 給誰、從誰與祝福在字數上限之內,卡片必須建立

    @001-規格 @001-US1-BE-34 @001-FR-004
    Scenario Outline: <情況>
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing | turnstileToken        |
        | 203.0.113.5        | yang-mimi  | <給誰> | <從誰>   | <祝福>   | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(201)回應, with table:
        | cardId                        | shareUrl                                      |
        | &matches(^[A-Za-z0-9_-]{22}$) | &matches(^https://[^/]+/c/[A-Za-z0-9_-]{22}$) |

      Examples:
        | 情況                          | 給誰  | 從誰  | 祝福      |
        | 給誰剛好 12 個字              | 好×12 | 阿明  | 新年快樂  |
        | 從誰剛好 12 個字              | 阿嬤  | 好×12 | 新年快樂  |
        | 祝福剛好 50 個字              | 阿嬤  | 阿明  | 好×50     |
        | 祝福剛好 50 個 emoji          | 阿嬤  | 阿明  | 😀×50     |
        | 祝福剛好 50 個組合式 emoji    | 阿嬤  | 阿明  | 👨‍👩‍👧×50 |

  Rule: 給誰、從誰或祝福超過字數上限,必須回原因與出錯的欄位

    @001-規格 @001-US1-BE-35 @001-FR-004
    Scenario Outline: <情況>
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing | turnstileToken        |
        | 203.0.113.5        | yang-mimi  | <給誰> | <從誰>   | <祝福>   | XXXX.DUMMY.TOKEN.XXXX |
      Then 建立一張賀卡(400)回應, with table:
        | code     | message | field  |
        | <錯誤碼> | <訊息>  | <欄位> |

      Examples:
        | 情況                    | 給誰  | 從誰  | 祝福      | 錯誤碼             | 訊息                 | 欄位     |
        | 給誰 13 個字            | 好×13 | 阿明  | 新年快樂  | TO_NAME_TOO_LONG   | 收件人最多 12 個字   | toName   |
        | 從誰 13 個字            | 阿嬤  | 好×13 | 新年快樂  | FROM_NAME_TOO_LONG | 你的名字最多 12 個字 | fromName |
        | 祝福 51 個字            | 阿嬤  | 阿明  | 好×51     | BLESSING_TOO_LONG  | 祝福最多 50 個字     | blessing |
        | 祝福 51 個 emoji        | 阿嬤  | 阿明  | 😀×51     | BLESSING_TOO_LONG  | 祝福最多 50 個字     | blessing |
        | 祝福 51 個組合式 emoji  | 阿嬤  | 阿明  | 👨‍👩‍👧×51 | BLESSING_TOO_LONG  | 祝福最多 50 個字     | blessing |

  Rule: 給誰、從誰或祝福超過字數上限,卡片必須不被建立

    @001-規格 @001-US1-BE-36 @001-FR-004
    Scenario Outline: <情況>
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      When (No Actor) 建立一張賀卡, call table:
        | H:CF-Connecting-IP | templateId | toName | fromName | blessing | turnstileToken        |
        | 203.0.113.5        | yang-mimi  | <給誰> | <從誰>   | <祝福>   | XXXX.DUMMY.TOKEN.XXXX |
      Then 建卡紀錄仍是 0 筆

      Examples:
        | 情況                    | 給誰  | 從誰  | 祝福      |
        | 給誰 13 個字            | 好×13 | 阿明  | 新年快樂  |
        | 從誰 13 個字            | 阿嬤  | 好×13 | 新年快樂  |
        | 祝福 51 個字            | 阿嬤  | 阿明  | 好×51     |
        | 祝福 51 個 emoji        | 阿嬤  | 阿明  | 😀×51     |
        | 祝福 51 個組合式 emoji  | 阿嬤  | 阿明  | 👨‍👩‍👧×51 |
