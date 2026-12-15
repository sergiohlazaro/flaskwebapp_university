(function () {
  "use strict";

  var KEY = "theme";
  var VALID = ["light", "dark", "auto"];
  var ICONS = { light: "bi-sun-fill", dark: "bi-moon-stars-fill", auto: "bi-circle-half" };
  var mql = window.matchMedia("(prefers-color-scheme: dark)");

  function read() {
    try {
      var v = window.localStorage.getItem(KEY);
      return VALID.indexOf(v) !== -1 ? v : "auto";
    } catch (e) {
      return "auto";
    }
  }

  function write(v) {
    try {
      window.localStorage.setItem(KEY, v);
    } catch (e) {
      /* storage unavailable: the choice only lasts for this page */
    }
  }

  function resolve(v) {
    if (v === "auto") return mql.matches ? "dark" : "light";
    return v;
  }

  var current = read();

  function apply(v) {
    document.documentElement.setAttribute("data-bs-theme", resolve(v));
  }

  apply(current);

  function onSystemChange() {
    if (current === "auto") apply("auto");
  }
  if (mql.addEventListener) mql.addEventListener("change", onSystemChange);
  else if (mql.addListener) mql.addListener(onSystemChange);

  function mark(v) {
    var options = document.querySelectorAll("[data-theme-value]");
    for (var i = 0; i < options.length; i++) {
      var selected = options[i].getAttribute("data-theme-value") === v;
      options[i].classList.toggle("active", selected);
      options[i].setAttribute("aria-pressed", selected ? "true" : "false");
    }
    var icon = document.querySelector("[data-theme-icon]");
    if (icon) {
      for (var k in ICONS) icon.classList.remove(ICONS[k]);
      icon.classList.add(ICONS[v]);
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    mark(current);
    var options = document.querySelectorAll("[data-theme-value]");
    for (var i = 0; i < options.length; i++) {
      options[i].addEventListener("click", function (ev) {
        var v = ev.currentTarget.getAttribute("data-theme-value");
        if (VALID.indexOf(v) === -1) return;
        current = v;
        write(v);
        apply(v);
        mark(v);
      });
    }
  });
})();
