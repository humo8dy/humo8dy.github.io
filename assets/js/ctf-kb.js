(() => {
  "use strict";
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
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

  const escapeHTML = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
  const slugify = (value) => String(value).toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"");
  const manifestUrl = "/assets/data/ctf-manifest.json";
  const toast = $("#kb-toast");
  let toastTimer = 0;
  const showToast = (message) => {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 1900);
  };
  const copyText = async (value) => {
    try {
      if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText(value);
      else {
        const node = document.createElement("textarea");
        node.value = value; node.style.position="fixed"; node.style.opacity="0";
        document.body.appendChild(node); node.select();
        const ok = document.execCommand("copy"); node.remove();
        if (!ok) throw new Error("Copy unavailable");
      }
      showToast("Copied to clipboard");
    } catch (_) { showToast("Copy unavailable in this browser"); }
  };
  const flagSafe = (text) => String(text).replace(/\b(?:flag|ctf|cybertalents|htb|thm|root[\s-]?me|sae)\s*\{[^}\r\n]{0,240}\}/gi,"flag{REDACTED}");

  async function loadManifest(){
    const inline = document.getElementById("kb-inline-manifest");
    if (inline) {
      try { return JSON.parse(inline.textContent); }
      catch (_) { /* Fall through to the canonical JSON file. */ }
    }
    const response = await fetch(manifestUrl,{cache:"no-cache"});
    if(!response.ok) throw new Error("The CTF manifest could not be loaded.");
    return response.json();
  }
  const countBy = (entries,key) => entries.reduce((acc,item)=>{const value=item[key];acc[value]=(acc[value]||0)+1;return acc;},{});
  const entryMatches = (entry,query) => {
    const haystack = [entry.title,entry.category,entry.platformLabel||entry.platform,entry.difficulty,entry.summary,(entry.tags||[]).join(" "),(entry.tools||[]).join(" ")].join(" ").toLowerCase();
    return haystack.includes(query.toLowerCase());
  };
  function renderExplorer(manifest){
    const tree=$("#kb-tree"),results=$("#kb-results"),search=$("#kb-search"),categorySelect=$("#kb-category"),platformSelect=$("#kb-platform"),filters=$("#kb-filters"),count=$("#kb-visible-count"),heading=$("#kb-results-heading");
    if(!tree||!results) return;
    const entries=manifest.writeups||[];
    const categories=[...new Set(entries.map(x=>x.category))].sort((a,b)=>a.localeCompare(b));
    const platforms=[...new Set(entries.map(x=>x.platformLabel||x.platform))].sort();
    if($("#kb-stat-writeups"))$("#kb-stat-writeups").textContent=String(entries.length);
    if($("#kb-stat-categories"))$("#kb-stat-categories").textContent=String(categories.length);
    if($("#kb-stat-platforms"))$("#kb-stat-platforms").textContent=String(platforms.length);
    platformSelect.innerHTML='<option value="">All platforms</option>'+platforms.map(x=>'<option value="'+escapeHTML(x)+'">'+escapeHTML(x)+'</option>').join("");
    categorySelect.innerHTML='<option value="">All categories</option>'+categories.map(x=>'<option value="'+escapeHTML(x)+'">'+escapeHTML(x)+'</option>').join("");
    filters.innerHTML='<button type="button" class="kb-filter is-active" data-category="">All <span>'+entries.length+'</span></button>'+categories.map(x=>'<button type="button" class="kb-filter" data-category="'+escapeHTML(x)+'">'+escapeHTML(x)+' <span>0</span></button>').join("");
    let query="",selectedCategory="",selectedPlatform="";
    const visible=()=>entries.filter(x=>(!selectedCategory||x.category===selectedCategory)&&(!selectedPlatform||(x.platformLabel||x.platform)===selectedPlatform)&&entryMatches(x,query));
    const card=(entry,index)=>'<a class="kb-result" href="'+escapeHTML(entry.route)+'"><div class="kb-result-top"><span>'+escapeHTML(entry.platformLabel||entry.platform)+' / '+escapeHTML(entry.category)+'</span><span>'+String(index+1).padStart(2,"0")+'</span></div><h3>'+escapeHTML(entry.title)+'</h3><p class="kb-result-desc">'+escapeHTML(entry.summary||("A "+entry.category+" challenge write-up from the "+(entry.platformLabel||"CTF")+" collection."))+'</p><div class="kb-chips">'+(entry.difficulty?'<span class="kb-chip kb-chip-difficulty">'+escapeHTML(entry.difficulty)+'</span>':"")+(entry.points?'<span class="kb-chip">'+escapeHTML(entry.points)+' points</span>':"")+(entry.tags||[]).filter((x,index,arr)=>arr.findIndex(y=>String(y).toLowerCase()===String(x).toLowerCase())===index).filter(x=>![entry.platformLabel||entry.platform,entry.category,entry.difficulty,...(entry.tools||[])].filter(Boolean).some(value=>String(value).toLowerCase()===String(x).toLowerCase())).slice(0,3).map(x=>'<span class="kb-chip">'+escapeHTML(x)+'</span>').join("")+(entry.tools||[]).filter((x,index,arr)=>arr.findIndex(y=>String(y).toLowerCase()===String(x).toLowerCase())===index).slice(0,2).map(x=>'<span class="kb-chip kb-chip-tool">'+escapeHTML(x)+'</span>').join("")+'</div><div class="kb-result-foot"><span>STANDALONE WRITE-UP</span><b>OPEN NOTES ↗</b></div></a>';
    const draw=()=>{
      const list=visible();
      // Facet counts describe what each category chip will show after it is
      // selected, retaining the active platform and free-text search filters.
      const facetEntries=entries.filter(x=>(!selectedPlatform||(x.platformLabel||x.platform)===selectedPlatform)&&entryMatches(x,query));
      const facetCounts=countBy(facetEntries,"category");
      filters.querySelectorAll("button[data-category]").forEach(button=>{
        const value=button.dataset.category;
        const countLabel=button.querySelector("span");
        if(countLabel)countLabel.textContent=String(value?(facetCounts[value]||0):facetEntries.length);
        const zeroCount=Boolean(value&&!(facetCounts[value]||0));
        button.hidden=zeroCount;
        button.setAttribute("aria-hidden",String(zeroCount));
      });
      if(heading){
        const activeFilters=[selectedPlatform,selectedCategory].filter(Boolean);
        heading.textContent=query ? "Search results"+(activeFilters.length ? " / "+activeFilters.join(" / ") : "") : activeFilters.length ? activeFilters.join(" / ")+" write-ups" : "All write-ups";
      }
      results.innerHTML=list.length?list.map((x,i)=>card(x,i)).join(""):'<div class="kb-empty">No write-ups match this search. Try another title or category.</div>';
      count.textContent=list.length+" / "+entries.length+" WRITE-UPS";
      const platformsHtml=platforms.filter(p=>!selectedPlatform||p===selectedPlatform).map(platform=>{
        const platformEntries=list.filter(x=>(x.platformLabel||x.platform)===platform);
        if(!platformEntries.length)return "";
        const platformCategories=[...new Set(platformEntries.map(x=>x.category))].sort((a,b)=>a.localeCompare(b));
        const categoryHtml=platformCategories.filter(cat=>!selectedCategory||cat===selectedCategory).map(cat=>{
          const items=platformEntries.filter(item=>item.category===cat);
          return '<details class="kb-tree-category" open><summary>'+escapeHTML(cat)+' <span class="kb-tree-count">'+items.length+'</span></summary><div class="kb-tree-writeups">'+items.map(item=>'<a href="'+escapeHTML(item.route)+'">'+escapeHTML(item.title)+'</a>').join("")+'</div></details>';
        }).join("");
        return '<details class="kb-tree-platform" open><summary>'+escapeHTML(platform)+' <span class="kb-tree-count">'+platformEntries.length+'</span></summary>'+categoryHtml+'</details>';
      }).join("");
      tree.innerHTML='<details class="kb-tree-root" open><summary>CTFs <span class="kb-tree-count">'+list.length+'</span></summary>'+platformsHtml+'</details>';
    };
    search.addEventListener("input",()=>{query=search.value.trim();draw();});
    categorySelect.addEventListener("change",()=>{selectedCategory=categorySelect.value;filters.querySelectorAll("button").forEach(b=>b.classList.toggle("is-active",b.dataset.category===selectedCategory));draw();});
    platformSelect.addEventListener("change",()=>{selectedPlatform=platformSelect.value;draw();});
    filters.addEventListener("click",(event)=>{const button=event.target.closest("[data-category]");if(!button)return;selectedCategory=button.dataset.category;categorySelect.value=selectedCategory;filters.querySelectorAll("button").forEach(b=>b.classList.toggle("is-active",b===button));draw();});
    draw();
    const requestedParams=new URLSearchParams(location.search);
    const requestedCategory=requestedParams.get("category");
    const requestedPlatform=requestedParams.get("platform");
    if(requestedPlatform&&platforms.includes(requestedPlatform)){selectedPlatform=requestedPlatform;platformSelect.value=requestedPlatform;draw();}
    if(requestedCategory&&categories.includes(requestedCategory)){selectedCategory=requestedCategory;categorySelect.value=requestedCategory;filters.querySelectorAll("button").forEach(b=>b.classList.toggle("is-active",b.dataset.category===requestedCategory));draw();}
  }

  function resolveLink(url,entry,image=false){
    if(!url)return "#";
    const value=url.trim();
    if(value.startsWith("#"))return value;
    if(/^(https?:|mailto:)/i.test(value))return value;
    if(value.startsWith("data:")||value.startsWith("javascript:"))return "#";
    if(image){
      try{return new URL(value,new URL("/"+entry.contentPath,window.location.origin)).href;}
      catch(_){return "#";}
    }
    const sourceDir=entry.sourcePath.split("/").slice(0,-1).map(encodeURIComponent).join("/");
    const base="https://raw.githubusercontent.com/humo8dy/CTF/main/"+sourceDir+"/";
    try{
      const resolved=new URL(value,base).href;
      const relativePath=resolved.replace("https://raw.githubusercontent.com/humo8dy/CTF/main/","");
      return "https://github.com/humo8dy/CTF/blob/main/"+relativePath;
    }catch(_){return "#";}
  }
  function renderInline(text,entry){
    const slots=[];
    const hold=(html)=>{const key="@@KB_SLOT_"+slots.length+"@@";slots.push(html);return key;};
    let value=String(text);
    value=value.replace(/<img\b([^>]*)\/?>/gi,(all,attrs)=>{
      const src=attrs.match(/\bsrc\s*=\s*["']([^"']+)["']/i)?.[1];
      const alt=attrs.match(/\balt\s*=\s*["']([^"']*)["']/i)?.[1]||"Write-up image";
      return src?"!["+alt+"]("+src+")":"";
    });
    value=escapeHTML(value);
    value=value.replace(/!\[([^\]]*)\]\(([^)\s]+)(?:\s+["']([^"']*)["'])?\)/g,(_,alt,url,title)=>{
      const src=resolveLink(url,entry,true);
      return hold('<img src="'+escapeHTML(src)+'" alt="'+escapeHTML(alt)+'" loading="lazy" decoding="async"'+(title?' title="'+escapeHTML(title)+'"':"")+'>');
    });
    value=value.replace(/\[([^\]]+)\]\(([^)\s]+)(?:\s+["']([^"']*)["'])?\)/g,(_,label,url,title)=>{
      const href=resolveLink(url,entry,false),external=/^https?:/i.test(href);
      return hold('<a href="'+escapeHTML(href)+'"'+(external?' target="_blank" rel="noopener noreferrer"':"")+(title?' title="'+escapeHTML(title)+'"':"")+'>'+label+'</a>');
    });
    value=value.replace(/\x60([^\x60]+)\x60/g,(_,code)=>hold('<code>'+code+'</code>'));
    value=value.replace(/\*\*(.+?)\*\*/g,"<strong>$1</strong>").replace(/__(.+?)__/g,"<strong>$1</strong>");
    value=value.replace(/~~(.+?)~~/g,"<del>$1</del>");
    value=value.replace(/(^|[^*])\*([^*\n]+)\*(?!\*)/g,"$1<em>$2</em>");
    value=value.replace(/\bflag\{REDACTED\}/gi,(match)=>hold('<span class="redacted-flag">'+match+'</span>'));
    value=value.replace(/\[REDACTED\]/g,(match)=>hold('<span class="redacted-flag">[REDACTED]</span>'));
    return value.replace(/@@KB_SLOT_(\d+)@@/g,(_,index)=>slots[Number(index)]||"");
  }
  const languageKeywords={
    bash:"if then elif else fi for while do done case esac function in export local return sudo curl wget cat grep awk sed echo cd mkdir chmod chown python python3 php",
    python:"def class return if elif else for while import from as try except finally with lambda pass raise True False None and or not in is async await yield self",
    cpp:"include define ifdef endif int void char bool auto const static return if else for while new delete class struct public private protected using namespace std true false",
    c:"include define ifdef endif int void char bool const static return if else for while struct NULL",
    powershell:"function param begin process end if else foreach where-object get-winevent select-object write-output set-content invoke-webrequest",
    sql:"select from where union all insert into values update set delete create table drop join on as order by group having",
    javascript:"const let var function return if else for while new class import export from async await try catch throw true false null undefined",
    json:"true false null"
  };
  function highlightCode(code,language){
    const lang=(language||"").toLowerCase().replace(/[^a-z0-9+#]/g,"");
    const keywords=new Set((languageKeywords[lang]||"").split(/\s+/).filter(Boolean));
    const pattern=/(\/\*[\s\S]*?\*\/|\/\/[^\n]*|#[^\n]*|"(?:(?:\\.)|[^"\\])*"|'(?:(?:\\.)|[^'\\])*'|\x60(?:\\.)[^\x60]*\x60|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b)/g;
    let out="",last=0,match;
    while((match=pattern.exec(code))){
      out+=escapeHTML(code.slice(last,match.index));
      const token=match[0];let type="";
      if(token.startsWith("//")||token.startsWith("/*")||(token.startsWith("#")&&["python","bash","powershell"].includes(lang)))type="comment";
      else if(/^["'\x60]/.test(token))type="string";
      else if(/^\d/.test(token))type="number";
      else if(keywords.has(token))type="keyword";
      else if(/[A-Za-z_]\w*$/.test(token)&&code.slice(pattern.lastIndex).trimStart().startsWith("("))type="function";
      out+=type?'<span class="kb-tok-'+type+'">'+escapeHTML(token)+'</span>':escapeHTML(token);
      last=pattern.lastIndex;
    }
    out+=escapeHTML(code.slice(last));
    out=out.replace(/flag\{REDACTED\}/gi,'<span class="redacted-flag">flag{REDACTED}</span>');
    return out;
  }
  function renderMarkdown(markdown,entry){
    const source=flagSafe(markdown).replace(/\r/g,"");
    const lines=source.split("\n"),html=[],headings=[],codeBlocks=[],slugCounts={};
    const isFence=(line)=>/^\s*\x60{3,}/.test(line);
    const isHeading=(line)=>/^#{1,6}\s+/.test(line);
    const isTable=(i)=>i+1<lines.length&&lines[i].includes("|")&&/^\s*\|?\s*:?-{3,}/.test(lines[i+1]);
    const isBlock=(i)=>!lines[i]?.trim()||isFence(lines[i])||isHeading(lines[i])||/^\s*(?:---+|___+|\*\*\*+)\s*$/.test(lines[i])||/^\s*>/.test(lines[i])||/^\s*(?:[-*+]\s+|\d+\.\s+)/.test(lines[i])||isTable(i);
    const cells=(line)=>line.trim().replace(/^\|/,"").replace(/\|$/,"").split("|").map(x=>x.trim());
    const slugFor=(text)=>{const base=slugify(text)||"section";slugCounts[base]=(slugCounts[base]||0)+1;return slugCounts[base]>1?base+"-"+slugCounts[base]:base;};
    for(let i=0;i<lines.length;){
      const line=lines[i];
      if(!line.trim()){i++;continue;}
      if(isFence(line)){
        const language=line.trim().replace(/^\x60{3,}/,"").trim().split(/\s+/)[0]||"text";i++;const code=[];
        while(i<lines.length&&!isFence(lines[i]))code.push(lines[i++]);
        if(i<lines.length)i++;
        const raw=code.join("\n"),index=codeBlocks.push(raw)-1;
        html.push('<div class="kb-code-block"><div class="kb-code-head"><span>'+escapeHTML(language||"text")+'</span><button type="button" data-copy-code="'+index+'">COPY</button></div><pre><code>'+highlightCode(raw,language)+'</code></pre></div>');
        continue;
      }
      if(isHeading(line)){
        const m=line.match(/^(#{1,6})\s+(.+)$/),level=m[1].length,text=m[2].replace(/\s+#+\s*$/,""),id=slugFor(text),displayLevel=Math.max(2,level);
        html.push('<h'+displayLevel+' id="'+id+'">'+renderInline(text,entry)+'</h'+displayLevel+'>');
        headings.push({id,text:text.replace(/[*_\x60]/g,""),level:Math.min(Math.max(level,2),4)});
        i++;continue;
      }
      if(/^\s*(?:---+|___+|\*\*\*+)\s*$/.test(line)){html.push("<hr>");i++;continue;}
      if(isTable(i)){
        const headers=cells(lines[i]);i+=2;const rows=[];
        while(i<lines.length&&lines[i].includes("|")&&lines[i].trim()){rows.push(cells(lines[i]));i++;}
        html.push('<div class="kb-table-wrap"><table><thead><tr>'+headers.map(x=>'<th>'+renderInline(x,entry)+'</th>').join("")+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+headers.map((_,idx)=>'<td>'+renderInline(row[idx]||"",entry)+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>');
        continue;
      }
      if(/^\s*>/.test(line)){
        const quote=[];while(i<lines.length&&/^\s*>/.test(lines[i]))quote.push(lines[i++].replace(/^\s*>\s?/,""));
        const callout=quote[0]?.match(/^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$/i);
        if(callout){
          const type=callout[1].toUpperCase(),warning=["WARNING","CAUTION"].includes(type);
          html.push('<aside class="kb-callout '+(warning?'kb-callout-warning':'')+'"><div class="kb-callout-title">'+escapeHTML(type)+'</div>'+quote.slice(1).join("\n").split(/\n\s*\n/).map(p=>'<p>'+renderInline(p.replace(/\n/g," "),entry)+'</p>').join("")+'</aside>');
        }else html.push('<blockquote>'+quote.join("\n\n").split(/\n\s*\n/).map(p=>'<p>'+renderInline(p.replace(/\n/g," "),entry)+'</p>').join("")+'</blockquote>');
        continue;
      }
      if(/^\s*(?:[-*+]\s+|\d+\.\s+)/.test(line)){
        const ordered=/^\s*\d+\.\s+/.test(line),items=[],pattern=ordered?/^\s*\d+\.\s+/:/^\s*[-*+]\s+/;
        while(i<lines.length&&pattern.test(lines[i]))items.push(lines[i++].replace(pattern,""));
        const tag=ordered?"ol":"ul";html.push("<"+tag+">"+items.map(x=>"<li>"+renderInline(x,entry)+"</li>").join("")+"</"+tag+">");
        continue;
      }
      const paragraph=[line];i++;
      while(i<lines.length&&!isBlock(i))paragraph.push(lines[i++]);
      html.push("<p>"+renderInline(paragraph.join(" "),entry)+"</p>");
    }
    return {html:html.join("\n"),headings,codeBlocks};
  }
  async function renderWriteup(manifest){
    const id=document.body.dataset.writeupId,entry=(manifest.writeups||[]).find(x=>x.id===id);
    if(!entry){$("#kb-writeup-title").textContent="Write-up not found";$("#kb-markdown").innerHTML='<div class="kb-error">This write-up is not in the current manifest. <a href="/ctfs/">Return to the CTF explorer.</a></div>';return;}
    document.title=entry.title+" — "+entry.platformLabel+" / "+entry.category+" | humo8dy";
    $("#kb-writeup-title").textContent=entry.title;
    $("#kb-writeup-summary").textContent=entry.summary||("Challenge notes and technical investigation in "+entry.category+".");
    $("#kb-writeup-kicker").textContent=entry.platformLabel+" / "+entry.category;
    $("#kb-breadcrumbs").innerHTML='<a href="/">Home</a><span class="kb-crumb-sep">›</span><a href="/ctfs/">CTFs</a><span class="kb-crumb-sep">›</span><span>'+escapeHTML(entry.platformLabel)+'</span><span class="kb-crumb-sep">›</span><a href="/ctfs/?category='+encodeURIComponent(entry.category)+'">'+escapeHTML(entry.category)+'</a><span class="kb-crumb-sep">›</span><span class="kb-breadcrumb-current">'+escapeHTML(entry.title)+'</span>';
    const chips=[["PLATFORM",entry.platformLabel],["CATEGORY",entry.category]];
    if(entry.difficulty)chips.push(["DIFFICULTY",entry.difficulty]);
    if(entry.points)chips.push(["POINTS",entry.points]);
    if(entry.date)chips.push(["DATE",entry.date]);
    (entry.tags||[]).forEach(tag=>chips.push(["TAG",tag]));
    $("#kb-meta-bar").innerHTML=chips.map(x=>'<span class="kb-meta-item"><strong>'+escapeHTML(x[0])+'</strong>'+escapeHTML(x[1])+'</span>').join("");
    $("#kb-raw-link").href=entry.rawUrl;
    const ordered=[...(manifest.writeups||[])].filter(item=>(item.platformLabel||item.platform)===(entry.platformLabel||entry.platform)).sort((a,b)=>(a.category||"").localeCompare(b.category||"")||(a.title||"").localeCompare(b.title||""));
    const position=ordered.findIndex(x=>x.id===entry.id),previous=ordered[position-1],next=ordered[position+1];
    $("#kb-previous").innerHTML=previous?'<a href="'+escapeHTML(previous.route)+'">← '+escapeHTML(previous.title)+'</a>':"";
    $("#kb-next").innerHTML=next?'<a href="'+escapeHTML(next.route)+'">'+escapeHTML(next.title)+' →</a>':"";
    const markdown=$("#kb-markdown");
    let source;
    try {
      const response=await fetch("/"+entry.contentPath,{cache:"no-cache"});
      if(!response.ok)throw new Error("Markdown file not found (HTTP "+response.status+")");
      source=await response.text();
    } catch(error) {
      markdown.innerHTML='<div class="kb-error">The write-up could not be fetched — <a href="'+escapeHTML(entry.rawUrl)+'">Open the source Markdown</a>.</div>';
      console.error("[CTF KB] Markdown fetch failed:",error);
      return;
    }

    let rendered;
    try {
      rendered=renderMarkdown(source,entry);
      markdown.innerHTML=rendered.html;
    } catch(error) {
      console.error("[CTF KB] Markdown rendering failed:",error);
      markdown.innerHTML='<div class="kb-error">The Markdown was fetched, but could not be rendered. Please check the browser console.</div>';
      return;
    }

    // Bind code-copy controls independently; UI failures must not affect article rendering.
    try {
      markdown.addEventListener("click",(event)=>{
        const button=event.target.closest("[data-copy-code]");
        if(button){const index=Number(button.dataset.copyCode);if(Number.isInteger(index)&&rendered.codeBlocks[index]!=null)copyText(rendered.codeBlocks[index]);}
      });
    } catch(error) {
      console.warn("[CTF KB] Code-copy controls could not be initialized:",error);
    }

    // TOC and scroll-spy are deliberately isolated from Markdown rendering.
    try {
      const toc=$("#kb-toc-list");
      if(!toc)throw new Error("TOC container #kb-toc-list was not found");
      toc.innerHTML=rendered.headings.length?rendered.headings.map(h=>'<a href="#'+h.id+'" data-target-id="'+h.id+'" data-level="'+h.level+'">'+escapeHTML(h.text)+'</a>').join(""):'<span class="kb-muted">No section headings</span>';
      const tocLinks=$$('a[data-target-id]',toc);
      const headingNodes=rendered.headings.map(h=>document.getElementById(h.id)).filter(Boolean);
      const setActiveHeading=(id)=>{
        tocLinks.forEach(link=>{
          const active=link.dataset.targetId===id;
          link.classList.toggle("is-active",active);
          if(active)link.setAttribute("aria-current","location");
          else link.removeAttribute("aria-current");
        });
      };
      toc.addEventListener("click",(event)=>{
        const link=event.target.closest("a[data-target-id]");
        if(!link||!toc.contains(link))return;
        const target=document.getElementById(link.dataset.targetId);
        if(!target)return;
        event.preventDefault();
        target.scrollIntoView({behavior:"smooth",block:"start"});
        window.history.replaceState(null,"",window.location.pathname+window.location.search+"#"+encodeURIComponent(target.id));
        setActiveHeading(target.id);
      });
      let scrollSpyFrame=0;
      const updateActiveHeading=()=>{
        scrollSpyFrame=0;
        if(!headingNodes.length)return;
        let current=headingNodes[0];
        for(const heading of headingNodes){
          if(heading.getBoundingClientRect().top<=132)current=heading;
          else break;
        }
        setActiveHeading(current.id);
      };
      const scheduleScrollSpy=()=>{
        if(scrollSpyFrame)return;
        scrollSpyFrame=window.requestAnimationFrame(updateActiveHeading);
      };
      window.addEventListener("scroll",scheduleScrollSpy,{passive:true});
      window.addEventListener("resize",scheduleScrollSpy);
      updateActiveHeading();
    } catch(error) {
      console.warn("[CTF KB] TOC/scroll-spy initialization failed; article remains available:",error);
    }
  }
  document.addEventListener("DOMContentLoaded",()=>{
    const isWriteup=document.body.hasAttribute("data-writeup-id");
    loadManifest().then(manifest=>isWriteup?renderWriteup(manifest):renderExplorer(manifest)).catch(error=>{
      const target=$("#kb-results")||$("#kb-markdown");if(target)target.innerHTML='<div class="kb-error">'+escapeHTML(error.message)+'</div>';
    });
  });
})();