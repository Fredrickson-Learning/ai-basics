  /* ---------- text the course builds from other places (added by edit_copy.py) ----------
     A block made from a sentence plus built parts (the lesson list, the sample cards) used to refuse Save
     when a built part was edited. Now each built part is fenced off inside its block. Text in a built part
     that has its own home in the file (a lesson description, a card heading) gets its own edit box there,
     and saves to that home. The rest of a built part can't be typed in, so Save can't lose it. */
  /* Part headings: the course splits "Part 1. Name" into a hidden "Part 1. " plus the name, which the editor can't match to the file. In the editor, put the whole text back so it can be edited. */
  function edWholeHeads(){
    document.querySelectorAll("section.seg h2").forEach(h => {
      const v = h.querySelector(":scope > .vh");
      if(v && /^Part \d+\. $/.test(v.textContent)) h.textContent = h.textContent;
    });
  }
  const edBlockTag = /^(DIV|P|UL|OL|LI|H\d|TABLE|SECTION|DETAILS|BLOCKQUOTE)$/;
  function edInner(kids){
    const inner = document.createElement(kids.some(x => x.nodeType === 1 && edBlockTag.test(x.tagName)) ? "div" : "span");
    kids[0].before(inner); kids.forEach(x => inner.append(x));
    return inner;
  }
  function edFills(node, m, walk){
    const key = node.dataset.edKey;
    if(pending.has(key)){   // unsaved text was put back, and its built parts are already fenced
      node.querySelectorAll(".ed[data-ed-key]").forEach(x => { const k = x.dataset.edKey; if(pending.has(k)){ x.innerHTML = pending.get(k); x.classList.add("ed-dirty"); } });
      return;
    }
    const {parts, fill} = m;
    const inTag = s => s.lastIndexOf("<") > s.lastIndexOf(">");
    let html = parts[0], any = false;
    fill.forEach((f, i) => {
      if(f.trim() && !inTag(html)){ html += `<!--edf${i}-->${f}<!--/edf${i}-->`; any = true; } else html += f;
      html += parts[i + 1];
    });
    if(!any) return;
    node.innerHTML = html;
    const marks = {}; const it = document.createNodeIterator(node, NodeFilter.SHOW_COMMENT); let c;
    while((c = it.nextNode())) if(/^\/?edf\d+$/.test(c.data)) marks[c.data] = c;
    fill.forEach((f, i) => {
      const a = marks["edf" + i], b = marks["/edf" + i];
      if(!a || !b) return;
      const run = [];
      if(a.parentNode === b.parentNode) for(let x = a.nextSibling; x && x !== b; x = x.nextSibling) run.push(x);
      a.remove(); b.remove();
      run.forEach(x => {
        if(x.nodeType === 3){
          const out = document.createElement("span"); x.before(out); out.append(x);
          out.contentEditable = "false"; out.dataset.edFill = i; out.className = "ed-built";
          if(x.textContent.trim()) walk(edInner([x]));
        } else if(x.nodeType === 1){
          x.contentEditable = "false"; x.dataset.edFill = i; x.classList.add("ed-built");
          x.removeAttribute("inert"); x.querySelectorAll("[inert]").forEach(y => y.removeAttribute("inert"));
          const h = x.innerHTML.trim();
          if(h && x.childNodes.length && (byKey.has(norm(h)) || matchTpl(h))) walk(edInner([...x.childNodes]));
          else walk(x);
        }
      });
    });
  }
  // Ctrl+A selects the edit box the cursor is in, not the whole block around it
  document.addEventListener("keydown", e => {
    if(!(e.ctrlKey || e.metaKey) || e.key.toLowerCase() !== "a") return;
    const s = getSelection(), a = s && s.anchorNode;
    const n = a && (a.nodeType === 1 ? a : a.parentElement).closest(".ed");
    if(!n) return;
    e.preventDefault(); s.selectAllChildren(n);
  }, true);
  // A space typed inside a button or a <summary> (tab titles, accordion titles) would press it instead of
  // adding a space. So a space inside an edit box in one of those types the space itself.
  function edSpace(e){
    if(e.key !== " " || e.ctrlKey || e.metaKey || e.altKey) return;
    const n = e.target && e.target.nodeType === 1 ? e.target.closest(".ed") : null;
    if(!n || !n.closest("button,summary")) return;
    e.preventDefault(); e.stopPropagation();
    if(e.type === "keydown") document.execCommand("insertText", false, " ");
  }
  document.addEventListener("keydown", edSpace, true);
  document.addEventListener("keyup", edSpace, true);
  // A triple-click on a heading also selects the start of the next paragraph. Typing over that selection
  // moves the new words into the paragraph, wrapped in <font> tags, and leaves the heading empty.
  // So a selection that runs past its own line, with no words selected beyond it, is pulled back to the line's end.
  function edPull(){
    const s = getSelection(); if(!s.rangeCount || s.isCollapsed) return;
    const r = s.getRangeAt(0);
    const start = r.startContainer.nodeType === 1 ? r.startContainer : r.startContainer.parentElement;
    if(!start || !start.closest(".ed")) return;
    const line = start.closest("h1,h2,h3,h4,h5,h6,p,li");
    if(!line || !line.closest(".ed") || line.contains(r.endContainer)) return;
    const rest = document.createRange(); rest.setStart(line, line.childNodes.length); rest.setEnd(r.endContainer, r.endOffset);
    if(rest.toString().trim()) return;
    const fixed = document.createRange(); fixed.setStart(r.startContainer, r.startOffset); fixed.setEnd(line, line.childNodes.length);
    s.removeAllRanges(); s.addRange(fixed);
  }
  document.addEventListener("selectionchange", edPull);
  document.addEventListener("keydown", edPull, true);      // also just before a key lands, in case typing starts at once
  document.addEventListener("beforeinput", edPull, true);
  // for Save: swap each fenced built part for a token, so only the sentence around it is sent as changed
  function edTokens(html, fill){
    const t = document.createElement("template"); t.innerHTML = html;
    const out = fill.map((f, i) => {
      const run = [...t.content.querySelectorAll(`[data-ed-fill="${i}"]`)].filter(x => !x.parentElement || !x.parentElement.closest("[data-ed-fill]"));
      if(!run.length) return f;
      run[0].replaceWith(document.createComment("edtok" + i)); run.slice(1).forEach(x => x.remove());
      return `<!--edtok${i}-->`;
    });
    return [t.innerHTML, out];
  }
  // a retyped line can pick up <font> tags and copied-in styling from the browser; drop them and keep the words
  function edTidy(html, key){
    if(!/<font\b|\sstyle=/i.test(html)) return html;
    const t = document.createElement("template"); t.innerHTML = html;
    t.content.querySelectorAll("font").forEach(x => x.replaceWith(...x.childNodes));
    const had = String(key || "");
    t.content.querySelectorAll("[style]").forEach(x => {
      if(had.includes(`style="${x.getAttribute("style")}"`)) return;   // the course's own styling stays
      x.removeAttribute("style");
      if(x.tagName === "SPAN" && !x.attributes.length) x.replaceWith(...x.childNodes);
    });
    return t.innerHTML;
  }

