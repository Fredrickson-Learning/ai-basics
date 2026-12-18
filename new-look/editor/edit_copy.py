"""Text editor for the AI Basics Course.

Reuses the course editor in GitHub/AI Job Aids/course/editor, pointed at the working copy of the
course at the root of this repo (preview.html). index.html is the live copy, and only a publish
changes it, so the editor never touches it. Save writes to preview.html in this checkout only.
Nothing is pulled from or sent to GitHub, and Publish is switched off. Edit on a branch. The working
copy on the site changes only when that branch is merged to main.

Claude starts it with the "course-editor" entry in .claude/launch.json and opens it in the preview pane.
By hand, with Store Python, which has esprima:  python3.13 edit_copy.py  then open http://127.0.0.1:8773/

Guards: the editor won't start, and won't save, on main, on no branch, or on a branch that lacks the latest
changes from main. It also won't start if any of its changes to the shared editor no longer fit.
"""
import json
import subprocess
import sys
import time
import webbrowser
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
EDITOR = Path.home() / "GitHub" / "AI Job Aids" / "course" / "editor"
sys.path.insert(0, str(EDITOR))
import editor_server as es  # noqa: E402

COPY = HERE.parent.parent / "preview.html"   # the working copy of the course, at the repo root
PORT = 8773
es.SOURCE = es.LIVE = COPY
es.MARKS = HERE / "rewrite-requests.json"   # marks for this copy stay apart from the live course's marks
es.sync_live = lambda: ""                   # no pull from GitHub

if "--port" in sys.argv:                    # a second copy for testing, beside the one Emily has open
    PORT = int(sys.argv[sys.argv.index("--port") + 1])


def branch_problem():
    """Why this checkout must not be edited, or "" if it may be. Checked at start and before every save,
    because the branch can change while the editor is open."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=COPY.parent, capture_output=True, text=True)
    r = git("rev-parse", "--abbrev-ref", "HEAD")
    if r.returncode != 0:
        return "Git couldn't tell which branch this folder is on."
    name = r.stdout.strip()
    if name in ("main", "HEAD"):
        return f"This folder is on {'main' if name == 'main' else 'no branch'}. Ask Claude to open the editor on a new branch."
    if git("merge-base", "--is-ancestor", "origin/main", "HEAD").returncode != 0:
        return f"Branch {name} doesn't have the latest changes from main. Ask Claude to open the editor on a new branch."
    return ""


def branch_name():
    r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=COPY.parent, capture_output=True, text=True)
    return r.stdout.strip()

# Small changes to the editor's page script, made as it is served. The editor's own file is not changed.
JS_SWAPS = [
    ('<b class="ed-title">Course editor</b>', '<b class="ed-title">Course editor: this branch</b>'),
    ('<button type="button" class="ed-btn" data-act="publish">Publish</button>', ''),
    ('"Saved. Publish when you are ready."', '"Saved on this branch. The working copy on the site changes when the branch is merged. Only a publish changes the live course."'),
    # Built text (see built_text.js): fence the built parts of a block, and give their own text its own edit boxes.
    ('  function bind(){', '/*BUILT*/  function bind(){ edWholeHeads();'),
    ('tplInfo.set(tk, m); makeEditable(node, tk); return; }',
     'tplInfo.set(tk, m); makeEditable(node, tk); edFills(node, m, walk); return; }'),
    ('tplInfo.set(tk, g.m); makeEditable(box, tk);',
     'tplInfo.set(tk, g.m); makeEditable(box, tk); edFills(box, g.m, walk);'),
    ('for(const [key, html] of pending){', 'for(let [key, html] of pending){'),
    ('const {parts, fill} = tplInfo.get(key); const out = []; let pos = 0;',
     'const {parts, fill: fill0} = tplInfo.get(key); const out = []; let pos = 0;'
     ' const [h2, fill] = edTokens(html, fill0); html = edTidy(h2, parts.join("") + fill0.join(""));'),
    ('new: prefix + clean(html.trim()) });', 'new: prefix + clean(edTidy(html.trim(), key)) });'),
    # Reorder and Comment modes (see reorder_comment.js), added just before the editor starts.
    ('  /* ---------- start ---------- */', '/*MODES*/  /* ---------- start ---------- */'),
    ('"Select any outlined text and type."', '"Select any outlined text and type. Ctrl+click a link to follow it."'),
    ('window.route = function(){ baseRoute(); openAll(); bind(); showMarks(); };',
     'window.route = function(){ baseRoute(); openAll(); bind(); showMarks(); edAfterRoute(); };'),
    # The Before you start page is gone (Dec 7, 2026), and the mark button is now Comment mode.
    ('<a href="#setup">Before you start</a>', ''),
    ('<button type="button" class="ed-btn" data-act="mark" title="Select the text you want Claude to rewrite, then select this.">✎ Mark for Claude</button>', ''),
    ('b.textContent = `Marked (${marks.length})`;', 'b.textContent = `Comments for Claude (${marks.length})`;'),
    ('`<b>Marked for Claude (${marks.length})</b>`', '`<b>Comments for Claude (${marks.length})</b>`'),
    ('"Tell Claude: rewrite my marked text. Claude rewrites each one, then clears the list."',
     '"Tell Claude: work through my editor comments. Claude works through each one, then clears the list."'),
    ('p.textContent = "What should change: " + m.note;', 'p.textContent = (m.kind === "comment" ? "Comment: " : "What should change: ") + m.note;'),
]
CSS_ADD = """
/* built parts of a block: not typed in, except the outlined boxes inside them */
.ed-built{cursor:default}
.ed .ed-built:not(span){outline:1px dotted rgba(107,114,128,.5);outline-offset:3px;border-radius:2px}
/* modes: Edit text, Reorder, Comment */
#ed-bar .ed-modes{display:inline-flex;gap:0;border:1px solid rgba(255,255,255,.4);border-radius:8px;overflow:hidden}
#ed-bar .ed-modes .ed-btn{border:0;border-radius:0}
#ed-bar .ed-modes .ed-btn[aria-pressed="true"]{background:#fff;color:#111;font-weight:600}
body.ed-move .ed,body.ed-comment .ed{outline:none;cursor:inherit}
body.ed-move [data-ed-blk][draggable="true"]{cursor:grab;outline:1px dashed rgba(31,41,55,.35);outline-offset:4px;border-radius:4px}
body.ed-move [data-ed-blk][draggable="true"]:hover{outline:2px solid #1f2937}
body.ed-move .ed li[draggable="true"]{cursor:grab}
body.ed-move .ed li[draggable="true"]:hover{background:rgba(31,41,55,.06)}
.ed-dragging{opacity:.45}
.ed-dropline{position:absolute;z-index:1002;height:4px;border-radius:2px;background:#f59e0b;pointer-events:none}
.ed-movebox{position:absolute;z-index:1002;display:flex;gap:4px}
.ed-movebox button{font:600 12px/1 system-ui,sans-serif;padding:5px 9px;border-radius:6px;border:0;background:#1f2937;color:#fff;cursor:pointer}
.ed-movebox button:hover{background:#374151}
body.ed-comment #app{cursor:pointer}
body.ed-comment .ed-hover{outline:2px solid #7c3aed !important;outline-offset:3px}
body.ed-comment .ed-commented{box-shadow:inset 4px 0 0 #7c3aed;background:rgba(124,58,237,.07)}
"""


# The learner page, in its own tab: the saved preview.html as it is, with a small script that reloads it after each Save.
# It is served at "/" (with ?learner) so the img/ and files/ links work as they do on the live site.
LEARNER_RELOAD = """
<script>(function(){var last=null;function tick(){fetch("/__editor/stamp",{cache:"no-store"}).then(function(r){return r.json();}).then(function(d){
if(last!==null&&d.t!==last){location.reload();return;}last=d.t;}).catch(function(){});}tick();setInterval(tick,1500);})();</script>
"""


class Handler(es.Handler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path == "/" and "learner" in query.split("&"):
            page = es.read(COPY)
            if not page.lstrip().lower().startswith("<!doctype"):
                page = '<!doctype html>\n<meta name="viewport" content="width=device-width, initial-scale=1">\n' + page
            body = (page + LEARNER_RELOAD).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/__editor/stamp":
            self.send_json({"t": COPY.stat().st_mtime_ns})
        elif self.path.split("?")[0] == "/__editor/editor.js":
            js, missing = build_js()
            problem = branch_problem()
            if missing or problem:
                # Don't start the editor at all: show why on the page, so nothing half-works.
                msg = problem or ("The editor can't start: " + str(len(missing)) + " of its changes no longer fit the"
                                  " shared editor in AI Job Aids. Ask Claude to fix edit_copy.py.")
                js = ("(function(){var d=document.createElement('div');d.setAttribute('role','alert');"
                      "d.style.cssText='position:fixed;top:0;left:0;right:0;z-index:99999;padding:16px 20px;"
                      "background:#8A2A1E;color:#fff;font:600 16px/1.4 system-ui,sans-serif';"
                      f"d.textContent={json.dumps('Editing is off. ' + msg)};document.body.appendChild(d);}})();")
            body = js.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/javascript")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path.split("?")[0] == "/__editor/literals":
            # One entry for each place a text is used, so the page can warn "used in N places" with a true count.
            lits = es.literals(es.read(COPY), templates=True)
            plain = sorted(l[2] for l in lits if l[3] != "tpl" and es.re.search(r"[A-Za-z]", l[2]))
            tpls = sorted({l[2] for l in lits if l[3] == "tpl" and es.re.search(r"[A-Za-z]", "".join(l[2]))})
            self.send_json({"plain": plain, "tpl": [list(t) for t in tpls]})
        elif self.path.split("?")[0] == "/__editor/editor.css":
            body = ((EDITOR / "editor.css").read_text(encoding="utf-8") + CSS_ADD).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/css")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def do_POST(self):
        problem = branch_problem()
        if problem:   # nothing is written
            return self.send_json({"ok": False, "error": "Not saved. " + problem}, 409)
        if self.path == "/__editor/publish":
            return self.send_json({"ok": False, "error": "Publish is off in this editor. Ask Claude to publish the working copy."}, 400)
        if self.path == "/__editor/move":
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            try:
                now = es.read(COPY)
                if data.get("undo"):
                    if not LAST_MOVE or LAST_MOVE[1] != now:
                        raise ValueError("There's no move to undo, or the copy changed since the last move.")
                    es.write(COPY, LAST_MOVE[0])
                    LAST_MOVE.clear()
                    return self.send_json({"ok": True})
                new = move_blocks(now, int(data["lesson"]), int(data["from"]), int(data.get("count", 1)), int(data["to"]))
            except Exception as ex:  # nothing is written
                return self.send_json({"ok": False, "error": str(ex)}, 400)
            if new == now:
                return self.send_json({"ok": True, "same": True})
            es.write(COPY, new)
            LAST_MOVE[:] = [now, new]
            return self.send_json({"ok": True})
        if self.path == "/__editor/mark":
            # Same as the shared editor, plus the comment fields: kind, part and blk (the lesson block it sits in).
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            marks = es.read_marks()
            if data.get("remove"):
                marks = [m for m in marks if m["id"] != data["remove"]]
            else:
                text = (data.get("text") or "").strip()
                if not text and data.get("kind") == "comment":   # a comment on a picture or empty block still saves
                    text = (data.get("box") or data.get("part") or data.get("where") or "").strip() or "(a block with no text)"
                if not text:
                    return self.send_json({"ok": False, "error": "Select some text or a part of the page first."}, 400)
                m = {"id": f"m{int(time.time() * 1000)}", "marked": time.strftime("%b %d, %Y %H:%M"),
                     "where": data.get("where", ""), "text": text,
                     "box": data.get("box", ""), "note": (data.get("note") or "").strip()}
                for k in ("kind", "part", "blk"):
                    if data.get(k):
                        m[k] = data[k]
                marks.append(m)
            es.write(es.MARKS, json.dumps(marks, indent=2, ensure_ascii=False) + "\n")
            return self.send_json({"ok": True, "marks": marks})
        super().do_POST()


LAST_MOVE = []  # [page before, page after] the last move, for Undo move


def build_js():
    """The shared editor's script with this course's changes applied. Returns (script, changes that didn't fit)."""
    js = (EDITOR / "editor.js").read_text(encoding="utf-8")
    missing = []
    for old, new in JS_SWAPS:
        if old not in js:
            missing.append(old)
        js = js.replace(old, new)
    for mark in ("/*BUILT*/", "/*MODES*/"):
        if mark not in js:
            missing.append(mark)
    js = js.replace("/*BUILT*/", (HERE / "built_text.js").read_text(encoding="utf-8"))
    js = js.replace("/*MODES*/", (HERE / "reorder_comment.js").read_text(encoding="utf-8"))
    js = js.replace("Course editor: this branch", "Course editor: branch " + branch_name())
    return js, missing


def block_ranges(html, lesson):
    """Where each block of LESSONS[lesson].blocks starts and ends in the page."""
    for m in es.SCRIPT_RE.finditer(html):
        base = m.start(1)
        tree = es.esprima.parseScript(m.group(1), {"range": True})
        for stmt in tree.body:
            if stmt.type != "VariableDeclaration":
                continue
            for d in stmt.declarations:
                if d.id.type == "Identifier" and d.id.name == "LESSONS" and d.init and d.init.type == "ArrayExpression":
                    obj = d.init.elements[lesson]
                    for prop in obj.properties:
                        key = prop.key.name if prop.key.type == "Identifier" else prop.key.value
                        if key == "blocks":
                            return [(base + e.range[0], base + e.range[1]) for e in prop.value.elements]
    raise ValueError("Couldn't find that lesson's blocks. Ask Claude.")


def move_blocks(html, lesson, frm, count, to):
    """Move blocks frm..frm+count-1 so they sit before block `to` (to = the number of blocks means the end).
    The text between blocks (commas, line breaks, code notes) stays where it was."""
    r = block_ranges(html, lesson)
    n = len(r)
    if not (0 <= frm and count >= 1 and frm + count <= n and 0 <= to <= n):
        raise ValueError("That move doesn't fit the lesson. Reload the page and try again.")
    if frm <= to <= frm + count:
        return html
    texts = [html[a:b] for a, b in r]
    seps = [html[r[k][1]:r[k + 1][0]] for k in range(n - 1)]
    order = list(range(n))
    grp, rest = order[frm:frm + count], order[:frm] + order[frm + count:]
    t = to - count if to > frm else to
    new = rest[:t] + grp + rest[t:]
    out = texts[new[0]] + "".join(seps[k] + texts[new[k + 1]] for k in range(n - 1))
    page = html[:r[0][0]] + out + html[r[-1][1]:]
    es.literals(page)  # raises if the script no longer parses
    return page


if __name__ == "__main__":
    # Stop loudly before the server starts, rather than open an editor that half-works or saves to the wrong place.
    _, missing = build_js()
    if missing:
        print("The editor can't start. These changes no longer fit the shared editor in AI Job Aids:")
        for old in missing:
            print("  -", old[:80])
        sys.exit(1)
    problem = branch_problem()
    if problem:
        print("The editor can't start.", problem)
        sys.exit(1)
    print("Editing branch", branch_name())
    url = f"http://127.0.0.1:{PORT}/"
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        # Another editor holds the port, maybe from another folder or branch. Don't open it: it may save somewhere else.
        print(f"The editor can't start: port {PORT} is in use, maybe by an editor in another folder. Close that one first.")
        sys.exit(1)
    print(f"New-look course editor running at {url}  (close this window to stop it)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    srv.serve_forever()
