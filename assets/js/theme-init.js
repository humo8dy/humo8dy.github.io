(function () {
  "use strict";
  var theme = "dark";
  try {
    var saved = window.localStorage.getItem("humo8dy-theme");
    if (saved === "light" || saved === "dark") theme = saved;
  } catch (error) {
    /* Dark is the established first-visit and storage-failure fallback. */
  }
  document.documentElement.setAttribute("data-theme", theme);
  document.documentElement.style.colorScheme = theme;
  var meta = document.querySelector('meta[name="theme-color"]');
  if (meta) {
    if (!meta.dataset.themeDarkColor) meta.dataset.themeDarkColor = meta.content;
    if (theme === "light") meta.content = "#f5f8f6";
  }
})();
