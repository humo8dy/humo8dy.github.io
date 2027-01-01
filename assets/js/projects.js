(() => {
  "use strict";
  const data=window.PORTFOLIO_DATA||{projects:[]};
  const reducedMotion=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $=(selector,root=document)=>root.querySelector(selector);
  const $$=(selector,root=document)=>Array.from(root.querySelectorAll(selector));
  const escapeHTML=(value)=>String(value??"").replace(/[&<>"']/g,char=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));

  function bindSpotlights(root=document){
    if(reducedMotion||!window.matchMedia("(hover: hover) and (pointer: fine)").matches)return;
    $$("[data-spotlight]",root).forEach(card=>{
      if(card.dataset.spotlightReady)return;
      card.dataset.spotlightReady="true";
      card.addEventListener("pointermove",event=>{
        const rect=card.getBoundingClientRect(),x=event.clientX-rect.left,y=event.clientY-rect.top;
        card.style.setProperty("--spot-x",x+"px");card.style.setProperty("--spot-y",y+"px");
        if(!card.classList.contains("project-card"))return;
        const rx=((y/rect.height)-.5)*-2.2,ry=((x/rect.width)-.5)*2.2;
        card.style.transform="perspective(900px) rotateX("+rx+"deg) rotateY("+ry+"deg) translateY(-2px)";
      },{passive:true});
      card.addEventListener("pointerleave",()=>{card.style.removeProperty("transform");card.style.setProperty("--spot-x","50%");card.style.setProperty("--spot-y","50%");});
    });
  }
  const dedupeKickerSegments=(...values)=>{
    const seen=new Set();
    return values
      .flatMap(value=>String(value??"").split("/"))
      .map(segment=>segment.trim())
      .filter(segment=>{
        const key=segment.toLocaleLowerCase();
        if(!key||seen.has(key))return false;
        seen.add(key);
        return true;
      })
      .join(" / ");
  };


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
      return categories.some((category) => category === "ctfs" || category === "cybertalents-ctf" || category === "rootme-ctf");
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
    const open = project.link
      ? `<a class="project-open project-action-button" href="${escapeHTML(project.link)}" ${project.link.startsWith("http") ? 'target="_blank" rel="noopener noreferrer"' : ""}>${escapeHTML(project.linkLabel || "Open project")} <span>↗</span></a>`
      : "";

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
        <article id="project-${escapeHTML(project.id)}" class="${cardClass}" data-project="${escapeHTML(project.id)}" data-spotlight>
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
      <article id="project-${escapeHTML(project.id)}" class="${cardClass}" data-project="${escapeHTML(project.id)}" data-spotlight>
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
      featuredProjectGrid.innerHTML = featuredProjects.map((project) => projectCard(project, visibleProjects.indexOf(project))).join("");
      featuredProjectGrid.hidden = featuredProjects.length === 0;
      if (featuredProjects.length) {
        observeReveal(featuredProjectGrid);
        bindSpotlights(featuredProjectGrid);
      }
    }

    projectGrid.classList.toggle("is-single", regularProjects.length === 1);
    projectGrid.dataset.activeFilter = filter;
    projectGrid.innerHTML = regularProjects.length
      ? regularProjects.map((project) => projectCard(project, visibleProjects.indexOf(project))).join("")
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
    const linkAttrs = project.link && project.link.startsWith("http") ? 'target="_blank" rel="noopener noreferrer"' : "";
    const releaseLinkAttrs = project.releaseLink ? 'target="_blank" rel="noopener noreferrer"' : "";
    const architectureFlow = Array.isArray(project.architectureFlow) && project.architectureFlow.length
      ? `<section class="dialog-flow-block" aria-label="Generalized architecture flow"><b>ARCHITECTURE FLOW / GENERALIZED</b><ol class="project-flow-diagram project-flow-diagram-compact">${project.architectureFlow.map((step, index) => `<li><span class="project-flow-index">${String(index + 1).padStart(2, "0")}</span><strong>${escapeHTML(step.title)}</strong><small>${escapeHTML(step.detail)}</small></li>`).join("")}</ol></section>`
      : "";
    dialogContent.innerHTML = `
      <span class="dialog-kicker">${escapeHTML(dedupeKickerSegments(project.eyebrow, project.type))}</span>
      ${project.badge ? `<span class="dialog-badge">${escapeHTML(project.badge)}</span>` : ""}
      <h2 id="dialog-title">${escapeHTML(project.title)}</h2>
      <p>${escapeHTML(project.detail)}</p>
      ${project.author ? `<div class="dialog-detail"><b>AUTHOR /</b><span>${escapeHTML(project.author)}</span></div>` : ""}
      <div class="dialog-detail"><b>ARCHITECTURE / OPERATING CONTEXT</b><span>${escapeHTML(project.architecture)}</span></div>
      ${architectureFlow}
      ${Array.isArray(project.takeaways) && project.takeaways.length ? `<div class="dialog-detail dialog-takeaways"><b>KEY CAPABILITIES / IMPLEMENTATION</b><ul>${project.takeaways.map((item) => `<li>${escapeHTML(item)}</li>`).join("")}</ul></div>` : ""}
      <div class="tag-row">${project.tags.map((tag) => `<span>${escapeHTML(tag)}</span>`).join("")}</div>
      ${project.notice ? `<div class="dialog-notice"><b>${escapeHTML(project.noticeLabel || "DATA HANDLING /")}</b>${escapeHTML(project.notice)}</div>` : ""}
      <div class="dialog-links">
        ${project.link ? `<a class="dialog-link" href="${escapeHTML(project.link)}" ${linkAttrs}>${escapeHTML(project.linkLabel || "Open project")} <span>↗</span></a>` : ""}
        ${project.releaseLink ? `<a class="dialog-link dialog-link-secondary" href="${escapeHTML(project.releaseLink)}" ${releaseLinkAttrs}>${escapeHTML(project.releaseLinkLabel || "Browse releases")} <span>↗</span></a>` : ""}
        ${project.caseStudyLink ? `<a class="dialog-link dialog-link-case-study" href="${escapeHTML(project.caseStudyLink)}">${escapeHTML(project.caseStudyLabel || "Read engineering case study")} <span>↗</span></a>` : ""}
        ${project.demoLink ? `<a class="dialog-link" href="${escapeHTML(project.demoLink)}">${escapeHTML(project.demoLinkLabel || "Try browser demo")} <span>↗</span></a>` : ""}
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


  bindSpotlights();
  if(location.hash.startsWith("#project-")){
    requestAnimationFrame(()=>{
      const target=document.getElementById(decodeURIComponent(location.hash.slice(1)));
      target?.scrollIntoView({block:"start",behavior:reducedMotion?"auto":"smooth"});
    });
  }
})();