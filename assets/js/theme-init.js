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
  if (meta) meta.content = theme === "light" ? "#f5f8f6" : "#080b10";
})();
