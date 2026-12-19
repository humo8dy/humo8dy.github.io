(() => {
  "use strict";

  const DATA = window.PORTFOLIO_DATA || { modes: {}, projects: [] };
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const escapeHTML = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[ch]);

  const toast = $("#toast");
  let toastTimer = 0;
  const announce = (message) => {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 2200);
  };

  const fallbackCopy = (text) => {
    const input = document.createElement("textarea");
    input.value = text;
    input.setAttribute("readonly", "");
    input.style.position = "fixed";
    input.style.opacity = "0";
    document.body.appendChild(input);
    input.select();
    let copied = false;
    try { copied = document.execCommand("copy"); } catch (_) { copied = false; }
    input.remove();
    return copied;
  };

  const copyText = async (value) => {
    const text = String(value || "");
    if (!text) return;
    try {
      if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText(text);
      else if (!fallbackCopy(text)) throw new Error("Clipboard unavailable");
      announce(`COPIED / ${text}`);
    } catch (_) {
      if (fallbackCopy(text)) announce(`COPIED / ${text}`);
      else announce("COPY FAILED — SELECT THE TEXT MANUALLY");
    }
  };

  // Cairo clock: the displayed time is generated using the IANA timezone, including DST changes.
  const clock = $("#live-clock");
  const clockFormatter = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Africa/Cairo", hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false
  });
  const zoneFormatter = new Intl.DateTimeFormat("en", { timeZone: "Africa/Cairo", timeZoneName: "short" });
  const updateClock = () => {
    if (!clock) return;
    const now = new Date();
    const zone = zoneFormatter.formatToParts(now).find((part) => part.type === "timeZoneName")?.value || "CAIRO";
    clock.textContent = `${clockFormatter.format(now)} ${zone}`;
  };
  updateClock();
  window.setInterval(updateClock, 1000);
  const year = $("#year");
  if (year) year.textContent = new Date().getFullYear();

  // Compact mobile navigation.
  const menuButton = $("#menu-button");
  const nav = $("#main-nav");
  const closeMenu = () => {
    nav?.classList.remove("is-open");
    menuButton?.setAttribute("aria-expanded", "false");
    if (menuButton) {
      menuButton.innerHTML = 'MENU <span>+</span>';
      menuButton.setAttribute("aria-label", "Open navigation");
    }
  };
  menuButton?.addEventListener("click", () => {
    const open = menuButton.getAttribute("aria-expanded") !== "true";
    menuButton.setAttribute("aria-expanded", String(open));
    nav?.classList.toggle("is-open", open);
    menuButton.innerHTML = open ? 'CLOSE <span>×</span>' : 'MENU <span>+</span>';
    menuButton.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
  });
  $$("a", nav || document.createDocumentFragment()).forEach((link) => link.addEventListener("click", closeMenu));
  document.addEventListener("click", (event) => {
    if (nav?.classList.contains("is-open") && !nav.contains(event.target) && !menuButton?.contains(event.target)) closeMenu();
  });

  // Profile mode switcher: the selected mode changes the editorial accent and protocol sheet.
  const modeTabs = $$(".mode-tab");
  const modeOutput = $("#mode-output");
  const renderMode = (key) => {
    const mode = DATA.modes?.[key];
    if (!mode || !modeOutput) return;
    document.documentElement.dataset.mode = mode.accent || key;
    modeTabs.forEach((tab) => {
      const active = tab.dataset.mode === key;
      tab.classList.toggle("is-active", active);
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
    });
    modeOutput.setAttribute("aria-labelledby", `mode-tab-${key}`);
    modeOutput.innerHTML = `
      <div class="mode-copy">
        <span class="mode-code">DOMAIN / ${escapeHTML(mode.number)}</span>
        <h3>${escapeHTML(mode.title)}</h3>
        <p>${escapeHTML(mode.body)}</p>
      </div>
      <div class="mode-specs">
        ${mode.specs.map(([label, value], index) => `<span><b>0${index + 1}</b> ${escapeHTML(label)}</span><strong>${escapeHTML(value)}</strong>`).join("")}
      </div>`;
  };
  modeTabs.forEach((tab, index) => {
    tab.tabIndex = index === 0 ? 0 : -1;
    tab.addEventListener("click", () => renderMode(tab.dataset.mode));
    tab.addEventListener("keydown", (event) => {
      if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
      event.preventDefault();
      const next = (index + (event.key === "ArrowRight" ? 1 : -1) + modeTabs.length) % modeTabs.length;
      modeTabs[next].focus();
      renderMode(modeTabs[next].dataset.mode);
    });
  });

  // Filterable work index.
  const workGrid = $("#work-grid");
  const workFilters = $$(".work-filter");
  const projects = Array.isArray(DATA.projects) ? DATA.projects : [];
  const cardWidths = ["work-wide", "work-standard", "work-standard", "work-wide", "work-standard", "work-wide", "work-standard", "work-standard"];
  const renderWork = (filter = "all") => {
    if (!workGrid) return;
    const visible = projects.filter((project) => filter === "all" || project.category === filter);
    workGrid.innerHTML = visible.length ? visible.map((project, index) => {
      const originalIndex = projects.indexOf(project);
      return `
        <button class="work-card is-entering ${cardWidths[originalIndex] || "work-standard"}" type="button" data-project-id="${escapeHTML(project.id)}" data-accent="${escapeHTML(project.accent)}" data-cursor="OPEN" aria-label="Open project details for ${escapeHTML(project.title)}">
          <span class="work-card-top"><span>${escapeHTML(project.code)} / ${escapeHTML(project.kind)}</span><b>${escapeHTML(project.status)}</b></span>
          <h3>${escapeHTML(project.title)}</h3>
          <p>${escapeHTML(project.summary)}</p>
          <span class="tag-list">${project.tags.map((tag) => `<span>${escapeHTML(tag)}</span>`).join("")}</span>
          <span class="work-card-bottom"><span>INSPECT FIELD NOTE <span>↗</span></span><small>0${originalIndex + 1} / 08</small></span>
        </button>`;
    }).join("") : '<p class="work-empty">No projects are currently listed in this filter.</p>';
    workGrid.querySelectorAll(".work-card").forEach((card, index) => {
      card.style.setProperty("--entry-delay", `${Math.min(index, 4) * 45}ms`);
    });
  };
  workFilters.forEach((button) => {
    button.addEventListener("click", () => {
      workFilters.forEach((item) => {
        const active = item === button;
        item.classList.toggle("is-active", active);
        item.setAttribute("aria-pressed", String(active));
      });
      renderWork(button.dataset.filter || "all");
    });
  });
  renderWork("all");

  // Right-side project drawer.
  const drawer = $("#project-drawer");
  const drawerBackdrop = $("#drawer-backdrop");
  const drawerBody = $("#drawer-body");
  const drawerClose = $("#drawer-close");
  let drawerReturnFocus = null;
  let drawerIsOpen = false;

  const openDrawer = (projectId, trigger) => {
    const project = projects.find((item) => item.id === projectId);
    if (!project || !drawer || !drawerBody) return;
    drawerReturnFocus = trigger || document.activeElement;
    const external = project.link && /^https?:\/\//i.test(project.link);
    const anchor = project.link ? `
      <a class="drawer-link" href="${escapeHTML(project.link)}" ${external ? 'target="_blank" rel="noopener noreferrer"' : ""}>
        ${escapeHTML(project.linkLabel || "OPEN RELATED SECTION")} <span>↗</span>
      </a>` : '<p class="drawer-no-link">NO PUBLIC REPOSITORY LINK — CONCEPT / EXPLORATION ONLY.</p>';
    drawerBody.innerHTML = `
      <span class="drawer-index">${escapeHTML(project.code)} / ${escapeHTML(project.status)}</span>
      <h2 id="drawer-title">${escapeHTML(project.title)}</h2>
      <span class="drawer-kind">${escapeHTML(project.kind)}</span>
      <p>${escapeHTML(project.detail)}</p>
      <div class="drawer-detail"><h3>TECHNICAL FLOW / ARCHITECTURE</h3><p>${escapeHTML(project.architecture)}</p></div>
      <div class="drawer-tags">${project.tags.map((tag) => `<span>${escapeHTML(tag)}</span>`).join("")}</div>
      ${anchor}`;
    drawer.classList.add("is-open");
    drawerBackdrop?.classList.add("is-open");
    drawer.inert = false;
    drawer.setAttribute("aria-hidden", "false");
    drawer.setAttribute("role", "dialog");
    drawer.setAttribute("aria-modal", "true");
    document.body.classList.add("drawer-open");
    drawerIsOpen = true;
    drawerClose?.focus();
  };
  const closeDrawer = () => {
    if (!drawerIsOpen) return;
    drawer?.classList.remove("is-open");
    drawerBackdrop?.classList.remove("is-open");
    drawer?.setAttribute("aria-hidden", "true");
    if (drawer) drawer.inert = true;
    drawer?.removeAttribute("aria-modal");
    document.body.classList.remove("drawer-open");
    drawerIsOpen = false;
    drawerReturnFocus?.focus?.();
  };
  workGrid?.addEventListener("click", (event) => {
    const card = event.target.closest("[data-project-id]");
    if (card) openDrawer(card.dataset.projectId, card);
  });
  drawerClose?.addEventListener("click", closeDrawer);
  drawerBackdrop?.addEventListener("click", closeDrawer);
  drawer?.addEventListener("keydown", (event) => {
    if (event.key !== "Tab") return;
    const focusables = $$("a[href],button:not([disabled]),[tabindex]:not([tabindex='-1'])", drawer).filter((node) => node.getClientRects().length > 0);
    if (!focusables.length) return;
    const first = focusables[0], last = focusables[focusables.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  });

  drawerBody?.addEventListener("click", (event) => {
    const link = event.target.closest("a[href^='#']");
    if (link) closeDrawer();
  });

  // Copy controls are shared by the command palette and the contact block.
  document.addEventListener("click", (event) => {
    const copyButton = event.target.closest("[data-copy]");
    if (copyButton) {
      copyText(copyButton.dataset.copy);
      if (copyButton.closest(".command-palette")) palette?.close();
    }
  });

  // Command palette navigation and quick actions.
  const palette = $("#command-palette");
  const paletteTrigger = $("#palette-trigger");
  const paletteClose = $("#palette-close");
  const paletteInput = $("#palette-input");
  const paletteList = $("#palette-list");
  const openPalette = () => {
    if (!palette?.showModal) return;
    closeMenu();
    palette.showModal();
    if (paletteInput) {
      paletteInput.value = "";
      filterPalette("");
      window.setTimeout(() => paletteInput.focus(), 0);
    }
  };
  const filterPalette = (query) => {
    $$("[data-command]", paletteList || document).forEach((item) => {
      item.hidden = !item.textContent.toLowerCase().includes(query.toLowerCase());
    });
  };
  paletteTrigger?.addEventListener("click", openPalette);
  paletteClose?.addEventListener("click", () => palette?.close());
  paletteInput?.addEventListener("input", () => filterPalette(paletteInput.value));
  paletteList?.addEventListener("click", (event) => {
    const link = event.target.closest("a[data-command]");
    if (link) palette?.close();
  });
  document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      if (palette?.open) palette.close();
      else openPalette();
    }
    if (event.key === "Escape") {
      closeDrawer();
      closeMenu();
    }
    if (palette?.open && event.key === "Enter") {
      const first = $$("[data-command]", paletteList).find((item) => !item.hidden);
      if (first) { event.preventDefault(); first.click(); }
    }
  });
  palette?.addEventListener("click", (event) => {
    if (event.target === palette) palette.close();
  });
  palette?.addEventListener("close", () => paletteTrigger?.focus());

  // Keep visible clock, page interactions and current assets useful without a network font/avatar.
  const portrait = $(".portrait-image");
  portrait?.addEventListener("error", () => {
    portrait.style.display = "none";
    $(".portrait-monogram")?.classList.add("is-visible");
  }, { once: true });
})();
