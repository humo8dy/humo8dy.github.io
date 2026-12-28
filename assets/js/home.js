(() => {
 "use strict";
 const data=window.PORTFOLIO_DATA||{focus:{},projects:[]};
 const $=(selector,root=document)=>root.querySelector(selector),$$=(selector,root=document)=>Array.from(root.querySelectorAll(selector));
 const escapeHTML=value=>String(value??"").replace(/[&<>"']/g,char=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
 const consolePanel=$("#focus-panel"),focusTabs=$$(".console-tab");
 const renderFocus=key=>{
   const item=data.focus[key];if(!item||!consolePanel)return;
   focusTabs.forEach(tab=>{const active=tab.dataset.focus===key;tab.classList.toggle("is-active",active);tab.setAttribute("aria-selected",String(active));tab.tabIndex=active?0:-1;});
   consolePanel.setAttribute("aria-labelledby",focusTabs.find(tab=>tab.dataset.focus===key)?.id||"tab-core");
   consolePanel.innerHTML='<span class="output-label">'+escapeHTML(item.label)+'</span><h2>'+escapeHTML(item.title)+'</h2><p>'+escapeHTML(item.body)+'</p><div class="console-tags">'+item.tags.map(tag=>'<span>'+escapeHTML(tag)+'</span>').join("")+'</div>';
 };
 focusTabs.forEach((tab,index)=>{
   tab.addEventListener("click",()=>renderFocus(tab.dataset.focus));
   tab.addEventListener("keydown",event=>{if(!["ArrowRight","ArrowLeft"].includes(event.key))return;event.preventDefault();const next=(index+(event.key==="ArrowRight"?1:-1)+focusTabs.length)%focusTabs.length;focusTabs[next].focus();renderFocus(focusTabs[next].dataset.focus);});
 });
 const root=$("#home-featured-projects");
 // Three real project cards are server-rendered in index.html, so they appear immediately
 // and remain visible if optional data scripts or remote services are unavailable.
 if(!root || root.children.length || root.dataset.staticFallback==="true") return;
 const featuredIds=["sccp-gt-inspector","cybertalents-ctf","root-me-ctf"];
 const selected=featuredIds.map(id=>data.projects.find(project=>project.id===id)).filter(Boolean);
 if(!selected.length) return;
 root.innerHTML=selected.map(project=>{
   const tags=(project.tags||[]).slice(0,4).map(tag=>'<span>'+escapeHTML(tag)+'</span>').join("");
   const badge=project.badge?'<span class="project-badge">'+escapeHTML(project.badge)+'</span>':"";
   const href="/projects/#project-"+encodeURIComponent(project.id);
   return '<article class="project-card home-project-card spotlight reveal" data-spotlight><div class="project-meta"><span>'+escapeHTML(project.eyebrow||"SELECTED PROJECT")+'</span><span class="project-accent">FEATURED</span></div><div class="project-card-identity"><span class="project-type" aria-hidden="true">'+escapeHTML(project.symbol||"01")+'</span><span class="project-domain">'+escapeHTML(project.type||"")+'</span>'+badge+'</div><h3>'+escapeHTML(project.title)+'</h3><p>'+escapeHTML(project.summary)+'</p><div class="tag-row">'+tags+'</div><div class="project-actions"><a class="project-action-button project-open" href="'+escapeHTML(href)+'">Explore project <span>↗</span></a></div></article>';
 }).join("");
})();