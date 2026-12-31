(() => {
  "use strict";

  // Single source of truth for recurring public profile values and linked assets.
  const config = Object.freeze({
    noticePeriod: "1 month",
    cvPdfPath: "/assets/Hussain_Mohamed_CV.pdf"
  });

  window.SITE_CONFIG = config;

  const applyConfig = () => {
    document.querySelectorAll("[data-site-config]").forEach((element) => {
      const key = element.dataset.siteConfig;
      if (Object.prototype.hasOwnProperty.call(config, key)) {
        element.textContent = config[key];
      }
    });

    document.querySelectorAll("[data-site-config-href]").forEach((element) => {
      const key = element.dataset.siteConfigHref;
      if (Object.prototype.hasOwnProperty.call(config, key)) {
        element.setAttribute("href", config[key]);
      }
    });
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", applyConfig, { once: true });
  } else {
    applyConfig();
  }
})();
