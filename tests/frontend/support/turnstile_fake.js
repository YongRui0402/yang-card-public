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
 * 【觀察紀錄】Q79 的一次性探針(2026-12-07,本機 Playwright Chromium,載入官方 api.js?render=explicit,
 * 配官方公開測試 sitekey 1x00000000000000000000AA,不連正式金鑰、不改 Cloudflare 設定;探針放 session 暫存區,不進 repo),
 * 結果(plan.md Q80)和這份替身的順序一致,下面四點是實測值:
 *   1. render:容器裡立刻有一個空的 cf-turnstile-response 欄位,約 1.7 秒後欄位先有值、callback 後觸發。
 *   2. reset:欄位同步清空,約 1.7 秒後再給 token、再呼叫 callback(值先、callback 後)。
 *   3. 導頁、重新整理:新頁面重新載入 api.js,從 render 重來(token 不跨頁)。
 *   4. 測試 token 就是 XXXX.DUMMY.TOKEN.XXXX。
 * 和替身的差別只有時間:真元件約 1.7 秒、這份替身在下一個事件迴圈;順序一致,不改替身。
 * 另外探針發現:頁面有 id="turnstile" 的元素時,api.js 沒載入(被擋或斷線)的情況下 window.turnstile 是那個元素,
 * 產品碼判斷是否載入要用 typeof window.turnstile?.render !== "function"(app/static/app.js,Q80,沒有 Scenario 驗)。
 * 送出被拒(400、429)之後重新取 token,是產品碼自己呼叫 reset,探針沒有單獨量這一步,照 dsl.md 描述。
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
