// 狀態總覽的互動:只有「重設假資料」(同源 .js,不用 onclick)
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("reset").addEventListener("click", () => Proto.reset());
});
