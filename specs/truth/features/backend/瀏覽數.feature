Feature: 記瀏覽數
  收件人拆開正常的卡的紅包時,前端呼叫一次記瀏覽 API,這張卡的瀏覽數加 1,回應加完之後的數字。
  已被站長下架或已過期的卡不再增加瀏覽數,回應說明原因;社群平台抓取分享連結產生預覽時也不增加。

  Background:
    Given 節日 "羊年" 的卡片失效時間是台灣時間 "2027-03-31 23:59",模板有:
      | 模板       |
      | 羊咩咩拜年 |
      | 金羊納福   |
      | 三羊開泰   |

  Rule: 正常的卡記一次瀏覽,瀏覽數必須加 1

    Scenario Outline: <資料情境>
      Given 現在時間為 "<現在>"
      And 準備一個賀卡, with table:
        | cardId     | templateId | toName   | fromName | blessing   | views | removed | createdAt   |
        | <卡片識別碼> | <模板識別碼> | <給誰> | <從誰>   | <祝福>     | 0     | 0       | <建立時間>  |
      When (No Actor) 記一次瀏覽, call table:
        | P:cardId     |
        | <卡片識別碼> |
      Then 記一次瀏覽(200)回應, with table:
        | views |
        | 1     |
      And 應該存在一個賀卡, with table:
        | cardId       | views |
        | <卡片識別碼> | 1     |

      @001-旅程1 @001-US1-BE-17 @001-FR-006
      Examples:
        | 資料情境           | 現在                      | 卡片識別碼             | 模板識別碼  | 給誰     | 從誰   | 祝福                     | 建立時間                  |
        | 阿嬤拆開小明的卡   | 2027-01-20T10:02:00+08:00 | xiaoming-to-grandma-01 | yang-mimi   | 阿嬤     | 小明   | 2027 羊年行大運,身體健康 | 2027-01-20T10:00:00+08:00 |

      @001-旅程4 @001-US1-BE-18 @001-FR-006
      Examples:
        | 資料情境           | 現在                      | 卡片識別碼             | 模板識別碼  | 給誰     | 從誰   | 祝福                     | 建立時間                  |
        | 訪客拆開國稅局的卡 | 2027-01-25T12:00:00+08:00 | tax-bureau-card-000001 | golden-yang | 全體市民 | 國稅局 | 新年退稅請盡快辦理       | 2027-01-25T11:00:00+08:00 |

      @001-旅程5 @001-US1-BE-19 @001-FR-006
      Examples:
        | 資料情境           | 現在                      | 卡片識別碼             | 模板識別碼  | 給誰     | 從誰   | 祝福                     | 建立時間                  |
        | 阿公二月拆開小華的卡 | 2027-02-01T08:00:00+08:00 | xiaohua-to-grandpa-001 | three-yang  | 阿公     | 小華   | 阿公新年快樂             | 2027-02-01T07:00:00+08:00 |

    @001-規格 @001-US1-BE-37 @001-FR-006
    Example: 阿嬤重新整理後第三次拆開小明的卡
      Given 現在時間為 "2027-01-20T10:30:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName | blessing                 | views | removed | createdAt                 |
        | xiaoming-to-grandma-01 | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | 2     | 0       | 2027-01-20T10:00:00+08:00 |
      When (No Actor) 記一次瀏覽, call table:
        | P:cardId               |
        | xiaoming-to-grandma-01 |
      Then 記一次瀏覽(200)回應, with table:
        | views |
        | 3     |
      And 應該存在一個賀卡, with table:
        | cardId                 | views |
        | xiaoming-to-grandma-01 | 3     |

    @001-規格 @001-US1-BE-38 @001-FR-008
    Example: 阿公在羊年卡片失效時間的當下拆開小華的卡
      Given 現在時間為 "2027-03-31T23:59:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName | blessing     | views | removed | createdAt                 |
        | xiaohua-to-grandpa-001 | three-yang | 阿公   | 小華     | 阿公新年快樂 | 0     | 0       | 2027-02-01T07:00:00+08:00 |
      When (No Actor) 記一次瀏覽, call table:
        | P:cardId               |
        | xiaohua-to-grandpa-001 |
      Then 記一次瀏覽(200)回應, with table:
        | views |
        | 1     |
      And 應該存在一個賀卡, with table:
        | cardId                 | views |
        | xiaohua-to-grandpa-001 | 1     |

  Rule: 已被移除或已過期的卡,記瀏覽時瀏覽數必須不變

    Scenario Outline: <資料情境>
      Given 現在時間為 "<現在>"
      And 準備一個賀卡, with table:
        | cardId       | templateId   | toName | fromName | blessing | views | removed  | createdAt  |
        | <卡片識別碼> | <模板識別碼> | <給誰> | <從誰>   | <祝福>   | 1     | <已下架> | <建立時間> |
      When (No Actor) 記一次瀏覽, call table:
        | P:cardId     |
        | <卡片識別碼> |
      Then 應該存在一個賀卡, with table:
        | cardId       | views |
        | <卡片識別碼> | 1     |

      @001-旅程4 @001-US3-BE-20 @001-FR-017
      Examples:
        | 資料情境                 | 現在                      | 卡片識別碼             | 模板識別碼  | 給誰     | 從誰   | 祝福               | 已下架 | 建立時間                  |
        | 國稅局的卡已被站長下架   | 2027-01-25T12:10:00+08:00 | tax-bureau-card-000001 | golden-yang | 全體市民 | 國稅局 | 新年退稅請盡快辦理 | 1      | 2027-01-25T11:00:00+08:00 |

      @001-旅程5 @001-US1-BE-21 @001-FR-008
      Examples:
        | 資料情境                 | 現在                      | 卡片識別碼             | 模板識別碼  | 給誰     | 從誰   | 祝福               | 已下架 | 建立時間                  |
        | 小華的卡四月已過期       | 2027-04-01T00:00:00+08:00 | xiaohua-to-grandpa-001 | three-yang  | 阿公     | 小華   | 阿公新年快樂       | 0      | 2027-02-01T07:00:00+08:00 |

  Rule: 已被移除或已過期的卡,記瀏覽時必須回原因

    Scenario Outline: <資料情境>
      Given 現在時間為 "<現在>"
      And 準備一個賀卡, with table:
        | cardId       | templateId   | toName | fromName | blessing | views | removed  | createdAt  |
        | <卡片識別碼> | <模板識別碼> | <給誰> | <從誰>   | <祝福>   | 1     | <已下架> | <建立時間> |
      When (No Actor) 記一次瀏覽, call table:
        | P:cardId     |
        | <卡片識別碼> |
      Then 記一次瀏覽(410)回應, with table:
        | code     | message  |
        | <錯誤碼> | <原因>   |

      @001-旅程4 @001-US3-BE-22 @001-FR-017
      Examples:
        | 資料情境               | 現在                      | 卡片識別碼             | 模板識別碼  | 給誰     | 從誰   | 祝福               | 已下架 | 建立時間                  | 錯誤碼       | 原因           |
        | 國稅局的卡已被站長下架 | 2027-01-25T12:10:00+08:00 | tax-bureau-card-000001 | golden-yang | 全體市民 | 國稅局 | 新年退稅請盡快辦理 | 1      | 2027-01-25T11:00:00+08:00 | CARD_REMOVED | 這張卡已被移除 |

      @001-旅程5 @001-US1-BE-23 @001-FR-008
      Examples:
        | 資料情境               | 現在                      | 卡片識別碼             | 模板識別碼  | 給誰     | 從誰   | 祝福               | 已下架 | 建立時間                  | 錯誤碼       | 原因           |
        | 小華的卡四月已過期     | 2027-04-01T00:00:00+08:00 | xiaohua-to-grandpa-001 | three-yang  | 阿公     | 小華   | 阿公新年快樂       | 0      | 2027-02-01T07:00:00+08:00 | CARD_EXPIRED | 這張卡已過期   |

  Rule: 社群平台抓取分享連結產生預覽時,瀏覽數必須不變

    @001-規格 @001-US1-BE-39 @001-FR-006
    Example: 小明把給阿嬤的卡貼進 LINE,LINE 抓取預覽
      Given 現在時間為 "2027-01-20T10:01:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName | blessing                 | views | removed | createdAt                 |
        | xiaoming-to-grandma-01 | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | 0     | 0       | 2027-01-20T10:00:00+08:00 |
      When 社群平台抓取卡片 "xiaoming-to-grandma-01" 的分享連結
      Then 應該存在一個賀卡, with table:
        | cardId                 | views |
        | xiaoming-to-grandma-01 | 0     |
