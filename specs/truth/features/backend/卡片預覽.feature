Feature: 分享連結的預覽資訊
  社群平台(LINE)產生連結預覽時抓取卡片頁、不執行 JS,只讀 HTML 裡的預覽資訊;正常的卡,預覽標題寫出誰給誰的羊年賀卡,預覽圖是這張卡模板的圖。
  被站長下架的卡,預覽標題改成「這張卡已被移除」,不再帶出原卡的文字。

  Background:
    Given 節日 "羊年" 的卡片失效時間是台灣時間 "2027-03-31 23:59",模板有:
      | 模板       |
      | 羊咩咩拜年 |
      | 金羊納福   |
      | 三羊開泰   |

  Rule: 正常的卡,預覽標題必須是「<從誰>給<給誰>的羊年賀卡」

    @001-旅程1 @001-US1-BE-12 @001-FR-010
    Example: 小明給阿嬤的卡貼進 LINE
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName | blessing                 | views | removed | createdAt                 |
        | xiaoming-to-grandma-01 | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | 0     | 0       | 2027-01-20T10:00:00+08:00 |
      When 社群平台抓取卡片 "xiaoming-to-grandma-01" 的分享連結
      Then 預覽標題是 "小明給阿嬤的羊年賀卡"

    @001-規格 @001-US1-BE-40 @001-FR-010 @001-NFR-009
    Example: 從誰寫了 HTML 樣式的文字,預覽標題照原樣是文字
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName                          | blessing | views | removed | createdAt                 |
        | html-in-name-card-0001 | yang-mimi  | 阿嬤   | <i>小明</i>&amp;                  | 新年快樂 | 0     | 0       | 2027-01-20T10:00:00+08:00 |
      When 社群平台抓取卡片 "html-in-name-card-0001" 的分享連結
      Then 預覽標題是 "<i>小明</i>&amp;給阿嬤的羊年賀卡"

  Rule: 正常的卡,預覽圖必須是這張卡模板的預覽圖

    @001-旅程1 @001-US1-BE-13 @001-FR-010
    Example: 小明給阿嬤的卡貼進 LINE
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName | blessing                 | views | removed | createdAt                 |
        | xiaoming-to-grandma-01 | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | 0     | 0       | 2027-01-20T10:00:00+08:00 |
      When 社群平台抓取卡片 "xiaoming-to-grandma-01" 的分享連結
      Then 預覽圖是模板 "羊咩咩拜年" 的預覽圖

  Rule: 預覽必須連到這張卡的分享連結

    @001-旅程1 @001-US1-BE-14 @001-FR-010
    Example: 小明給阿嬤的卡貼進 LINE
      Given 現在時間為 "2027-01-20T10:00:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId | toName | fromName | blessing                 | views | removed | createdAt                 |
        | xiaoming-to-grandma-01 | yang-mimi  | 阿嬤   | 小明     | 2027 羊年行大運,身體健康 | 0     | 0       | 2027-01-20T10:00:00+08:00 |
      When 社群平台抓取卡片 "xiaoming-to-grandma-01" 的分享連結
      Then 預覽連結是卡片 "xiaoming-to-grandma-01" 的分享連結

  Rule: 已被移除的卡,預覽標題必須是「這張卡已被移除」

    @001-旅程4 @001-US3-BE-15 @001-FR-017
    Example: 冒充國稅局的卡被站長下架後再貼進 LINE
      Given 現在時間為 "2027-01-25T12:00:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId  | toName   | fromName | blessing           | views | removed | createdAt                 |
        | tax-bureau-card-000001 | golden-yang | 全體市民 | 國稅局   | 新年退稅請盡快辦理 | 1     | 1       | 2027-01-25T11:00:00+08:00 |
      When 社群平台抓取卡片 "tax-bureau-card-000001" 的分享連結
      Then 預覽標題是 "這張卡已被移除"

  Rule: 已被移除的卡,預覽資訊必須不帶出原卡的文字

    @001-旅程4 @001-US3-BE-16 @001-FR-017
    Example: 冒充國稅局的卡被站長下架後再貼進 LINE
      Given 現在時間為 "2027-01-25T12:00:00+08:00"
      And 準備一個賀卡, with table:
        | cardId                 | templateId  | toName   | fromName | blessing           | views | removed | createdAt                 |
        | tax-bureau-card-000001 | golden-yang | 全體市民 | 國稅局   | 新年退稅請盡快辦理 | 1     | 1       | 2027-01-25T11:00:00+08:00 |
      When 社群平台抓取卡片 "tax-bureau-card-000001" 的分享連結
      Then 預覽資訊不含下列原卡文字:
        | 文字               |
        | 全體市民           |
        | 國稅局             |
        | 新年退稅請盡快辦理 |
        | 金羊納福           |
