"""Builds new-look/style-guide.html: the course page plus a script that shows one real example of every block type.
Run after the course changes:  python make_style_guide.py   Commit the script and the page together."""
import json
import re
from pathlib import Path
HERE = Path(__file__).resolve().parent
src = (HERE.parent / "preview.html").read_text(encoding="utf-8")   # the working copy of the course, at the repo root
src = src.replace('<meta name="robots" content="noindex,nofollow">', "")   # the working copy's noindex tag stays out of the public style guide

# The style guide is a public page, and preview.html will hold the test LRS endpoint, key and secret.
# Empty them in the guide so it never sends a record and never carries the key.
# Each field must be one double-quoted value on its own line, with only a comma and a // comment after it.
# Then stop if an old value still appears anywhere in the guide, such as in a comment. Stopping writes nothing.
m = re.search(r"const XAPI = \{.*?\n\};", src, re.S)
if not m:
    raise SystemExit("make_style_guide.py: 'const XAPI = {' not found in preview.html, so the LRS values can't be emptied. Nothing was written.")
xapi = m.group(0)
old_values = []
for field in ("endpoint", "key", "secret"):
    field_re = re.compile(r'(\n[ \t]*' + field + r':[ \t]*)"((?:[^"\\]|\\.)*)"(?=[ \t]*,?[ \t]*(?://[^\n]*)?\n)')
    found = field_re.findall(xapi)
    if len(found) != 1:
        raise SystemExit(f"make_style_guide.py: XAPI field '{field}' is not one double-quoted value on its own line in preview.html, so it can't be emptied. Nothing was written.")
    if found[0][1]:
        old_values.append((field, found[0][1]))
    xapi = field_re.sub(r'\1""', xapi)
src = src[:m.start()] + xapi + src[m.end():]
for field, value in old_values:
    if value in src:
        raise SystemExit(f"make_style_guide.py: the XAPI {field} value is still in the guide outside the XAPI {field} line (a comment or a second copy in preview.html). Remove it there. Nothing was written.")

src = (src.replace('src="img/', 'src="../img/').replace("src='img/", "src='../img/")
          .replace('href="files/', 'href="../files/').replace("url(img/", "url(../img/")
          .replace("i.src = `img/", "i.src = `../img/"))

# Each block: [name, what it is, use it when]
NOTES = {
 "h": ["Part heading", "Starts each numbered part of a lesson, with an optional line under it that says why the part matters.", "Use it once at the top of every part."],
 "sh": ["Small heading", "Names one idea inside a part. When an activity follows, it moves into the activity's colour band.", "Use it when a part covers more than one idea."],
 "p": ["Paragraph", "Body text. It can hold bold words, links and bullet lists.", "Use it for anything that explains. Keep each paragraph to two to four sentences."],
 "statement": ["Key statement", "The Key point callout: the one-line takeaway of a part, on butter with a lightbulb. It is the only callout that uses butter.", "Use it once at the end of a part."],
 "note:plain": ["Note", "A sky callout with an i icon and the label Note. Icon and label share one line, text below.", "Use it for a point that would get lost in a paragraph. Use a Common question note for a likely mix-up, and a Key statement for the part's takeaway."],
 "note:tip": ["Tip note", "A Note with a lightbulb icon, for advice. It is a variant of Note, so the label still reads Note.", "Use it for advice that makes a step easier but is not required."],
 "note:faq": ["Common question note", "A sky callout with a question mark icon and the label Common question. Same one-line icon and label as Note.", "Use it when learners often mix up two terms or ask the same question."],
 "frd": ["At Fredrickson callout", "A sky callout with the Fredrickson mark, the label At Fredrickson and the brand stripe along its top.", "Use it for a Fredrickson rule or way of working, such as which apps may hold client data."],
 "frd:job": ["Job aid callout", "The At Fredrickson callout with a document badge and a button that opens the job aid.", "Use it when the learner can download or open a Fredrickson job aid for the step."],
 "pq": ["Practice question", "A your-turn question inside a part, on the mint band. It does not count toward a score.", "Use it right after the explainer it practises. Use a Knowledge check for scored questions at the end of a lesson."],
 "kc": ["Knowledge check", "A scored question at the end of a lesson, on the mint band. It counts toward the lesson score.", "Use it only in the knowledge check at the end of a lesson."],
 "score": ["Score box", "Shows the lesson score after the learner answers every knowledge check. The example shows a sample score.", "Use it once, after the last knowledge check of a lesson."],
 "appPractice": ["Practice in your own app", "A hands-on task on the mint band, done in the learner's own AI app. It holds numbered steps, copy boxes for prompts and a result to compare.", "Use it when the learner should try a step for real, outside the course."],
 "taskPlan": ["Plan-your-steps practice", "The learner reads a task and types an answer to each of three questions. Then the learner opens an example plan to compare. The answers are optional, and the page does not save them.", "Use it when the learner should plan a task before seeing a model plan."],
 "reviewBrief": ["Brief review", "The learner reads the numbered lines of a brief and selects the ones to revise. After checking, each line says why. The learner then rewrites one line, compares it with a sample and sees the revised brief.", "Use it to teach the learner to spot risky or missing directions before they give a brief to an agent."],
 "reportReview": ["Evidence check", "The learner reads three pieces of evidence, then selects the two problems that the evidence confirms. After checking, each choice gets feedback that points back to the evidence.", "Use it when the learner must check an agent's report against evidence, and some of the listed problems are not true."],
 "modelReview": ["Model test example", "A worked example on the mint band. It shows a job aid, the rules the job aid must follow and a shortened reply from each of two models, with each fix marked Right fix. A practice question follows and does not count toward a score.", "Use it to show the real results of testing two models on one task."],
 "write": ["Write activity", "The learner types an answer, then compares it with a model answer.", "Use it when the skill is writing something, such as a prompt or a brief."],
 "sort": ["Sort activity", "The learner drags each card to a pile, or selects a pile for it.", "Use it when the skill is putting items into two or three groups."],
 "cards": ["Match activity", "The learner selects a term, then its definition. The bonus typing game under it reuses the same terms.", "Use it for the key terms of a lesson."],
 "branch": ["Branching scenario", "A choice with consequences. Each ending shows a debrief, and the learner can try another path.", "Use it when a decision has more than one sensible answer and the outcome teaches the point."],
 "split": ["Scenario box", "Introduces Dana and her task, then takes the learner through her steps, one question each. The example shows the first steps only.", "Use it for a worked case that runs through a whole part."],
 "sim": ["Simulation", "A practice copy of an app screen, such as the model picker, that the learner clicks through.", "Use it when the learner must find a setting in a real app."],
 "ci": ["Custom instructions step", "The new lines for the learner's custom instructions, where to paste them in each app, and the setup list so far.", "Use it once per lesson, where the lesson adds a custom instruction."],
 "vis:pair": ["Picture row (two)", "A sky diagram with two white tiles side by side, each with a picture, a name and one line.", "Use it to compare two options at a glance."],
 "vis:three": ["Picture row (three)", "The same diagram with three tiles in a row.", "Use it for three options or three kinds of one thing."],
 "vis:both": ["Picture pair with AND", "Two tiles joined by the word AND.", "Use it when the learner needs both things, not one or the other."],
 "scopeRows": ["Scope rows", "Three rows that show where a direction can go: in one task, in one project or across all of the learner's work. Each row has a label, an example direction and a picture of one, two or three chat windows.", "Use it to compare places to put a direction, from the narrowest to the widest."],
 "brief": ["Sample brief", "A sky diagram of a finished brief for an agent, with each part named.", "Use it to show what a good brief holds before the learner writes one."],
 "html": ["Hand-built diagram", "A one-off diagram, such as the three ways figure. It follows the diagram look: sky box, white tiles.", "Use it only when no other diagram fits. Check it against the rules at the top of this page."],
 "table": ["Table", "Rows and columns on white, with the first column in bold.", "Use it when the learner must match a condition to an outcome across three or more rows."],
 "table:explore": ["Step explorer", "A table where each row opens its own panel, with a Show all view of the full table.", "Use it when each row needs an example or detail that would crowd a plain table."],
 "compare": ["Comparison table", "Options across the top and questions down the side. Shaded bold cells mark a yes.", "Use it to compare three or more options on the same points."],
 "appq": ["App comparison", "Apps across the top and questions down the side. The learner opens one question at a time.", "Use it when each answer is a sentence or more, too long for a plain comparison table."],
 "tabs": ["Tabs", "One view at a time, picked with pill tabs.", "Use it when the learner needs only one of several parallel views, such as one app's steps."],
 "process": ["Steps", "An ordered list the learner moves through with Next and Back.", "Use it for steps in order where each step is text only."],
 "process:tabs": ["Steps as tabs", "Numbered steps picked like tabs, each with a picture beside it.", "Use it for steps in order where each step has a picture."],
 "buildPrompt": ["Prompt builder", "Shows a first prompt, then changes it one part at a time. A button adds each part, and Back goes back one step. The five parts are task, audience, sources, requirements and output. Each step explains why Dana made the change. After the last part, the button reads Start over and returns to the first prompt.", "Use it to show how a weak prompt gets better one part at a time."],
 "acc": ["Accordion", "One click-to-open row for detail most learners don't need.", "Use it for optional detail, such as how to check a license."],
 "accs": ["Accordion group", "Several click-to-open rows in one box. The first row starts open.", "Use it for three or more related pieces of optional detail."],
 "deckSteps": ["Steps in an accordion", "An accordion that opens to a numbered list of steps. Each step has a bold title and one or two sentences.", "Use it for a short ordered list that learners can open when they want it."],
 "l1Request": ["Sample request", "A picture of an AI app window with one message: the names of the attached files and a one-line request. The learner can't type in it.", "Use it to show a request as someone would send it."],
 "agentVideo": ["Agent video", "A silent video with captions and playback controls. It plays at a slower speed, and the learner can change the speed. The lesson adds a text version after it.", "Use it when watching an agent work over time teaches more than a picture does."],
 "cw": ["Animated note with pause", "A note with text beside an animated picture. A button pauses and plays the animation. The picture stays still, and the button hides, for learners whose device asks for reduced motion.", "Use it when the learner may want to stop the animation while they read."],
 "scratch": ["Animated note that plays on scroll", "A note with a paragraph and an animated picture. The animation starts when the learner scrolls to the note. It stays still for learners whose device asks for reduced motion.", "Use it for an animation that should start only when the learner reaches it."],
 "end": ["Lesson end", "The wrap-up text and the button to finish the lesson.", "Use it once at the end of every lesson."],
 "setupend": ["Setup list", "Shows the learner's setup list after a lesson.", "Use it after a lesson that adds to the setup list."],
}
GROUPS = [
 ["Text", "Headings and body text.", ["h", "sh", "p"]],
 ["Notes and callouts", "Sky or brand boxes that set one point apart. Callouts share one layout (layout B): a 30px icon in a white circle and a small caps label on one line, text right below. Only colour, icon and label change. The brand stripe is only on Job aid and At Fredrickson.", ["note:plain", "note:tip", "note:faq", "frd", "frd:job", "statement"]],
 ["Questions", "White cards on the mint band, with a tangerine top line and a brown label.", ["pq", "kc", "score"]],
 ["Activities", "Your-turn tasks on the mint band. The exception is Model test example, a worked example that the learner reads before a practice question.", ["appPractice", "write", "sort", "cards", "branch", "split", "sim", "ci", "taskPlan", "reviewBrief", "reportReview", "modelReview"]],
 ["Diagrams", "Sky boxes with a small teal caps label and white tiles. Scope rows are the exception: three plain sky rows with no teal caps label and no white tiles.", ["vis:pair", "vis:three", "vis:both", "scopeRows", "brief", "html"]],
 ["Tables", "Rows and columns, plain or interactive.", ["table", "table:explore", "compare", "appq"]],
 ["One thing at a time", "Blocks that show one view or one step and hide the rest.", ["tabs", "process", "process:tabs", "buildPrompt", "acc", "accs", "deckSteps"]],
 ["Pictures and motion", "Blocks that show an app window, play a video or animate a picture.", ["l1Request", "agentVideo", "cw", "scratch"]],
 ["Lesson end", "Blocks that close a lesson.", ["end", "setupend"]],
]
GUIDE_CSS = r"""
<style>
body.sg .top, body.sg .outline, body.sg .where{display:none!important}
body.sg .shell{display:block!important}
.sg-wrap{max-width:1000px;margin:0 auto;padding:24px 24px 80px}
.sg-panel{background:var(--sky,#E3F4FC);border-radius:28px;padding:28px 34px;margin:0 0 40px}
.sg-panel h2{font:800 24px var(--font-head);color:#0E4B50;margin:0 0 14px}
.sg-panel h3{font:700 18px var(--font-head);color:#0E4B50;margin:22px 0 8px}
.sg-swatches{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;margin:0;padding:0;list-style:none}
.sg-swatches li{background:#fff;border-radius:14px;padding:12px 14px;display:flex;gap:12px;align-items:flex-start;font-size:16px;line-height:1.4}
.sg-sw{flex:none;width:36px;height:36px;border-radius:50%;border:1px solid #C9D3D5}
.sg-swatches b{display:block;color:#0E4B50}
.sg-rules{margin:0;padding-left:20px;font-size:17px;line-height:1.5}
.sg-index{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.sg-index section{background:#fff;border-radius:14px;padding:14px 18px;margin:0}
.sg-index h3{margin:0 0 6px}
.sg-index ul{margin:0;padding:0;list-style:none;font-size:16px;line-height:1.7}
.sg-index a{color:#106D7A;font-weight:700}
.sg-group-h{font:800 30px var(--font-head);color:#0E4B50;margin:56px 0 4px;padding-top:12px;border-top:0}
.sg-group-d{font-size:17px;color:#53656A;margin:0 0 28px}
.sg-entry{margin:0 0 64px}
.sg-entry > h3{font:700 22px var(--font-head);color:#2B3B3F;margin:0 0 6px}
.sg-entry > p{font-size:17px;line-height:1.5;margin:4px 0 0;max-width:720px}
.sg-use b{color:#0E4B50}
.sg-meta{font-size:16px!important;color:#53656A}
.sg-ex-label{margin:20px 0 6px!important;font:700 13px var(--font-head);letter-spacing:.08em;text-transform:uppercase;color:#53656A}
.sg-demo{border:1px solid #C9D3D5;border-radius:18px;padding:28px;background:#fff;overflow-x:auto;position:relative}
.sg-demo.sg-clip{max-height:760px;overflow:hidden}
.sg-demo.sg-clip::after{content:"";position:absolute;left:0;right:0;bottom:0;height:90px;background:linear-gradient(rgba(255,255,255,0),#fff);pointer-events:none}
.sg-tools{display:flex;gap:10px;margin-top:10px;flex-wrap:wrap}
.sg-tools .btn{font-size:15px}
.sg-top{position:fixed;right:20px;bottom:20px;z-index:50}
</style>
"""
script = r"""
<script>
(function(){
  const NOTES = %s, GROUPS = %s;
  document.body.classList.add("sg"); document.body.classList.remove("in-lesson");
  const seen = {}, order = [];
  const vkey = b => {
    const h = String(b.html || b.text || "");
    if(b.t === "gate") return null;
    if(b.t === "note"){ if(/^\s*\[(unconfirmed|needs)/.test(h)) return null; if(/^\s*<b>Check early steps most carefully/.test(h)) return "note:tip"; if(/^\s*<b>(Easy to mix up|Same word, different meaning|Agent or agentic AI\?|Is the AI learning from you\?)/.test(h)) return "note:faq"; return "note:plain"; }
    if(b.t === "frd") return b.kind === "job" ? "frd:job" : "frd";
    if(b.t === "table") return b.explore ? "table:explore" : "table";
    if(b.t === "vis") return "vis:" + (b.layout || "pair");
    if(b.t === "process") return b.tabs ? "process:tabs" : "process";
    return b.t;
  };
  LESSONS.forEach((ls, n) => ls.blocks.forEach(b => { const k = vkey(b); if(!k) return; if(!seen[k]){ seen[k] = {b, n, count: 0}; order.push(k); } seen[k].count++; }));
  // Every block the course uses gets a group; anything new lands in "Other" so nothing goes missing.
  const groups = GROUPS.map(g => [g[0], g[1], g[2].filter(k => seen[k])]);
  const placed = new Set(groups.flatMap(g => g[2]));
  const other = order.filter(k => !placed.has(k)); if(other.length) groups.push(["Other", "Blocks with no group yet.", other]);
  const slug = k => "b-" + k.replace(/[^a-z0-9]+/gi, "-");
  const name = k => (NOTES[k] || [k])[0];
  document.title = "Course style guide";

  const root = el("div");
  const head = el("div","lesson-head"), hero = el("div","stack hero");
  hero.append(el("p","eyebrow","For course builders"), el("h1",null,"Course style guide"), el("p","lede","Find the block you need in the index, then check its example. Every example is a real block from the course."));
  head.append(hero); root.append(head);
  const body = el("div","sg-wrap");

  // Rules: the colour jobs, shapes and type, so nobody has to work them out from the examples.
  const rules = el("section","sg-panel"); rules.setAttribute("aria-labelledby","sg-rules");
  rules.innerHTML = `<h2 id="sg-rules">Rules every block follows</h2>
  <h3>Each colour has one job</h3>
  <ul class="sg-swatches">
   <li><span class="sg-sw" style="background:#D9F2DA"></span><span><b>Mint #D9F2DA</b>Your turn: activities and questions the learner does. Nothing else.</span></li>
   <li><span class="sg-sw" style="background:#E3F4FC"></span><span><b>Sky #E3F4FC</b>Explainers: notes, callouts and diagrams.</span></li>
   <li><span class="sg-sw" style="background:#FEF5D4"></span><span><b>Butter #FEF5D4</b>The Key point callout. Nothing else.</span></li>
   <li><span class="sg-sw" style="background:#0E4B50"></span><span><b>Deep teal #0E4B50</b>Headings, buttons and the selected tab.</span></li>
   <li><span class="sg-sw" style="background:#106D7A"></span><span><b>Link teal #106D7A</b>Things the learner can click, and diagram labels.</span></li>
   <li><span class="sg-sw" style="background:#FF9C01"></span><span><b>Tangerine #FF9C01</b>The top line of a your-turn card.</span></li>
   <li><span class="sg-sw" style="background:#2D8A4E"></span><span><b>Green #2D8A4E</b>A right answer, always with a word such as Right.</span></li>
   <li><span class="sg-sw" style="background:#6A5704"></span><span><b>Dark gold #6A5704</b>A not-quite answer, always with a word such as Not quite.</span></li>
  </ul>
  <h3>Shapes and type</h3>
  <ul class="sg-rules">
   <li>A block uses white plus one theme colour: mint, sky or butter.</li>
   <li>Boxes are soft shapes with one gentle curve per side. No hard lines or bars.</li>
   <li>Full-width bands have wavy edges in one flat colour: no lighter second wave and no lines. Mint activity bands carry a few gold and teal doodles in the side margins, spread evenly, in full colour. Doodles hide under 900px.</li>
   <li>White tiles inside a sky box have 14px corners. Tabs and buttons are pills.</li>
   <li>Headings are Century Gothic. Body text is Corbel at 18px, with lining numbers. No web fonts.</li>
   <li>A section heading sits inside the colour band of the content it names.</li>
   <li>Part gates split a lesson into parts that open one at a time. Learners never see them, so they have no example.</li>
   <li>Each part of a lesson is a white sheet on a pale grey page (#F4F7F7). A deep teal tab at its top left reads Part N of M, such as Part 2 of 5. The part heading hides the words Part N from view but keeps them for screen readers and the side menu. A part has no end line. Sheets appear only inside a lesson, so they have no example here.</li>
  </ul>`;
  body.append(rules);

  // Index: every block by job, with its "use it when" line.
  const idx = el("section","sg-panel"); idx.setAttribute("aria-labelledby","sg-index");
  idx.append(el("h2",null,"Which block do I use?")); idx.querySelector("h2").id = "sg-index";
  const grid = el("div","sg-index");
  groups.forEach(([g, gd, ks]) => {
    const card = el("section"); card.append(el("h3",null,g));
    const ul = el("ul"); ks.forEach(k => { const li = el("li"); const a = el("a",null,name(k)); a.href = "#" + slug(k); li.append(a); ul.append(li); });
    card.append(ul); grid.append(card);
  });
  idx.append(grid); body.append(idx);

  const draw = (k, demo) => {
    const s = seen[k];
    const ctx = { interactives: [], checks: [], scoreEls: [], pfold: [], last: false, lesson: s.n, heads: [{text: "Part 1. Example part"}], root, update: () => {}, jump: () => {} };
    let b = s.b;
    if(k === "split" && Array.isArray(b.steps) && b.steps.length > 2) b = { ...b, steps: b.steps.slice(0, 2) };
    demo.replaceChildren();
    try{
      const node = renderBlock(b, ctx, 0, s.n);
      if(node) demo.append(node); else demo.append(el("p",null,"This block draws nothing on its own."));
      if(k === "score"){ const sc = demo.querySelector(".score"); if(sc){ sc.hidden = false; sc.innerHTML = `<p class="eyebrow">Your score</p><p class="big">4 of 5 right</p><p>Well done. You are ready for the next lesson.</p>`; } }
    } catch(e){ demo.append(el("p",null,"This block needs its lesson around it, so it can't be drawn here.")); }
    // Example headings sit below the entry name in the outline.
    demo.querySelectorAll("h2,h3").forEach(h => { h.setAttribute("role","heading"); h.setAttribute("aria-level", h.tagName === "H2" ? "4" : "5"); });
  };

  const fits = [];
  groups.forEach(([g, gd, ks]) => {
    const gh = el("h2","sg-group-h",g); body.append(gh, el("p","sg-group-d",gd));
    ks.forEach(k => {
      const s = seen[k], note = NOTES[k] || [k, "No description yet.", ""];
      const sec = el("section","sg-entry"); sec.id = slug(k);
      sec.append(el("h3",null,note[0]), el("p",null,note[1]));
      if(note[2]) sec.append(el("p","sg-use",`<b>When to use it:</b> ${note[2]}`));
      sec.append(el("p","sg-meta",`Appears ${s.count} time${s.count>1?"s":""}, first in Lesson ${s.n+1}. Build name: ${k}.`));
      sec.append(el("p","sg-ex-label","Example"));
      const demo = el("div","sg-demo"); sec.append(demo); draw(k, demo);
      const tools = el("div","sg-tools");
      const interactive = demo.querySelector("button, input, textarea, details, [role=tab]");
      if(interactive){ const r = el("button","btn ghost","Reset the example"); r.type = "button"; r.addEventListener("click", () => { draw(k, demo); fit(); }); tools.append(r); }
      const more = el("button","btn ghost","Show the whole example"); more.type = "button"; more.hidden = true;
      more.addEventListener("click", () => { const open = demo.classList.toggle("sg-clip"); more.textContent = open ? "Show the whole example" : "Show less"; });
      tools.append(more);
      const fit = () => { const tall = demo.scrollHeight > 900; more.hidden = !tall; if(tall && more.textContent !== "Show less") demo.classList.add("sg-clip"); };
      fits.push(fit);
      sec.append(tools); body.append(sec);
    });
  });
  const top = el("a","btn sg-top","Back to the index"); top.href = "#sg-index"; body.append(top);
  root.append(body);
  app.replaceChildren(root);
  fits.forEach(f => f());
  window.scrollTo(0,0);
})();
</script>
""" % (json.dumps(NOTES), json.dumps(GROUPS))
(HERE / "style-guide.html").write_text(src + GUIDE_CSS + script, encoding="utf-8")
print("wrote style-guide.html")
