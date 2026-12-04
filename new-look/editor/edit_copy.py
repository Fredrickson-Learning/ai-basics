"""Text editor for the private new-look copy of the AI Basics Course.

Reuses the course editor in GitHub/AI Job Aids/course/editor, pointed at
new-look/course/index.html (branch design/new-look, never pushed). Save writes to that copy only. Nothing is
pulled from or sent to GitHub, and Publish is switched off, so the live course is never touched.

Run with Store Python, which has esprima:  python3.13 edit_copy.py
Then open http://127.0.0.1:8773/
"""
import sys
import webbrowser
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
EDITOR = Path.home() / "GitHub" / "AI Job Aids" / "course" / "editor"
sys.path.insert(0, str(EDITOR))
import editor_server as es  # noqa: E402

COPY = HERE.parent / "course" / "index.html"
PORT = 8773
es.SOURCE = es.LIVE = COPY
es.MARKS = HERE / "rewrite-requests.json"   # marks for this copy stay apart from the live course's marks
es.sync_live = lambda: ""                   # no pull from GitHub

if "--port" in sys.argv:                    # a second copy for testing, beside the one Emily has open
    PORT = int(sys.argv[sys.argv.index("--port") + 1])

# Small changes to the editor's page script, made as it is served. The editor's own file is not changed.
JS_SWAPS = [
    ('<b class="ed-title">Course editor</b>', '<b class="ed-title">Course editor: new-look copy</b>'),
    ('<button type="button" class="ed-btn" data-act="publish">Publish</button>', ''),
    ('"Saved. Publish when you are ready."', '"Saved to the new-look copy. The live course is unchanged."'),
    # Built text (see built_text.js): fence the built parts of a block, and give their own text its own edit boxes.
    ('  function bind(){', '/*BUILT*/  function bind(){'),
    ('tplInfo.set(tk, m); makeEditable(node, tk); return; }',
     'tplInfo.set(tk, m); makeEditable(node, tk); edFills(node, m, walk); return; }'),
    ('tplInfo.set(tk, g.m); makeEditable(box, tk);',
     'tplInfo.set(tk, g.m); makeEditable(box, tk); edFills(box, g.m, walk);'),
    ('for(const [key, html] of pending){', 'for(let [key, html] of pending){'),
    ('const {parts, fill} = tplInfo.get(key); const out = []; let pos = 0;',
     'const {parts, fill: fill0} = tplInfo.get(key); const out = []; let pos = 0;'
     ' const [h2, fill] = edTokens(html, fill0); html = edTidy(h2, parts.join("") + fill0.join(""));'),
    ('new: prefix + clean(html.trim()) });', 'new: prefix + clean(edTidy(html.trim(), key)) });'),
]
CSS_ADD = """
/* built parts of a block: not typed in, except the outlined boxes inside them */
.ed-built{cursor:default}
.ed .ed-built:not(span){outline:1px dotted rgba(107,114,128,.5);outline-offset:3px;border-radius:2px}
"""


class Handler(es.Handler):
    def do_GET(self):
        if self.path.split("?")[0] == "/__editor/editor.js":
            js = (EDITOR / "editor.js").read_text(encoding="utf-8")
            for old, new in JS_SWAPS:
                if old not in js:
                    print("Editor text not found, left as is:", old[:50])
                js = js.replace(old, new)
            js = js.replace("/*BUILT*/", (HERE / "built_text.js").read_text(encoding="utf-8"))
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
        if self.path == "/__editor/publish":
            return self.send_json({"ok": False, "error": "Publish is off for the new-look copy."}, 400)
        super().do_POST()


if __name__ == "__main__":
    url = f"http://127.0.0.1:{PORT}/"
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print("The new-look editor is already running.")
        if "--no-browser" not in sys.argv:
            webbrowser.open(url)
        sys.exit(0)
    print(f"New-look course editor running at {url}  (close this window to stop it)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    srv.serve_forever()
