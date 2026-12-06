/*
 * Turnstile 假元件:測試以 context.route("https://challenges.cloudflare.com/**") 回這一段當 api.js,不連外網。
 * 只提供 frontend dsl.md 〈介面來源〉寫的那一種整合:頁面以 api.js?render=explicit 載入,
 * 程式呼叫 turnstile.render('#turnstile', { sitekey, appearance: 'interaction-only', callback, 'error-callback', 'expired-callback' })。
 *
 * 照 dsl.md 〈測試接縫〉的行為寫:
 *   render(容器, 選項)  容器可以是選擇器字串或元素,回傳 widgetId;在容器裡放 input[name="cf-turnstile-response"];
 *                       下一個事件迴圈(setTimeout 0)把它的值設成 XXXX.DUMMY.TOKEN.XXXX,然後呼叫 選項.callback(token)。
 *   reset(widgetId)     清空 input 的值,同樣在下一個事件迴圈再給一次(值先、callback 後);不帶參數就是最後一個。
 *   getResponse(id)     回 input 目前的值(沒有時回 undefined,和真元件一樣)。
 *   remove(id)          移除 input,之後不再給 token。
 *
 * 【觀察紀錄,誠實寫明】T016 要求寫替身之前先在真的 Chromium 以官方測試 sitekey(量測護欄 P3)跑一次真的 Turnstile,
 * 看 render 之後 callback 與 cf-turnstile-response 欄位出現的先後、reset 之後再給 token 的先後,以及回一張帶 replyTo 進做卡頁(導頁)、
 * 重新整理、送出被拒(400、429)之後重新取 token 的順序。這一段執行時的限制是「不連外網(Turnstile 一律假驗證器)」,
 * 所以那次真元件探針【沒有做】;下面的順序是照 dsl.md 的描述寫的,不是實測值:
 *   1. render:欄位先有值,callback 後呼叫(同一個事件迴圈裡)。
 *   2. reset:欄位先清空,再給新 token、再呼叫 callback。
 *   3. 導頁、重新整理:新頁面重新載入 api.js,從 render 重新開始(token 不跨頁)。
 *   4. 送出被拒(400、429)之後:產品碼自己呼叫 reset,token 重新取得。
 * 真元件的實際先後尚待實測(已列入回報的待決問題),不進任何 Scenario。
 */
(function () {
  var TOKEN = "XXXX.DUMMY.TOKEN.XXXX";
  var widgets = [];

  function resolve(container) {
    return typeof container === "string" ? document.querySelector(container) : container;
  }

  function pick(id) {
    if (id === undefined || id === null) return widgets[widgets.length - 1];
    return widgets[id];
  }

  function give(widget) {
    setTimeout(function () {
      if (!widget.alive) return;
      widget.input.value = TOKEN;
      if (widget.options && typeof widget.options.callback === "function") widget.options.callback(TOKEN);
    }, 0);
  }

  window.turnstile = {
    render: function (container, options) {
      var element = resolve(container);
      var input = document.createElement("input");
      input.type = "hidden";
      input.name = "cf-turnstile-response";
      element.appendChild(input);
      var widget = { element: element, input: input, options: options, alive: true };
      widgets.push(widget);
      give(widget);
      return widgets.length - 1;
    },
    reset: function (id) {
      var widget = pick(id);
      if (!widget || !widget.alive) return;
      widget.input.value = "";
      give(widget);
    },
    getResponse: function (id) {
      var widget = pick(id);
      return widget && widget.input.value ? widget.input.value : undefined;
    },
    remove: function (id) {
      var widget = pick(id);
      if (!widget) return;
      widget.alive = false;
      widget.input.remove();
    },
  };
})();
