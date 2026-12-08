"""Builds new-look/style-guide.html: the course page plus a script that shows one real example of every block type.
Run after the course changes:  python make_style_guide.py   (local only, never pushed)"""
from pathlib import Path
HERE = Path(__file__).resolve().parent
src = (HERE / "course" / "index.html").read_text(encoding="utf-8")
src = src.replace('src="img/', 'src="course/img/').replace('href="files/', 'href="course/files/').replace("url(img/", "url(course/img/")
NOTES = {
 "h": ["Part heading", "Starts each numbered part of a lesson. Large heading in the heading font, with the 'why' line under it when one is set."],
 "sh": ["Small heading", "Names one idea inside a part. Smaller than the part heading. Sits above the text it names, and moves into the colour band when an activity follows."],
 "p": ["Paragraph", "Plain body text in Corbel. Can hold bold words, links and bullet lists."],
 "statement": ["Key statement", "The one-line takeaway that closes a part. A part check shows it as its summary."],
 "note": ["Note", "A short box for a warning, a tip or an 'Easy to mix up' point. Tips and common questions get their own icon and tint."],
 "note:plain": ["Note (plain)", "A short sky box with round corners, for one point the learner should not miss."],
 "note:faq": ["Common question note", "Sky box with a ? icon and the label Common question. Used for the Easy to mix up points and other questions learners ask."],
 "note:tip": ["Tip note", "A sky note with a lightbulb and the label Tip. Same box as the other notes; only the icon and label differ."],
 "frd:job": ["Job aid callout", "A Fredrickson callout that points to a job aid, with a document badge and Notion page or PDF to print."],
 "table:explore": ["Step explorer", "A table where each row opens its own panel, with a Show all view."],
 "vis:pair": ["Picture row (pair)", "Two pictures side by side, each with a name and one line."],
 "vis:three": ["Picture row (three)", "Three pictures in a row, each with a name and one line."],
 "vis:both": ["Picture row (both)", "Two pictures with a sign between them, no fill."],
 "process:tabs": ["Steps as tabs", "Steps shown as tabs with a picture beside each."],
 "frd": ["Fredrickson callout", "Marks Fredrickson's own rules or a pointer to a Fredrickson job aid. The label sits outside the text."],
 "table": ["Table", "Rows and columns. The first column is bold unless the table is plain. With 'explore' set it becomes the step explorer."],
 "tabs": ["Tabs", "Click a tab to see one view at a time. Selected and hover tabs are pills."],
 "acc": ["Accordion", "One click-to-open row for detail most learners don't need."],
 "accs": ["Accordion group", "Several click-to-open rows in one box. The first row starts open."],
 "kc": ["Knowledge check", "End-of-lesson question. Counts toward the lesson score."],
 "pcheck": ["\"Do you already do this?\" question", "One question at the top of a part. The feedback says whether to skip or read the part. Does not count toward a score, so it is not a knowledge check."],
 "pq": ["Practice question", "A your-turn question inside a part. Sits on the mint band. Does not count toward a score."],
 "practice": ["Practice activity", "A hands-on activity on the mint band."],
 "sort": ["Sort activity", "Drag each card to a pile, or select a pile. On the mint band."],
 "score": ["Score box", "Shows the lesson score after the knowledge checks. It stays empty until a learner answers them, so there is nothing to draw here."],
 "cards": ["Match activity", "Select a term, then select its definition. Used for the key terms of a lesson."],
 "process": ["Steps", "An ordered list of steps with a Start button to move through them."],
 "ladder": ["Ladder", "Levels of one thing, least to most, each with an example."],
 "compare": ["Comparison table", "Columns of options against rows of questions. A '+' marks a cell that is a yes."],
 "branch": ["Branching scenario", "A choice with consequences, and a debrief after each pick."],
 "write": ["Write activity", "Learner types an answer, then compares it with a model answer."],
 "split": ["Scenario box", "Introduces Dana and the task she works through, with the steps of her scenario under it."],
 "flow": ["Flowchart", "Questions that lead to an answer. Sits on the mint band."],
 "vis": ["Picture row", "Small filled pictures, each with a name and one line."],
 "filemap": ["File map", "Two groups of ways to give the AI files, each option with a picture."],
 "appq": ["App comparison", "Questions down the side, apps across the top. Click a question to open its row."],
 "brief": ["Brief builder", "Builds a brief for an agent from the learner's choices."],
 "sim": ["Simulation", "A practice run of an app screen."],
 "ci": ["Custom instructions step", "The new custom-instruction lines for this lesson, plus the setup list so far."],
 "end": ["Lesson end", "The wrap-up text and the Finish button."],
 "html": ["Custom block", "A block written directly in HTML, such as a diagram or picture."],
 "setupend": ["Setup list end", "Shows the setup list after a lesson."],
 "gate": ["Part gate", "Not shown. It splits the lesson into parts; each part opens after the one before."],
}
script = r"""
<script>
(function(){
  const NOTES = %s;
  const seen = {}, order = [];
  const vkey = b => {
    const h = String(b.html || b.text || "");
    if(b.t === "note"){ if(/^\s*\[(unconfirmed|needs)/.test(h)) return null; if(/^\s*<b>Check early steps most carefully/.test(h)) return "note:tip"; if(/^\s*<b>(Easy to mix up|Same word, different meaning|Agent or agentic AI\?|Is the AI learning from you\?)/.test(h)) return "note:faq"; return "note:plain"; }
    if(b.t === "frd") return b.kind === "job" ? "frd:job" : "frd";
    if(b.t === "table") return b.explore ? "table:explore" : "table";
    if(b.t === "vis") return "vis:" + (b.layout || "pair");
    if(b.t === "process") return b.tabs ? "process:tabs" : "process";
    return b.t;
  };
  LESSONS.forEach((ls, n) => ls.blocks.forEach((b, i) => { const k = vkey(b); if(!k) return; if(!seen[k]){ seen[k] = {b, n, ls, count: 0}; order.push(k); } seen[k].count++; }));
  document.title = "Course style guide";
  LESSONS.forEach(ls => ls.blocks.forEach((b, i) => { if(b.t !== "pcheck") return; for(let j = i + 1; j < ls.blocks.length && ls.blocks[j].t !== "h"; j++) if(ls.blocks[j].t === "statement") b.sum = ls.blocks[j].text; }));
  const root = el("div");
  const head = el("div","lesson-head"), hero = el("div","stack hero");
  hero.append(el("p","eyebrow","Style guide, local only"), el("h1",null,"Course style guide"), el("p","lede","One real example of every kind of block in the course, as it looks now, with what it is for. The number under each name is how many times the course uses it."));
  head.append(hero); root.append(head);
  const body = el("div","stack"); body.style.cssText = "max-width:880px;margin:0 auto;padding:24px 20px";
  const ctx = { interactives: [], checks: [], scoreEls: [], pfold: [], last: false, lesson: 0, heads: [], root };
  order.forEach(t => {
    const s = seen[t], note = NOTES[t] || NOTES[t.split(":")[0]] || [t, "No description yet."];
    const sec = document.createElement("section"); sec.style.cssText = "margin:0 0 80px";
    const h = el("h2",null,note[0]); h.style.margin = "4px 0 6px"; sec.append(h);
    const d = el("p",null,note[1]); sec.append(d);
    const u = el("p",null,`Used ${s.count} time${s.count>1?"s":""}. Example from Lesson ${s.n+1}.`); u.textContent += ` Code name: ${t}.`; u.style.cssText = "font-size:14px;opacity:.7;margin:4px 0 0"; sec.append(u);
    const tag = el("p",null,"Example"); tag.style.cssText = "margin:18px 0 0;display:inline-block;padding:4px 14px;border-radius:10px 10px 0 0;background:#5E7377;color:#fff;font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase"; sec.append(tag);
    const demo = document.createElement("div"); demo.style.cssText = "border:2px solid #5E7377;border-radius:0 16px 16px 16px;padding:28px;overflow:hidden;background:#fff";
    try{ ctx.heads = [{text: "Part 1. Example part"}]; const node = renderBlock(s.b, ctx, 0, s.n); if(node) demo.append(node); else demo.append(el("p",null,"(Not shown to learners.)")); }
    catch(e){ demo.append(el("p",null,"(This block needs its lesson around it to show, so it is not drawn here.)")); }
    sec.append(demo); body.append(sec);
  });
  root.append(body);
  app.replaceChildren(root);
  window.scrollTo(0,0);
})();
</script>
""" % __import__("json").dumps(NOTES)
(HERE / "style-guide.html").write_text(src + script, encoding="utf-8")
print("wrote style-guide.html")
