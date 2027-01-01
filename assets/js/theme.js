(function () {
  "use strict";
  var root = document.documentElement;
  var storageKey = "humo8dy-theme";

  function readTheme() {
    try {
      var value = window.localStorage.getItem(storageKey);
      return value === "light" || value === "dark" ? value : "dark";
    } catch (error) {
      return "dark";
    }
  }

  function applyTheme(theme) {
    var value = theme === "light" ? "light" : "dark";
    root.setAttribute("data-theme", value);
    root.style.colorScheme = value;
    var meta = document.querySelector('meta[name="theme-color"]');
    if (!meta) {
      meta = document.createElement("meta");
      meta.name = "theme-color";
      document.head.appendChild(meta);
    }
    if (!meta.dataset.themeDarkColor) meta.dataset.themeDarkColor = meta.content || "#080b10";
    meta.content = value === "light" ? "#f5f8f6" : meta.dataset.themeDarkColor;
    document.querySelectorAll(".theme-toggle").forEach(function (button) {
      var next = value === "dark" ? "light" : "dark";
      button.setAttribute("aria-label", "Switch to " + next + " theme");
      button.setAttribute("title", "Switch to " + next + " theme");
      button.setAttribute("aria-pressed", String(value === "light"));
      button.setAttribute("data-current-theme", value);
    });
  }

  function mountToggle() {
    var nav = document.querySelector(".top-nav, .kb-top-nav");
    if (!nav || document.querySelector(".theme-toggle")) return;

    var button = document.createElement("button");
    button.type = "button";
    button.className = "theme-toggle";
    button.setAttribute("aria-pressed", "false");
    button.setAttribute("aria-label", "Switch to light theme");
    button.setAttribute("title", "Switch to light theme");
    button.innerHTML =
      '<svg class="theme-icon theme-icon-sun" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' +
      '<circle cx="12" cy="12" r="3.7"></circle><path d="M12 2v2.1M12 19.9V22M4.93 4.93l1.48 1.48m11.18 11.18 1.48 1.48M2 12h2.1m15.8 0H22M4.93 19.07l1.48-1.48M17.59 6.41l1.48-1.48"></path></svg>' +
      '<svg class="theme-icon theme-icon-moon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' +
      '<path d="M20.2 15.2A8.6 8.6 0 0 1 8.8 3.8 8.8 8.8 0 1 0 20.2 15.2Z"></path></svg>' +
      '<span class="theme-toggle-text">Theme</span>';

    nav.insertAdjacentElement("afterend", button);
    button.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
      applyTheme(next);
      try {
        window.localStorage.setItem(storageKey, next);
      } catch (error) {
        /* The current page still changes theme when storage is unavailable. */
      }
    });
    applyTheme(root.getAttribute("data-theme") || "dark");
  }

  mountToggle();
  window.addEventListener("storage", function (event) {
    if (event.key !== storageKey && event.key !== null) return;
    applyTheme(event.newValue === "light" ? "light" : "dark");
  });
})();
