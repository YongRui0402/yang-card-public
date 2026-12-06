// 羊.tw 賀卡原型的假資料與模擬後端。
// 資料的欄位對照 specs/truth/contracts/card.openapi.yaml 與 specs/truth/data/card.dbml:
//   做卡頁 GET /(getMakeCardPage)、卡片頁 GET /c/{cardId}(getCardPage)、
//   建卡 POST /api/cards(createCard)、記一次瀏覽 POST /api/cards/{cardId}/views(recordCardView)。
// 原型不連任何真的後端:Api 物件照契約的檢查順序、錯誤碼與 x-messages 回應,延遲用 Proto.later 模擬。
// 錯誤訊息一律顯示回應的 message(照契約 x-messages 原文,001-Q44、001-Q49);欄位錯誤依回應的 field 標出卡面或紅包袋上的那一欄。

const MOCK = {
  // 目前節日(001-FR-013):失效時間以台灣時間為準
  festival: { festivalId: "yang-2027", name: "羊年", expiresAt: "2027-03-31T23:59:00+08:00" },
  // 模板:名稱、排列順序、預覽圖(只給 LINE 的 og:image 用,檔案在 ui/og/,正式版放 app/static/og/)。
  // 做卡頁的配色與卡面畫法不是資料欄位,依 templateId 寫在 style.css 與 art.js(001-Q51)
  templates: [
    { templateId: "golden-yang", name: "金羊納福", sortOrder: 2, previewImage: "/static/og/golden-yang.png" },
    { templateId: "yang-mimi", name: "羊咩咩拜年", sortOrder: 1, previewImage: "/static/og/yang-mimi.png" },
    { templateId: "three-yang", name: "三羊開泰", sortOrder: 3, previewImage: "/static/og/three-yang.png" },
  ],
  cards: [
    // 總驗收旅程 1:小明給阿嬤,還沒有人打開過
    { cardId: "b2rmyTHUBaUfo65FCkLsAg", templateId: "yang-mimi", toName: "阿嬤", fromName: "小明", blessing: "2027 羊年行大運,身體健康", views: 0, removed: false, replyToCardId: null, createdAt: "2027-01-20T09:58:12+08:00" },
    // 總驗收旅程 4:冒充國稅局,已被站長下架
    { cardId: "3y-OE4S1v6kUGBIMJI4OXg", templateId: "golden-yang", toName: "全體市民", fromName: "國稅局", blessing: "新年退稅請盡快辦理", views: 1, removed: true, replyToCardId: null, createdAt: "2027-01-19T12:00:40+08:00" },
    // 總驗收旅程 5:小華給阿公,四月以後打開就是已過期
    { cardId: "C6-dvd8R4Qkv9bXl-2p1ug", templateId: "three-yang", toName: "阿公", fromName: "小華", blessing: "阿公新年快樂", views: 1, removed: false, replyToCardId: null, createdAt: "2027-01-18T08:00:05+08:00" },
    // 邊界:收件人與署名剛好 12 個字(含 emoji)、祝福剛好 50 個字、瀏覽數上千
    { cardId: "Tp0AQ6V4kWUVnKpwmSBOJw", templateId: "three-yang", toName: "全天下最可愛的外婆👵🏻", fromName: "在台北工作的大孫女小芸🐑", blessing: "外婆新年快樂!今年過年我一定回屏東陪妳包水餃,妳要記得按時吃藥、少熬夜追劇,羊年身體健康、笑口常開🧧", views: 1287, removed: false, replyToCardId: null, createdAt: "2027-01-16T22:41:37+08:00" },
    // 邊界:祝福裡有 HTML 樣式的文字,要原樣顯示成文字(001-NFR-009)
    { cardId: "qZ68UUVd0VVuOTqzvmB0Fg", templateId: "golden-yang", toName: "業務部的大家", fromName: "阿傑", blessing: "<script>alert(\"羊\")</script> 新年快樂,年終領好領滿!", views: 23, removed: false, replyToCardId: null, createdAt: "2027-01-17T18:20:03+08:00" },
    // 總驗收旅程 1 的回卡:阿嬤用金羊納福回給小明
    { cardId: "Wd5nR0q7hZkLs2VbXe9yPg", templateId: "golden-yang", toName: "小明", fromName: "阿嬤", blessing: "你也羊年快樂", views: 2, removed: false, replyToCardId: "b2rmyTHUBaUfo65FCkLsAg", createdAt: "2027-01-20T10:06:51+08:00" },
  ],
  // 這個來源最近建卡成功的時間(毫秒):打開時已有 3 筆在 1 分鐘內,1 分鐘內做到第 6 張就會碰到每分鐘上限(001-SC-007)
  creates: [Date.now() - 48000, Date.now() - 31000, Date.now() - 9000],
};

// 預設的「現在」:總驗收旅程 1 的時間。網址帶 ?now=2027-04-01T00:00 可以換(台灣時間),只在狀態總覽的示範連結使用。
const MOCK_NOW = "2027-01-20T10:00";
const SITE_ORIGIN = "https://card.xn--ht0a.tw";
const LIMITS = { toName: 12, fromName: 12, blessing: 50 };
const RATE = { perMinute: 5, perDay: 50 };
const FIELD_ORDER = ["toName", "fromName", "blessing"];

// 契約 Error.code 的 x-messages 原文(FESTIVAL_ENDED 依節日名稱組成「<節日名稱>賀卡活動已結束」)
const MESSAGES = {
  INVALID_REQUEST: "請求格式不正確",
  SOURCE_UNKNOWN: "無法辨識來源,請稍後再試",
  TO_NAME_REQUIRED: "寫上收件人的名字",
  FROM_NAME_REQUIRED: "寫上你的名字",
  BLESSING_REQUIRED: "寫一句祝福",
  TO_NAME_TOO_LONG: "收件人最多 12 個字",
  FROM_NAME_TOO_LONG: "你的名字最多 12 個字",
  BLESSING_TOO_LONG: "祝福最多 50 個字",
  CONTACT_INFO_NOT_ALLOWED: "卡片文字不能含網址或聯絡方式",
  TEMPLATE_NOT_FOUND: "找不到這個模板",
  REPLY_TARGET_NOT_FOUND: "找不到要回覆的卡",
  REPLY_TARGET_REMOVED: "要回覆的卡已被移除",
  REPLY_TARGET_EXPIRED: "要回覆的卡已過期",
  RATE_LIMITED_PER_MINUTE: "建卡太頻繁,請稍後再試",
  RATE_LIMITED_PER_DAY: "建卡太頻繁,請稍後再試",
  HUMAN_CHECK_REQUIRED: "請先完成人機驗證",
  HUMAN_CHECK_FAILED: "人機驗證沒有通過,請重新驗證後再送出",
  HUMAN_CHECK_MISCONFIGURED: "人機驗證暫時無法使用,請稍後再試",
  HUMAN_CHECK_UNAVAILABLE: "人機驗證暫時無法使用,請稍後再試",
  CARD_NOT_FOUND: "找不到這張卡",
  CARD_REMOVED: "這張卡已被移除",
  CARD_EXPIRED: "這張卡已過期",
};

// 字數提示用的欄位稱呼(卡面說法,不用「給誰」「從誰」)
const FIELD_LABEL = { toName: "收件人", fromName: "你的名字", blessing: "祝福" };

// 狀態總覽每一格預先填進卡面的內容(照驗收情境與總驗收旅程)
const SAMPLES = {
  journey1: { templateId: "yang-mimi", toName: "阿嬤", fromName: "小明", blessing: "2027 羊年行大運,身體健康" },
  toBlank: { templateId: "yang-mimi", toName: "   ", fromName: "小明", blessing: "2027 羊年行大運,身體健康" },
  fromBlank: { templateId: "golden-yang", toName: "阿嬤", fromName: "", blessing: "2027 羊年行大運,身體健康" },
  blessingBlank: { templateId: "three-yang", toName: "阿嬤", fromName: "小明", blessing: "  " },
  toLong: { templateId: "three-yang", toName: "全天下最可愛最漂亮的外婆大人", fromName: "小芸", blessing: "外婆新年快樂" },
  fromLong: { templateId: "golden-yang", toName: "阿公", fromName: "住在台北信義區的大孫子阿凱", blessing: "阿公新年快樂" },
  blessingLong: { templateId: "yang-mimi", toName: "阿嬤", fromName: "小明", blessing: "阿嬤新年快樂!祝妳羊年身體健康、吃飽睡好、天天開心,今年過年我一定回屏東陪妳包水餃、打麻將,紅包我也準備好了🧧🐑" },
  contactBlessing: { templateId: "three-yang", toName: "親愛的用戶", fromName: "郵局", blessing: "包裹異常請至 ｐｏｓｔ－ｔｗ．ｃｏｍ 處理" },
  journey3: { templateId: "three-yang", toName: "二舅", fromName: "阿明", blessing: "新年快樂,羊羊得意" },
  replyJourney1: { templateId: "golden-yang", toName: "小明", fromName: "阿嬤", blessing: "你也羊年快樂" },
  replyJourney4: { templateId: "yang-mimi", toName: "國稅局", fromName: "全體市民", blessing: "謝謝,也祝你新年快樂" },
};

const Proto = {
  load(key) {
    try {
      return JSON.parse(localStorage.getItem(`proto:${key}`)) ?? structuredClone(MOCK[key]);
    } catch {
      return structuredClone(MOCK[key]);
    }
  },
  save(key, value) {
    try {
      localStorage.setItem(`proto:${key}`, JSON.stringify(value));
    } catch {
      if (!document.querySelector(".proto-warn")) {
        const warn = document.createElement("p");
        warn.className = "proto-warn";
        warn.textContent = "這個預覽不允許儲存,換頁後資料會回到初始值,請改用瀏覽器開啟";
        document.body.append(warn);
      }
    }
    Proto.badge();
  },
  reset() {
    try {
      Object.keys(MOCK).forEach((key) => localStorage.removeItem(`proto:${key}`));
    } catch {}
    location.reload();
  },
  // data-state="x":只在狀態 x 顯示;data-in="x y z":在列出的任一個狀態都顯示(同一張卡跨好幾個狀態)
  showState(name) {
    document.querySelectorAll("[data-state]").forEach((el) => {
      el.hidden = el.dataset.state !== name;
    });
    document.querySelectorAll("[data-in]").forEach((el) => {
      el.hidden = !el.dataset.in.split(/\s+/).includes(name);
    });
    document.body.dataset.current = name;
  },
  badge() {
    // 這個產品沒有跨畫面共用的數字(沒有導覽列徽章)
  },
  later(ms, fn) {
    return setTimeout(fn, ms);
  },
  param(name) {
    return new URLSearchParams(location.search).get(name);
  },
  now() {
    const raw = Proto.param("now") ?? MOCK_NOW;
    return new Date(/(Z|[+-]\d\d:\d\d)$/.test(raw) ? raw : `${raw}:00+08:00`);
  },
  // 長度以使用者看到的字計:一個 emoji(含膚色與 ZWJ 組合)算一個字
  length(text) {
    if (typeof Intl !== "undefined" && Intl.Segmenter) {
      return [...new Intl.Segmenter("zh-Hant", { granularity: "grapheme" }).segment(text)].length;
    }
    return Array.from(text).length;
  },
  number(n) {
    return n.toLocaleString("zh-TW");
  },
  cardTitle(card, festival) {
    return `${card.fromName}給${card.toName}的${festival.name}賀卡`;
  },
  // 祝福越長字越小,50 個字也放得進卡面(只是版面尺寸)
  blessingSize(text) {
    const n = Proto.length(text.trim());
    if (n <= 10) return "s";
    if (n <= 20) return "m";
    if (n <= 34) return "l";
    return "xl";
  },
  // 紅包袋與卡面上的名字:越長字越小(12 個字也放得下)
  nameSize(text) {
    const n = Proto.length(text.trim());
    if (n <= 4) return "s";
    if (n <= 7) return "m";
    return "l";
  },
  // 把卡面換成某個模板:固定圖形由 Art 寫入,使用者文字不經過這裡
  applyTemplate(root, templateId) {
    root.className = root.className.replace(/\btpl-[\w-]+/g, "").trim();
    root.classList.add(`tpl-${templateId}`);
    root.dataset.template = templateId;
    root.querySelector("[data-card-decor]").innerHTML = Art.decor(templateId);
    root.querySelector("[data-card-art]").innerHTML = Art.illustration(templateId);
  },
  // 把一張卡畫進 [data-card] 的卡面:使用者文字一律 textContent(001-NFR-009)
  fillCard(root, card) {
    Proto.applyTemplate(root, card.templateId);
    root.querySelector("[data-card-to]").textContent = card.toName;
    root.querySelector(".card-to").dataset.size = Proto.nameSize(card.toName);
    root.querySelector("[data-card-blessing]").textContent = card.blessing;
    root.querySelector("[data-card-blessing]").dataset.size = Proto.blessingSize(card.blessing);
    root.querySelector("[data-card-from]").textContent = card.fromName;
  },
};

// 模擬後端:照契約的檢查順序與錯誤碼回 { status, body }
const Api = {
  // 卡片頁的狀態判斷順序:找不到 → 已被移除 → 已過期 → 正常(001-Q12:下架又過期顯示已被移除)
  cardState(cardId) {
    const card = Proto.load("cards").find((c) => c.cardId === cardId);
    if (!card || !/^[A-Za-z0-9_-]{22}$/.test(cardId)) return { state: "not-found", card: null };
    if (card.removed) return { state: "removed", card };
    if (Api.festivalEnded()) return { state: "expired", card };
    return { state: "normal", card };
  },
  festivalEnded() {
    return Proto.now() > new Date(Proto.load("festival").expiresAt);
  },
  // 001-FR-014 / 001-R6 的簡化版:正規化後比對網址開頭、網域、LINE ID、@ 帳號與電話
  hasContactInfo(text) {
    const tlds = "com|net|org|edu|gov|tw|cc|io|me|co|ly|gl|xyz|top|info|shop|link|app|vip|icu|club|site|online|live|cn|hk|jp|us|uk|biz|pro|asia|tk|ml|ga|cf|gq|work|fun|store|tech|cloud|page|dev|ai|to";
    let s = text.normalize("NFKC").toLowerCase().replace(/點|dot|\(\.\)|\[\.\]|。|﹒|·/g, ".");
    let before;
    do {
      before = s;
      s = s.replace(/([a-z0-9.])\s+([a-z0-9.])/g, "$1$2");
    } while (s !== before);
    return [
      /(https?|hxxps?)\s*(:|\/\/)|www\s*\./,
      new RegExp(`[a-z0-9-]+(\\s*\\.\\s*[a-z0-9-]+)*\\s*\\.\\s*(${tlds})(?![a-z])`),
      /(?<![a-z])(line|賴)\s*(id)?\s*:?\s*@?\s*[a-z0-9._-]{3,}/,
      /@\s*[a-z0-9._-]{3,}/,
      /(\+\s*886|0)([\s-]*\d){8,9}/,
    ].some((pattern) => pattern.test(s));
  },
  createCard(request) {
    const fail = (status, code, field) => ({ status, body: { code, message: MESSAGES[code], ...(field ? { field } : {}) } });
    const codes = { toName: "TO_NAME", fromName: "FROM_NAME", blessing: "BLESSING" };
    const values = Object.fromEntries(FIELD_ORDER.map((f) => [f, (request[f] ?? "").trim()]));
    // ② 欄位:依給誰 → 從誰 → 祝福,每一欄先查必填、再查長度;三欄都過了才查網址與聯絡方式
    for (const field of FIELD_ORDER) {
      if (!values[field]) return fail(400, `${codes[field]}_REQUIRED`, field);
      if (Proto.length(values[field]) > LIMITS[field]) return fail(400, `${codes[field]}_TOO_LONG`, field);
    }
    for (const field of FIELD_ORDER) {
      if (Api.hasContactInfo(values[field])) return fail(400, "CONTACT_INFO_NOT_ALLOWED", field);
    }
    // ③ 模板與節日
    if (!Proto.load("templates").some((t) => t.templateId === request.templateId)) return fail(400, "TEMPLATE_NOT_FOUND");
    if (Api.festivalEnded()) {
      return { status: 409, body: { code: "FESTIVAL_ENDED", message: `${Proto.load("festival").name}賀卡活動已結束` } };
    }
    // ④ 回覆的原卡
    if (request.replyToCardId) {
      const target = Api.cardState(request.replyToCardId).state;
      if (target === "not-found") return fail(400, "REPLY_TARGET_NOT_FOUND");
      if (target === "removed") return fail(409, "REPLY_TARGET_REMOVED");
      if (target === "expired") return fail(409, "REPLY_TARGET_EXPIRED");
    }
    // ⑤ 速率限制
    const now = Date.now();
    const creates = Proto.load("creates");
    if (creates.filter((t) => now - t < 60000).length >= RATE.perMinute) return fail(429, "RATE_LIMITED_PER_MINUTE");
    if (creates.filter((t) => now - t < 86400000).length >= RATE.perDay) return fail(429, "RATE_LIMITED_PER_DAY");
    // ⑥ 人機驗證:token 空白回 HUMAN_CHECK_REQUIRED(001-Q28);siteverify 原型一律通過(不通過與服務無法使用只在狀態總覽看)
    if (!request.turnstileToken) return fail(400, "HUMAN_CHECK_REQUIRED");
    const bytes = crypto.getRandomValues(new Uint8Array(16));
    const cardId = btoa(String.fromCharCode(...bytes)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
    const card = {
      cardId,
      templateId: request.templateId,
      ...values,
      views: 0,
      removed: false,
      replyToCardId: request.replyToCardId ?? null,
      createdAt: new Date().toISOString(),
    };
    Proto.save("cards", [...Proto.load("cards"), card]);
    Proto.save("creates", [...creates.filter((t) => now - t < 86400000), now]);
    return {
      status: 201,
      body: { cardId, shareUrl: `${SITE_ORIGIN}/c/${cardId}`, ...(card.replyToCardId ? { replyToCardId: card.replyToCardId } : {}) },
    };
  },
  recordCardView(cardId) {
    const { state } = Api.cardState(cardId);
    if (state === "not-found") return { status: 404, body: { code: "CARD_NOT_FOUND", message: MESSAGES.CARD_NOT_FOUND } };
    if (state === "removed") return { status: 410, body: { code: "CARD_REMOVED", message: MESSAGES.CARD_REMOVED } };
    if (state === "expired") return { status: 410, body: { code: "CARD_EXPIRED", message: MESSAGES.CARD_EXPIRED } };
    const cards = Proto.load("cards");
    const card = cards.find((c) => c.cardId === cardId);
    card.views += 1;
    Proto.save("cards", cards);
    return { status: 200, body: { views: card.views } };
  },
};

document.addEventListener("DOMContentLoaded", () => {
  Proto.showState(new URLSearchParams(location.search).get("state") ?? "normal");
  Proto.badge();
});
