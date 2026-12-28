(() => {
 "use strict";
 const reducedMotion=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
 const $=(selector,root=document)=>root.querySelector(selector),$$=(selector,root=document)=>Array.from(root.querySelectorAll(selector));
 document.documentElement.classList.add("js");
 const year=$("#year");if(year)year.textContent=new Date().getFullYear();
 const menuToggle=$(".menu-toggle"),nav=$("#primary-nav");
 const closeMenu=()=>{if(!menuToggle||!nav)return;menuToggle.setAttribute("aria-expanded","false");menuToggle.setAttribute("aria-label","Open navigation");nav.classList.remove("is-open");};
 if(menuToggle&&nav){
   menuToggle.addEventListener("click",()=>{const open=menuToggle.getAttribute("aria-expanded")!=="true";menuToggle.setAttribute("aria-expanded",String(open));menuToggle.setAttribute("aria-label",open?"Close navigation":"Open navigation");nav.classList.toggle("is-open",open);});
   $$("a",nav).forEach(link=>link.addEventListener("click",closeMenu));
   document.addEventListener("keydown",event=>{if(event.key==="Escape")closeMenu();});
   document.addEventListener("click",event=>{if(nav.classList.contains("is-open")&&!nav.contains(event.target)&&!menuToggle.contains(event.target))closeMenu();});
 }
 const observer=("IntersectionObserver"in window&&!reducedMotion)?new IntersectionObserver((entries,activeObserver)=>{entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add("is-visible");activeObserver.unobserve(entry.target);}});},{threshold:.12,rootMargin:"0px 0px -35px 0px"}):null;
 $$(".reveal").forEach(element=>{if(!observer||reducedMotion)element.classList.add("is-visible");else observer.observe(element);});
 if(!reducedMotion&&window.matchMedia("(hover: hover) and (pointer: fine)").matches){
   $$("[data-spotlight]").forEach(card=>{
     if(card.dataset.spotlightReady)return;card.dataset.spotlightReady="true";
     card.addEventListener("pointermove",event=>{const rect=card.getBoundingClientRect();card.style.setProperty("--spot-x",(event.clientX-rect.left)+"px");card.style.setProperty("--spot-y",(event.clientY-rect.top)+"px");if(!card.classList.contains("project-card"))return;const rx=((event.clientY-rect.top)/rect.height-.5)*-2.2,ry=((event.clientX-rect.left)/rect.width-.5)*2.2;card.style.transform="perspective(900px) rotateX("+rx+"deg) rotateY("+ry+"deg) translateY(-2px)";},{passive:true});
     card.addEventListener("pointerleave",()=>{card.style.removeProperty("transform");card.style.setProperty("--spot-x","50%");card.style.setProperty("--spot-y","50%");});
   });
 }
 const progress=$("#scroll-progress"),backToTop=$("#back-to-top");let scheduled=false;
 const updateScroll=()=>{const max=document.documentElement.scrollHeight-window.innerHeight;if(progress)progress.style.width=(max>0?Math.min(100,window.scrollY/max*100):0)+"%";if(backToTop)backToTop.classList.toggle("is-visible",window.scrollY>640);scheduled=false;};
 window.addEventListener("scroll",()=>{if(scheduled)return;scheduled=true;requestAnimationFrame(updateScroll);},{passive:true});updateScroll();
 backToTop?.addEventListener("click",()=>window.scrollTo({top:0,behavior:reducedMotion?"auto":"smooth"}));
 const dialog=$("#command-dialog"),trigger=$("#command-trigger"),close=$("#command-close"),search=$("#command-search"),items=$("#command-items");
 const filterItems=query=>{$$("#command-items a").forEach(item=>{item.hidden=!item.textContent.toLowerCase().includes(query.toLowerCase());});};
 const openDialog=()=>{if(!dialog?.showModal)return;dialog.showModal();if(search){search.value="";filterItems("");setTimeout(()=>search.focus(),0);}};
 trigger?.addEventListener("click",openDialog);close?.addEventListener("click",()=>dialog?.close());search?.addEventListener("input",()=>filterItems(search.value));items?.addEventListener("click",event=>{if(event.target.closest("a"))dialog?.close();});
 document.addEventListener("keydown",event=>{if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==="k"){event.preventDefault();if(dialog?.open)dialog.close();else openDialog();}if(dialog?.open&&event.key==="Enter"){const first=$$("#command-items a").find(item=>!item.hidden);if(first){event.preventDefault();first.click();}}});
 dialog?.addEventListener("click",event=>{if(event.target===dialog)dialog.close();});dialog?.addEventListener("close",()=>trigger?.focus());
})();