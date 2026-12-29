(() => {
  "use strict";

  function initKbNavigation() {
    const nav = document.querySelector(".kb-top-nav");
    const container = document.querySelector(".kb-topbar-inner");
    if (!nav || !container) return;
    document.documentElement.classList.add("js");
    if (!nav.id) nav.id = "kb-primary-nav";

    let toggle = container.querySelector(".kb-menu-toggle");
    if (!toggle) {
      toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "kb-menu-toggle";
      toggle.setAttribute("aria-label", "Open navigation");
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-controls", nav.id);
      toggle.innerHTML = "<span></span><span></span>";
      container.insertBefore(toggle, nav);
    }

    const closeMenu = () => {
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-label", "Open navigation");
      nav.classList.remove("is-open");
    };
    toggle.addEventListener("click", () => {
      const open = toggle.getAttribute("aria-expanded") !== "true";
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
      nav.classList.toggle("is-open", open);
    });
    nav.querySelectorAll("a").forEach((link) => link.addEventListener("click", closeMenu));
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") closeMenu();
    });
    document.addEventListener("click", (event) => {
      if (nav.classList.contains("is-open") && !nav.contains(event.target) && !toggle.contains(event.target)) {
        closeMenu();
      }
    });
  }

  initKbNavigation();

  const toc = document.getElementById("kb-toc-list");
  const article = document.getElementById("kb-markdown");
  if (!toc || !article) return;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const links = Array.from(toc.querySelectorAll("a[data-target-id]"));
  const headings = Array.from(article.querySelectorAll("h2[id], h3[id], h4[id], h5[id], h6[id]"));
  const toast = document.getElementById("kb-toast");
  let toastTimer = 0;
  let spyFrame = 0;

  const showToast = (message) => {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 1800);
  };

  const copyText = async (value) => {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(value);
      } else {
        const field = document.createElement("textarea");
        field.value = value;
        field.setAttribute("readonly", "");
        field.style.position = "fixed";
        field.style.opacity = "0";
        document.body.appendChild(field);
        field.select();
        const copied = document.execCommand("copy");
        field.remove();
        if (!copied) throw new Error("Copy command unavailable");
      }
      showToast("Copied to clipboard");
    } catch (error) {
      console.warn("[CTF KB] Copy failed:", error);
      showToast("Copy unavailable in this browser");
    }
  };

  // Enhance static code blocks without making the article depend on JavaScript.
  article.querySelectorAll("pre").forEach((pre) => {
    const existingWrapper = pre.parentElement && pre.parentElement.classList.contains("highlight")
      ? pre.parentElement
      : null;
    const block = existingWrapper || document.createElement("div");
    block.classList.add("kb-code-block");
    if (!existingWrapper) {
      pre.parentNode.insertBefore(block, pre);
      block.appendChild(pre);
    }

    const code = pre.querySelector("code") || pre;
    const languageClass = [...code.classList, ...block.classList].find((name) => name.startsWith("language-"));
    const language = languageClass ? languageClass.slice("language-".length).toUpperCase() : "CODE";
    const header = document.createElement("div");
    header.className = "kb-code-head";

    const label = document.createElement("span");
    label.textContent = language;

    const button = document.createElement("button");
    button.type = "button";
    button.className = "kb-copy-code";
    button.textContent = "COPY";
    button.setAttribute("aria-label", "Copy code block");

    header.append(label, button);
    block.insertBefore(header, pre);
  });

  const setActive = (id) => {
    links.forEach((link) => {
      const active = link.dataset.targetId === id;
      link.classList.toggle("is-active", active);
      if (active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  };

  toc.addEventListener("click", (event) => {
    const link = event.target.closest("a[data-target-id]");
    if (!link || !toc.contains(link)) return;
    const target = document.getElementById(link.dataset.targetId);
    if (!target || !article.contains(target)) return;

    event.preventDefault();
    target.scrollIntoView({
      behavior: reducedMotion ? "auto" : "smooth",
      block: "start"
    });
    window.history.replaceState(
      null,
      "",
      window.location.pathname + window.location.search + "#" + encodeURIComponent(target.id)
    );
    setActive(target.id);
  });

  article.addEventListener("click", (event) => {
    const button = event.target.closest(".kb-copy-code");
    if (!button) return;
    const pre = button.closest(".kb-code-block")?.querySelector("pre");
    if (pre) copyText(pre.innerText || pre.textContent || "");
  });

  const updateActiveHeading = () => {
    spyFrame = 0;
    if (!headings.length) return;
    let active = headings[0];
    for (const heading of headings) {
      if (heading.getBoundingClientRect().top <= 132) active = heading;
      else break;
    }
    setActive(active.id);
  };

  const scheduleSpy = () => {
    if (spyFrame) return;
    spyFrame = window.requestAnimationFrame(updateActiveHeading);
  };

  if (links.length && headings.length) {
    window.addEventListener("scroll", scheduleSpy, { passive: true });
    window.addEventListener("resize", scheduleSpy);
    updateActiveHeading();
  }

  const currentHash = decodeURIComponent(window.location.hash.slice(1));
  if (currentHash) {
    const target = document.getElementById(currentHash);
    if (target && article.contains(target)) setActive(target.id);
  }
})();
