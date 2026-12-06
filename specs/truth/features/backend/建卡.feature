Feature: 建立賀卡
  訪客不需登入,以模板、給誰、從誰與祝福呼叫建卡 API;成功時拿到這張卡的分享連結,卡片存進資料庫,從「回一張」建的卡記下它回覆的原卡。
  卡片文字含網址或聯絡方式、同一來源一分鐘內建太多張、節日的卡片失效時間已過時,卡片不建立,回應說明原因。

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
