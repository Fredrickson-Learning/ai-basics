  /* ---------- reorder and comment (added by edit_copy.py, Dec 7, 2026) ----------
     Three modes in the bar: Edit text (as before), Reorder and Comment.
     Reorder: drag a lesson block (a paragraph, box, picture, activity or heading) to a new place, or use Up and Down.
       Each move saves at once to LESSONS[n].blocks in the copy and reloads the page. Undo move puts the last move back.
       Bullets inside a text box drag too; those are text changes, so Save keeps them.
     Comment: select any part of the page, or select some words, and type a comment for Claude.
       Comments go in rewrite-requests.json beside this editor, with the marks. */

  // Tag each lesson block the page draws with data-ed-blk="lesson:index" (its place in LESSONS[lesson].blocks).
  const edRender = window.renderBlock;
  window.renderBlock = function(b, ctx, seg, n){
    const node = edRender.apply(this, arguments);
    if(node && n >= 0 && LESSONS[n]){
      const i = LESSONS[n].blocks.indexOf(b);
      if(i >= 0){
        const tops = node.nodeType === 11 ? [...node.children] : [node];
        tops.forEach((c, k) => { if(c.dataset){ c.dataset.edBlk = n + ":" + i; if(k) c.dataset.edBlkMore = "1"; } });
      }
    }
    return node;
  };

  let edMode = sessionStorage.getItem("ed-mode") || "text";
  const modeBox = el("span","ed-modes");
  modeBox.innerHTML = [["text","Edit text"],["move","Reorder"],["comment","Comment"],["preview","Preview"]]
    .map(([k, t]) => `<button type="button" class="ed-btn ed-mode" data-mode="${k}" aria-pressed="false">${t}</button>`).join("");
  const undoBtn = el("button","ed-btn","Undo move"); undoBtn.type = "button"; undoBtn.hidden = !sessionStorage.getItem("ed-undo");
  st.before(modeBox, undoBtn);

  const hint = {
    text: "",
    move: "Drag a block to a new place, or use Up and Down. Each move saves at once.",
    comment: "Select any part of the page, or select some words, to leave Claude a comment.",
    preview: "Preview: the page as learners see it. Buttons and links work. Select Edit text to go back."
  };
  // Preview: the base editor stops every link, button and label click inside an editable box. So in Preview the boxes lose their "ed" class
  // (and get it back on leaving), and downloads, links and answer choices work as they do for a learner.
  let edStash = [];
  function applyMode(){
    edStash.forEach(n => n.classList.add("ed")); edStash = [];
    document.body.classList.toggle("ed-move", edMode === "move");
    document.body.classList.toggle("ed-comment", edMode === "comment");
    document.body.classList.toggle("ed-preview", edMode === "preview");
    modeBox.querySelectorAll("[data-mode]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.mode === edMode)));
    document.querySelectorAll(".ed").forEach(n => { n.contentEditable = edMode === "text" ? "true" : "false"; });
    if(edMode === "preview"){ edStash = [...document.querySelectorAll(".ed")]; edStash.forEach(n => n.classList.remove("ed")); }
    document.querySelectorAll("[data-ed-blk]").forEach(n => { n.draggable = edMode === "move" && !n.dataset.edBlkMore; });
    document.querySelectorAll(".ed li").forEach(li => { li.draggable = edMode === "move"; });
    moveBox.hidden = true; line.hidden = true;
    document.querySelectorAll(".ed-hover").forEach(x => x.classList.remove("ed-hover"));
    showComments();
    if(edMode === "text") status(); else st.textContent = hint[edMode];
  }
  modeBox.addEventListener("click", e => {
    const b = e.target.closest("[data-mode]"); if(!b) return;
    const m = b.dataset.mode;
    if(m === "move" && pending.size){ status("Save or discard your text changes first. Then select Reorder."); return; }
    const was = edMode; edMode = m; sessionStorage.setItem("ed-mode", m); applyMode();
    if((was === "preview" || m === "preview") && document.querySelector("#app .ck")){ if(typeof ck !== "undefined" && ck) ck.step = -1; window.renderCheck(); applyMode(); }
  });
  modeBox.addEventListener("mousedown", e => e.preventDefault());

  // In Reorder and Comment, a click never opens a link, presses a course button or types.
  const inEditorUi = x => x.closest && x.closest("#ed-bar, #ed-markpanel, .ed-movebox");
  document.addEventListener("click", e => {
    if(edMode === "text" || edMode === "preview" || inEditorUi(e.target)) return;
    e.preventDefault(); e.stopPropagation();
    if(edMode === "comment") commentStart(e.target);
  }, true);

  /* ----- Reorder ----- */
  // The outermost tagged block around a spot. A small heading the page moved into the band below it moves with that band.
  function blockOf(x){
    let t = x && x.closest ? x.closest("[data-ed-blk]") : null;
    while(t && t.parentElement && t.parentElement.closest("[data-ed-blk]")) t = t.parentElement.closest("[data-ed-blk]");
    if(t && t.dataset.edBlkMore){ const first = document.querySelector(`[data-ed-blk="${t.dataset.edBlk}"]:not([data-ed-blk-more])`); if(first) t = first; }
    return t;
  }
  function groupOf(t){
    const [lesson, idx] = t.dataset.edBlk.split(":").map(Number);
    const inner = t.querySelector("[data-ed-blk]");
    const lead = inner && inner.dataset.edBlk === lesson + ":" + (idx - 1);
    return {lesson, from: lead ? idx - 1 : idx, count: lead ? 2 : 1};
  }
  const tops = () => [...document.querySelectorAll("[data-ed-blk]:not([data-ed-blk-more])")].filter(t => blockOf(t) === t);

  async function sendMove(body){
    status("Moving…");
    const r = await fetch("/__editor/move", {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify(body)})
      .then(x => x.json()).catch(() => ({ok:false, error:"The editor stopped running. Ask Claude to restart it."}));
    if(!r.ok){ status("Not moved. " + r.error); alert("Not moved. " + r.error); return; }
    if(r.same){ applyMode(); return; }
    sessionStorage.setItem("ed-scroll", String(scrollY));
    sessionStorage.setItem("ed-msg", body.undo ? "Move undone." : "Moved and saved to the new-look copy.");
    if(body.undo) sessionStorage.removeItem("ed-undo"); else sessionStorage.setItem("ed-undo", "1");
    location.reload();
  }
  undoBtn.addEventListener("click", () => sendMove({undo: true}));

  const line = el("div","ed-dropline"); line.hidden = true; document.body.append(line);
  const moveBox = el("div","ed-movebox"); moveBox.hidden = true;
  moveBox.innerHTML = `<button type="button" data-dir="-1" title="Move this block above the one before it">↑ Up</button><button type="button" data-dir="1" title="Move this block below the one after it">↓ Down</button>`;
  document.body.append(moveBox);
  let boxFor = null;
  document.addEventListener("mouseover", e => {
    if(edMode === "comment"){
      if(inEditorUi(e.target)) return;
      document.querySelectorAll(".ed-hover").forEach(x => x.classList.remove("ed-hover"));
      const t = commentTarget(e.target); if(t) t.classList.add("ed-hover");
      return;
    }
    if(edMode !== "move" || inEditorUi(e.target) || dragging) return;
    const t = blockOf(e.target); if(!t || t === boxFor) return;
    boxFor = t;
    const r = t.getBoundingClientRect();
    moveBox.style.top = (scrollY + r.top - 4) + "px"; moveBox.style.left = (scrollX + r.right - 150) + "px";
    moveBox.hidden = false;
  });
  moveBox.addEventListener("click", e => {
    const b = e.target.closest("[data-dir]"); if(!b || !boxFor) return;
    const list = tops(), k = list.indexOf(boxFor), g = groupOf(boxFor);
    const nb = list[k + (+b.dataset.dir)];
    if(!nb){ status(+b.dataset.dir < 0 ? "This is the first block in the lesson." : "This is the last block in the lesson."); return; }
    const ng = groupOf(nb);
    sendMove({lesson: g.lesson, from: g.from, count: g.count, to: +b.dataset.dir < 0 ? ng.from : ng.from + ng.count});
  });

  let dragging = null;
  document.addEventListener("dragstart", e => {
    if(edMode !== "move") return;
    const li = e.target.closest && e.target.closest(".ed li");
    if(li && e.target === li){ dragging = {li}; e.dataTransfer.effectAllowed = "move"; e.dataTransfer.setData("text/plain", "li"); return; }
    const t = blockOf(e.target); if(!t){ e.preventDefault(); return; }
    dragging = {t, g: groupOf(t)}; moveBox.hidden = true;
    e.dataTransfer.effectAllowed = "move"; e.dataTransfer.setData("text/plain", "block");
    t.classList.add("ed-dragging");
  });
  function showLine(r, before){
    line.style.top = (scrollY + (before ? r.top - 8 : r.bottom + 4)) + "px";
    line.style.left = (scrollX + r.left) + "px"; line.style.width = r.width + "px"; line.hidden = false;
  }
  document.addEventListener("dragover", e => {
    if(!dragging) return;
    if(dragging.li){
      const over = e.target.closest && e.target.closest("li");
      if(!over || over.parentElement !== dragging.li.parentElement) return;
      e.preventDefault();
      const r = over.getBoundingClientRect(); dragging.before = e.clientY < r.top + r.height / 2; dragging.over = over;
      showLine(r, dragging.before); return;
    }
    const t = blockOf(e.target); if(!t) return;
    const g = groupOf(t); if(g.lesson !== dragging.g.lesson) return;
    e.preventDefault();
    const r = t.getBoundingClientRect(); const before = e.clientY < r.top + r.height / 2;
    dragging.to = before ? g.from : g.from + g.count;
    showLine(r, before);
  });
  document.addEventListener("drop", e => {
    if(!dragging) return;
    e.preventDefault(); line.hidden = true;
    const d = dragging; dragging = null;
    if(d.li){
      if(!d.over || d.over === d.li) return;
      const box = d.li.closest(".ed");
      d.over[d.before ? "before" : "after"](d.li);
      // Record the text as Edit text mode would see it: no drag or lock attributes from Reorder mode.
      document.querySelectorAll(".ed").forEach(n => { n.contentEditable = "true"; });
      box.querySelectorAll("li").forEach(x => x.removeAttribute("draggable"));
      box.dispatchEvent(new Event("input", {bubbles: true}));
      applyMode();
      status(`${pending.size} unsaved ${pending.size === 1 ? "change" : "changes"}. Select Save to keep the new bullet order.`);
      return;
    }
    d.t.classList.remove("ed-dragging");
    if(d.to == null) return;
    sendMove({lesson: d.g.lesson, from: d.g.from, count: d.g.count, to: d.to});
  });
  document.addEventListener("dragend", () => {
    line.hidden = true;
    if(dragging && dragging.t) dragging.t.classList.remove("ed-dragging");
    dragging = null;
  });

  /* ----- Comment ----- */
  const COMMENT_SEL = "img, figure, li, p, h1, h2, h3, h4, td, th, blockquote, .opt, .btn, button, label, summary";
  function commentTarget(x){
    if(!x || !x.closest || !x.closest("#app")) return null;
    return x.closest(COMMENT_SEL) || blockOf(x) || null;
  }
  const snippetOf = t => {
    const img = t.tagName === "IMG" ? t : t.querySelector && !t.textContent.trim() && t.querySelector("img");
    if(img) return "[picture] " + (img.alt || img.getAttribute("src").split("/").pop());
    return t.textContent.replace(/\s+/g, " ").trim().slice(0, 400) || `[${t.tagName.toLowerCase()} with no text]`;
  };
  const partOf = t => {
    const hs = [...document.querySelectorAll("#app h2")].filter(h => h.compareDocumentPosition(t) & Node.DOCUMENT_POSITION_FOLLOWING);
    const h = hs.pop(); return h ? h.textContent.replace(/\s+/g, " ").trim() : "";
  };
  function commentStart(x){
    const s = getSelection(); const picked = s ? s.toString().replace(/\s+/g, " ").trim() : "";
    const t = commentTarget(x); if(!t && !picked) return;
    const blk = t && blockOf(t);
    const text = picked || snippetOf(t);
    const part = t ? partOf(t) : "";
    panel.innerHTML = "";
    const quote = el("blockquote","ed-quote"); quote.textContent = text.length > 300 ? text.slice(0, 300) + "…" : text;
    const lbl = el("label","ed-q","Your comment for Claude");
    const note = document.createElement("textarea"); note.rows = 4; note.placeholder = "For example: move this above the table, or this picture feels too busy";
    lbl.append(note);
    const ok = el("button","ed-btn ed-primary","Add comment"); ok.type = "button";
    const no = el("button","ed-btn","Cancel"); no.type = "button";
    const row = el("div","ed-row"); row.append(ok, no);
    panel.append(el("p","ed-q","<b>Comment for Claude</b>"), el("p","ed-hint", part ? "In " + part : where()), quote, lbl, row);
    panel.hidden = false; note.focus();
    no.onclick = () => { panel.hidden = true; };
    ok.onclick = async () => {
      if(!note.value.trim()){ note.focus(); note.placeholder = "Type your comment first."; return; }
      const r = await sendMark({ kind: "comment", text, note: note.value, where: where(), part, blk: blk ? blk.dataset.edBlk : "",
        box: blk ? blk.textContent.replace(/\s+/g, " ").trim().slice(0, 400) : "" });
      panel.hidden = true;
      st.textContent = r.ok ? "Comment saved. When you're done, tell Claude: work through my editor comments." : "Not saved. " + r.error;
      if(r.ok && s) s.removeAllRanges();
    };
  }
  // Show where comments sit: the block they name, or the small part whose text they quote.
  function showComments(){
    document.querySelectorAll(".ed-commented").forEach(n => n.classList.remove("ed-commented"));
    if(edMode !== "comment") return;   // only in Comment mode, so the class never ends up in saved text
    marks.filter(m => m.kind === "comment").forEach(m => {
      let hit = null;
      document.querySelectorAll("#app " + COMMENT_SEL.split(", ").join(", #app ")).forEach(n => {
        if(!hit && snippetOf(n) === m.text) hit = n;
      });
      if(!hit && m.blk) hit = document.querySelector(`[data-ed-blk="${m.blk}"]`);
      if(hit) hit.classList.add("ed-commented");
    });
  }
  const edShowMarks = showMarks;
  showMarks = function(){ edShowMarks(); showComments(); };

  function edAfterRoute(){ boxFor = null; applyMode(); }

  /* ---------- Skill Check: every question and answer on one page ---------- */
  // The check shows one question at a time and builds each screen in code, so the editor shows them all at once instead.
  // Each line is the same text the learner sees, so the editor matches it to the page's source and lets you type in it.
  const edRenderCheck = window.renderCheck;
  window.renderCheck = function(){
    const prev = edMode === "preview";   // Preview shows the real Skill Check, one question at a time
    if(!prev && typeof ck !== "undefined" && ck) ck.step = -1;
    edRenderCheck();
    const root = document.querySelector("#app .ck"); if(prev || !root || root.querySelector(".ed-ckview")) return;
    const box = el("div", "ed-ckview stack");
    const lab2 = t => el("p", "ed-label", t);
    box.append(el("h2", null, "Questions and answers"),
      lab2("Editor view: every question and answer at once. Learners see one question at a time. You can change the words. The scores, the order and which answer scores what are set in code. To change those, leave Claude a comment."));
    CK_STEPS.forEach((st, i) => {
      const c = el("div", "ed-ckq"); c.style.cssText = "border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin-top:14px;background:var(--surface)";
      c.append(el("p", "eyebrow ed-label", `Question ${i + 1} of ${CK_STEPS.length}`), el("p", "q", st.q));
      if(st.hint) c.append(el("p", null, st.hint));
      box.append(c);
      const add = (items, note) => { const ul = el("ul", "list"); items.forEach(t => ul.append(el("li", null, t))); if(note) c.append(lab2(note)); c.append(ul); };
      if(st.kind === "tool"){
        add(CK_APPS, "Apps to choose from");
        Object.entries(CK_PLACES).forEach(([app, places]) => add(places, `Places in ${app}, shown under that app`));
      } else if(st.kind === "setup") add(CK_SETUP_ORDER.map(k => CK_SETUP[k]), "Choices, in the order learners see them");
      else if(st.kind === "first") add(CK_FIRST.map(o => o[0]), "Choices, in the order learners see them");
      else if(st.kind === "freq") add(CK_FREQ, "Choices, in the order learners see them");
      else if(st.opts) add(st.opts.map(o => o[0]), st.multi ? "Choices (learners check all that apply)" : "Choices, in the order learners see them");
    });
    root.append(box);
    bind();
  };

