// アクセス解析。本番の kango.shiokonbu.com 以外（手元での確認など）では何もしない。入力した内容は送らない。
(function(){
  if (location.hostname !== "kango.shiokonbu.com") return;
  var ID = "G-ZYX17VBTWB"; // shiokonbu.com 総合（全サブドメイン共通。SEOツールは hostName で分けて読む）
  window.dataLayer = window.dataLayer || [];
  window.gtag = function(){ dataLayer.push(arguments); };
  // EU・英国・スイスなど、同意が要る地域ではクッキーを使わない
  gtag("consent", "default", {analytics_storage:"denied", ad_storage:"denied", ad_user_data:"denied", ad_personalization:"denied",
    region:["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","GB","CH"]});
  gtag("js", new Date());
  gtag("config", ID);
  gtag("config", "G-2MNH8KCJVC"); // kango.shiokonbu.com だけのプロパティ（2026-12-25 追加。総合と両方に送る）
  var s = document.createElement("script"); s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
  document.head.appendChild(s);
  // 道具が使われた回数だけを数える（選んだ中身は送らない）
  // 事業所へ進んだ回数も数える（2026-12-26 Nori「つないだ数はかなり重要」）。送るのは種類とページだけ。入力した文・名前・電話番号・メールアドレスは送らない。
  //   tel_click＝電話を押した／mail_click＝メールアプリを開いた／official_site＝事業所の公式ページへ進んだ／toi_copy＝問い合わせの文をコピーした
  document.addEventListener("click", function(e){
    var t = e.target.closest && e.target, b = t && t.closest("button[id]"), a = t && t.closest("a[href]");
    if (b && ["b"].indexOf(b.id) >= 0) gtag("event", "tool_use", {tool: b.id, page_path: location.pathname});
    if (b && b.id === "cp") gtag("event", "toi_copy", {page_path: location.pathname});
    if (!a) return;
    var h = a.getAttribute("href") || "", ev = /^tel:/.test(h) ? "tel_click" : /^mailto:/.test(h) ? "mail_click" :
      (/^https?:/.test(h) && a.hostname !== location.hostname && (a.classList.contains("go") || a.closest(".to"))) ? "official_site" : "";
    if (ev) gtag("event", ev, {page_path: location.pathname});
  });
})();
