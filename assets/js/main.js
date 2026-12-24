(() => {
  "use strict";

  const data = window.PORTFOLIO_DATA || { focus: {}, projects: [] };
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.documentElement.classList.add("js");

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const escapeHTML = (value) => String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);

  const avatar = $(".avatar-image");
  avatar?.addEventListener("error", () => avatar.closest(".avatar-orbit")?.classList.add("is-missing"), { once: true });

  const year = $("#year");
  if (year) year.textContent = new Date().getFullYear();

  // Mobile navigation
  const menuToggle = $(".menu-toggle");
  const nav = $("#primary-nav");
  const closeMenu = () => {
    if (!menuToggle || !nav) return;
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Open navigation");
    nav.classList.remove("is-open");
  };
  if (menuToggle && nav) {
    menuToggle.addEventListener("click", () => {
      const open = menuToggle.getAttribute("aria-expanded") !== "true";
      menuToggle.setAttribute("aria-expanded", String(open));
      menuToggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
      nav.classList.toggle("is-open", open);
    });
    $$("a", nav).forEach((link) => link.addEventListener("click", closeMenu));
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") closeMenu();
    });
    document.addEventListener("click", (event) => {
      if (nav.classList.contains("is-open") && !nav.contains(event.target) && !menuToggle.contains(event.target)) closeMenu();
    });
  }

  // Interactive hero protocol / focus terminal
  const consolePanel = $("#focus-panel");
  const focusTabs = $$(".console-tab");
  const renderFocus = (key) => {
    const item = data.focus[key];
    if (!item || !consolePanel) return;
    focusTabs.forEach((tab) => {
      const active = tab.dataset.focus === key;
      tab.classList.toggle("is-active", active);
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
    });
    consolePanel.setAttribute("aria-labelledby", focusTabs.find((tab) => tab.dataset.focus === key)?.id || "tab-core");
    consolePanel.innerHTML = `
      <span class="output-label">${escapeHTML(item.label)}</span>
      <h2>${escapeHTML(item.title)}</h2>
      <p>${escapeHTML(item.body)}</p>
      <div class="console-tags">${item.tags.map((tag) => `<span>${escapeHTML(tag)}</span>`).join("")}</div>
    `;
  };
  focusTabs.forEach((tab, index) => {
    tab.addEventListener("click", () => renderFocus(tab.dataset.focus));
    tab.addEventListener("keydown", (event) => {
      if (!["ArrowRight", "ArrowLeft"].includes(event.key)) return;
      event.preventDefault();
      const next = (index + (event.key === "ArrowRight" ? 1 : -1) + focusTabs.length) % focusTabs.length;
      focusTabs[next].focus();
      renderFocus(focusTabs[next].dataset.focus);
    });
  });

  // Project index and filters
  const projectGrid = $("#projects-grid");
  const featuredProjectGrid = $("#featured-project-grid");
  const filterButtons = $$(".filter-btn");
  const projectDialog = $("#project-dialog");
  const dialogContent = $("#dialog-content");
  const projects = Array.isArray(data.projects) ? data.projects : [];
  const projectMatchesFilter = (project, filter) => {
    const categories = Array.isArray(project.categories) ? project.categories : [project.category];
    if (filter === "ctfs") {
      return categories.some((category) => category === "cybertalents-ctf" || category === "rootme-ctf");
    }
    return categories.includes(filter);
  };

  const updateFilterCounts = () => {
    filterButtons.forEach((button) => {
      const filter = button.dataset.filter || "all";
      const count = filter === "all"
        ? projects.length
        : projects.filter((project) => projectMatchesFilter(project, filter)).length;
      const counter = button.querySelector(`[data-count-for="${filter}"]`);
      if (counter) counter.textContent = String(count).padStart(2, "0");
    });
  };
  updateFilterCounts();

  const projectCard = (project, index) => {
    const cardClass = `project-card spotlight reveal${project.featured ? " project-card-featured" : ""}`;
    const meta = `<div class="project-meta"><span>${escapeHTML(project.eyebrow)}</span><span class="project-accent">${String(index + 1).padStart(2, "0")}</span></div>`;
    const identity = `<div class="project-card-identity"><span class="project-type" aria-hidden="true">${escapeHTML(project.symbol)}</span><span class="project-domain">${escapeHTML(project.type)}</span>${project.badge ? `<span class="project-badge">${escapeHTML(project.badge)}</span>` : ""}</div>`;
    const tags = `<div class="tag-row">${project.tags.map((tag) => `<span>${escapeHTML(tag)}</span>`).join("")}</div>`;
    const inspect = `<button class="project-inspect project-action-button" type="button" data-project-id="${escapeHTML(project.id)}">View details <span>↗</span></button>`;
    const open = `<a class="project-open project-action-button" href="${escapeHTML(project.link)}" ${project.link.startsWith("http") ? 'target="_blank" rel="noopener noreferrer"' : ""}>${escapeHTML(project.linkLabel)} <span>↗</span></a>`;

    if (project.featured) {
      const stats = (project.featureStats || []).map((item) =>
        `<div class="project-feature-stat"><strong>${escapeHTML(item.value)}</strong><span>${escapeHTML(item.label)}</span></div>`
      ).join("");
      const release = project.releaseLink
        ? `<a class="project-feature-link project-action-button" href="${escapeHTML(project.releaseLink)}" target="_blank" rel="noopener noreferrer">Published release <b>↗</b></a>`
        : "";
      const caseStudy = project.caseStudyLink
        ? `<a class="project-feature-link project-action-button" href="${escapeHTML(project.caseStudyLink)}">Engineering case study <b>↗</b></a>`
        : "";
      return `
        <article class="${cardClass}" data-project="${escapeHTML(project.id)}" data-spotlight>
          <div class="project-feature-main">
            ${meta}
            ${identity}
            <h3>${escapeHTML(project.title)}</h3>
            <p>${escapeHTML(project.summary)}</p>
            ${tags}
            <div class="project-actions">${inspect}<span class="project-feature-author">${escapeHTML(project.author || "")}</span></div>
          </div>
          <aside class="project-feature-aside" aria-label="Project facts and links">
            <span class="project-feature-label">ENGINEERING AT A GLANCE</span>
            <div class="project-feature-stats">${stats}</div>
            <p class="project-feature-note">One shared C++17 analysis core powers the Linux CLI, localhost web interface and native Windows GUI.</p>
            <div class="project-feature-links">${open}${release}${caseStudy}</div>
          </aside>
        </article>`;
    }

    return `
      <article class="${cardClass}" data-project="${escapeHTML(project.id)}" data-spotlight>
        ${meta}
        ${identity}
        <h3>${escapeHTML(project.title)}</h3>
        <p>${escapeHTML(project.summary)}</p>
        ${tags}
        <div class="project-actions">${inspect}${project.caseStudyLink ? `<a class="project-case-study project-action-button" href="${escapeHTML(project.caseStudyLink)}">${escapeHTML(project.caseStudyLabel || "Read case study")} <span>↗</span></a>` : ""}${open}</div>
      </article>`;
  };

  const observerForReveal = ("IntersectionObserver" in window && !reducedMotion)
    ? new IntersectionObserver((entries, observer) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.12, rootMargin: "0px 0px -35px 0px" })
    : null;

  const observeReveal = (root = document) => {
    $$(".reveal", root).forEach((element) => {
      if (reducedMotion || !observerForReveal) element.classList.add("is-visible");
      else observerForReveal.observe(element);
    });
  };

  const renderProjects = (filter = "all") => {
    if (!projectGrid) return;
    const visibleProjects = projects.filter((project) => filter === "all" || projectMatchesFilter(project, filter));
    const featuredProjects = visibleProjects.filter((project) => project.featured);
    const regularProjects = visibleProjects.filter((project) => !project.featured);

    if (featuredProjectGrid) {
      featuredProjectGrid.innerHTML = featuredProjects.map(projectCard).join("");
      featuredProjectGrid.hidden = featuredProjects.length === 0;
      if (featuredProjects.length) {
        observeReveal(featuredProjectGrid);
        bindSpotlights(featuredProjectGrid);
      }
    }

    projectGrid.classList.toggle("is-single", regularProjects.length === 1);
    projectGrid.dataset.activeFilter = filter;
    projectGrid.innerHTML = regularProjects.length
      ? regularProjects.map(projectCard).join("")
      : "";
    if (!regularProjects.length && !featuredProjects.length) {
      projectGrid.innerHTML = '<div class="projects-empty">No entries in this filter yet.</div>';
    }
    observeReveal(projectGrid);
    bindSpotlights(projectGrid);
  };

  filterButtons.forEach((button) => {
    button.addEventListener("click", () => {
      filterButtons.forEach((item) => {
        const active = item === button;
        item.classList.toggle("is-active", active);
        item.setAttribute("aria-pressed", String(active));
      });
      renderProjects(button.dataset.filter || "all");
    });
  });

  const openProject = (id, trigger) => {
    const project = projects.find((item) => item.id === id);
    if (!project || !projectDialog || !dialogContent) return;
    const linkAttrs = project.link.startsWith("http") ? 'target="_blank" rel="noopener noreferrer"' : "";
    const releaseLinkAttrs = project.releaseLink ? 'target="_blank" rel="noopener noreferrer"' : "";
    dialogContent.innerHTML = `
      <span class="dialog-kicker">${escapeHTML(project.eyebrow)} / ${escapeHTML(project.type)}</span>
      ${project.badge ? `<span class="dialog-badge">${escapeHTML(project.badge)}</span>` : ""}
      <h2 id="dialog-title">${escapeHTML(project.title)}</h2>
      <p>${escapeHTML(project.detail)}</p>
      ${project.author ? `<div class="dialog-detail"><b>AUTHOR /</b><span>${escapeHTML(project.author)}</span></div>` : ""}
      <div class="dialog-detail"><b>ARCHITECTURE / OPERATING CONTEXT</b><span>${escapeHTML(project.architecture)}</span></div>
      ${Array.isArray(project.takeaways) && project.takeaways.length ? `<div class="dialog-detail dialog-takeaways"><b>KEY CAPABILITIES / IMPLEMENTATION</b><ul>${project.takeaways.map((item) => `<li>${escapeHTML(item)}</li>`).join("")}</ul></div>` : ""}
      <div class="tag-row">${project.tags.map((tag) => `<span>${escapeHTML(tag)}</span>`).join("")}</div>
      ${project.notice ? `<div class="dialog-notice"><b>DATA HANDLING /</b>${escapeHTML(project.notice)}</div>` : ""}
      <div class="dialog-links">
        <a class="dialog-link" href="${escapeHTML(project.link)}" ${linkAttrs}>${escapeHTML(project.linkLabel)} <span>↗</span></a>
        ${project.releaseLink ? `<a class="dialog-link dialog-link-secondary" href="${escapeHTML(project.releaseLink)}" ${releaseLinkAttrs}>${escapeHTML(project.releaseLinkLabel || "Browse releases")} <span>↗</span></a>` : ""}
        ${project.caseStudyLink ? `<a class="dialog-link dialog-link-case-study" href="${escapeHTML(project.caseStudyLink)}">${escapeHTML(project.caseStudyLabel || "Read engineering case study")} <span>↗</span></a>` : ""}
      </div>
    `;
    projectDialog.dataset.returnFocus = trigger?.dataset.projectId || "";
    projectDialog.showModal();
  };

  const handleProjectInspect = (event) => {
    const button = event.target.closest("[data-project-id]");
    if (button) openProject(button.dataset.projectId, button);
  };

  if (projectGrid) {
    projectGrid.addEventListener("click", handleProjectInspect);
    renderProjects("all");
  }
  if (featuredProjectGrid) {
    featuredProjectGrid.addEventListener("click", handleProjectInspect);
  }

  if (projectDialog) {
    projectDialog.addEventListener("click", (event) => {
      if (event.target === projectDialog) {
        projectDialog.close();
        return;
      }
      const experienceLink = event.target.closest('a[href="#experience"]');
      if (experienceLink) {
        projectDialog.dataset.skipReturnFocus = "true";
        projectDialog.close();
      }
    });
    projectDialog.addEventListener("close", () => {
      if (projectDialog.dataset.skipReturnFocus === "true") {
        delete projectDialog.dataset.skipReturnFocus;
        return;
      }
      const id = projectDialog.dataset.returnFocus;
      if (!id) return;
      const trigger = projectGrid?.querySelector(`[data-project-id="${CSS.escape(id)}"]`) || featuredProjectGrid?.querySelector(`[data-project-id="${CSS.escape(id)}"]`);
      trigger?.focus();
    });
  }

  // Pointer spotlight and gentle desktop tilt
  function bindSpotlights(root = document) {
    if (reducedMotion || !window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
    $$("[data-spotlight]", root).forEach((card) => {
      if (card.dataset.spotlightReady) return;
      card.dataset.spotlightReady = "true";
      card.addEventListener("pointermove", (event) => {
        const rect = card.getBoundingClientRect();
        const x = event.clientX - rect.left;
        const y = event.clientY - rect.top;
        card.style.setProperty("--spot-x", `${x}px`);
        card.style.setProperty("--spot-y", `${y}px`);
        if (!card.classList.contains("project-card")) return;
        const rx = ((y / rect.height) - 0.5) * -2.2;
        const ry = ((x / rect.width) - 0.5) * 2.2;
        card.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-2px)`;
      }, { passive: true });
      card.addEventListener("pointerleave", () => {
        card.style.removeProperty("transform");
        card.style.setProperty("--spot-x", "50%");
        card.style.setProperty("--spot-y", "50%");
      });
    });
  }
  bindSpotlights();

  // Reveal animation
  observeReveal();

  // Scroll progress, back-to-top, and active section rail
  const progress = $("#scroll-progress");
  const backToTop = $("#back-to-top");
  let scrollScheduled = false;
  const updateScrollUI = () => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const percentage = max > 0 ? Math.min(100, (window.scrollY / max) * 100) : 0;
    if (progress) progress.style.width = `${percentage}%`;
    if (backToTop) backToTop.classList.toggle("is-visible", window.scrollY > 640);
    scrollScheduled = false;
  };
  window.addEventListener("scroll", () => {
    if (!scrollScheduled) {
      scrollScheduled = true;
      requestAnimationFrame(updateScrollUI);
    }
  }, { passive: true });
  updateScrollUI();
  backToTop?.addEventListener("click", () => window.scrollTo({ top: 0, behavior: reducedMotion ? "auto" : "smooth" }));

  // Scroll-spy: keep the desktop rail, top navigation and section headers in sync.
  const railLinks = $('.rail-link[href^="#"]');
  const navSectionLinks = $('#primary-nav a[href^="#"]');
  const homeWordmark = $('.wordmark[href="#home"]');
  const sectionLinks = [...railLinks, ...navSectionLinks, ...(homeWordmark ? [homeWordmark] : [])];
  const sections = railLinks
    .map((link) => document.getElementById(link.getAttribute("href").slice(1)))
    .filter((section) => section instanceof HTMLElement);
  let activeSectionId = "";
  let sectionSyncScheduled = false;

  const setActiveSection = (sectionId) => {
    if (!sectionId || sectionId === activeSectionId) return;
    activeSectionId = sectionId;

    sectionLinks.forEach((link) => {
      const active = link.getAttribute("href") === `#${sectionId}`;
      link.classList.toggle("is-active", active);
      if (active) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });

    sections.forEach((section) => {
      if (section.id === sectionId) section.setAttribute("data-active-section", "true");
      else section.removeAttribute("data-active-section");
    });
  };

  const syncActiveSection = () => {
    sectionSyncScheduled = false;
    if (!sections.length) return;

    const documentElement = document.documentElement;
    const atPageBottom = window.scrollY + window.innerHeight >= documentElement.scrollHeight - 3;
    let currentSection = sections[0];

    if (atPageBottom) {
      // Short final sections can leave the observer band before the page ends.
      currentSection = sections[sections.length - 1];
    } else {
      const activationLine = Math.min(window.innerHeight * 0.42, window.innerHeight - 96);
      const sectionAtLine = sections.find((section) => {
        const rect = section.getBoundingClientRect();
        return rect.top <= activationLine && rect.bottom > activationLine;
      });

      if (sectionAtLine) {
        currentSection = sectionAtLine;
      } else {
        // Boundary fallback handles short sections and gaps between observed regions.
        const sectionsPassed = sections.filter((section) => section.getBoundingClientRect().top <= activationLine);
        currentSection = sectionsPassed[sectionsPassed.length - 1] || sections[0];
      }
    }

    setActiveSection(currentSection.id);
  };

  const scheduleSectionSync = () => {
    if (sectionSyncScheduled) return;
    sectionSyncScheduled = true;
    window.requestAnimationFrame(syncActiveSection);
  };

  if ("IntersectionObserver" in window) {
    const sectionObserver = new IntersectionObserver(
      () => scheduleSectionSync(),
      { rootMargin: "-35% 0px -50% 0px", threshold: 0 }
    );
    sections.forEach((section) => sectionObserver.observe(section));
  }

  window.addEventListener("scroll", scheduleSectionSync, { passive: true });
  window.addEventListener("resize", scheduleSectionSync, { passive: true });
  window.addEventListener("hashchange", scheduleSectionSync);
  window.addEventListener("load", scheduleSectionSync, { once: true });
  scheduleSectionSync();

  // Command palette (Ctrl+K / Cmd+K)
  const commandDialog = $("#command-dialog");
  const commandTrigger = $("#command-trigger");
  const commandClose = $("#command-close");
  const commandSearch = $("#command-search");
  const commandItems = $("#command-items");
  const openCommands = () => {
    if (!commandDialog?.showModal) return;
    commandDialog.showModal();
    if (commandSearch) {
      commandSearch.value = "";
      filterCommands("");
      window.setTimeout(() => commandSearch.focus(), 0);
    }
  };
  const filterCommands = (query) => {
    const items = $$("a", commandItems);
    items.forEach((item) => {
      item.hidden = !item.textContent.toLowerCase().includes(query.toLowerCase());
    });
  };
  commandTrigger?.addEventListener("click", openCommands);
  commandClose?.addEventListener("click", () => commandDialog?.close());
  commandSearch?.addEventListener("input", () => filterCommands(commandSearch.value));
  commandItems?.addEventListener("click", (event) => {
    if (event.target.closest("a")) commandDialog?.close();
  });
  document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      if (commandDialog?.open) commandDialog.close();
      else openCommands();
    }
    if (commandDialog?.open && event.key === "Enter") {
      const firstVisible = $$("a", commandItems).find((item) => !item.hidden);
      if (firstVisible) {
        event.preventDefault();
        firstVisible.click();
      }
    }
  });
  if (commandDialog) {
    commandDialog.addEventListener("click", (event) => {
      if (event.target === commandDialog) commandDialog.close();
    });
    commandDialog.addEventListener("close", () => commandTrigger?.focus());
  }
})();
