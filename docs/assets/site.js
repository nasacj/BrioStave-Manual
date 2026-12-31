(function () {
  var root = document.documentElement, key = "briostave-manual-theme", saved = null;
  try { saved = localStorage.getItem(key); } catch (e) {}
  if (saved) root.setAttribute("data-theme", saved);

  // Pictures from an iPhone or an iPad: the reader's last choice, else the device in hand. An iPad calls itself a Mac with a touch screen.
  var deviceKey = "briostave-manual-device", device = null;
  try { device = localStorage.getItem(deviceKey); } catch (e) {}
  if (device !== "iphone" && device !== "ipad")
    device = /iPad/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1) ? "ipad" : "iphone";
  root.setAttribute("data-device", device);
  function show(next) {
    // The two pictures differ in height: keep the words being read where they are.
    var seen = Array.prototype.find.call(document.querySelectorAll("main h1, main h2, main p, main li, main tr, main figure"),
      function (e) { return e.getBoundingClientRect().bottom > 60; });
    var before = seen ? seen.getBoundingClientRect().top : 0;
    root.setAttribute("data-device", next);
    if (seen) window.scrollBy({top: seen.getBoundingClientRect().top - before, behavior: "instant"});
    document.querySelectorAll(".devices button").forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-device") === next);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".devices button").forEach(function (b) {
      b.addEventListener("click", function () {
        var next = b.getAttribute("data-device");
        show(next);
        try { localStorage.setItem(deviceKey, next); } catch (e) {}
      });
    });
    show(device);
    var t = document.getElementById("theme");
    if (t) t.addEventListener("click", function () {
      var dark = root.getAttribute("data-theme") ? root.getAttribute("data-theme") === "dark"
        : window.matchMedia("(prefers-color-scheme: dark)").matches;
      var next = dark ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem(key, next); } catch (e) {}
    });
    var m = document.getElementById("menu");
    if (m) m.addEventListener("click", function () { document.body.classList.toggle("open"); });
    var soon = document.body.getAttribute("data-soon") || "";
    document.querySelectorAll("nav.side a.soon").forEach(function (a) { a.setAttribute("data-soon", soon); });
    document.querySelectorAll("pre").forEach(function (pre) {
      var b = document.createElement("button"); var T = window.MANUAL || {copy: "Copy", copied: "Copied"};
      b.className = "copy"; b.textContent = T.copy;
      b.addEventListener("click", function () {
        var text = pre.querySelector("code").innerText;
        (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(function () {
          b.textContent = T.copied; setTimeout(function () { b.textContent = T.copy; }, 1400);
        }, function () { b.textContent = "⌘C"; });
      });
      pre.appendChild(b);
    });
  });
})();
