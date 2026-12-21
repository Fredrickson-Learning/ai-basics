"""Preview server for the course: Python's built-in web server, plus support for HTTP Range requests.

The built-in server ignores Range requests. A browser then treats a recording as one stream it can't jump around in,
so dragging the progress line in the Listen bar sends the recording back to 0:00. GitHub Pages, which hosts the live
course, does answer Range requests, so the live course doesn't have this problem. This server makes the preview match it.

Usage: python new-look/range_server.py PORT FOLDER
It listens the same way as `python -m http.server`, so the preview starts and stops the same way as before.

Local previews only. Like `python -m http.server`, it listens on every network interface, so another computer on the
same network can read FOLDER while it runs. Stop it when the preview is done, and never use it to share files.
(Listening on 127.0.0.1 only failed with WinError 10013 on the port beside the My Tasks app, so it stays this way.)
"""
import os
import re
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

RANGE = re.compile(r"bytes=(\d*)-(\d*)$")


class RangeHandler(SimpleHTTPRequestHandler):
    left = None  # bytes still to send when the reply is a partial one

    def send_head(self):
        self.left = None
        path = self.translate_path(self.path)
        m = RANGE.match(self.headers.get("Range", ""))
        if not m or not os.path.isfile(path):
            return super().send_head()  # no Range header, a Range form this server skips, or not a file: the normal reply
        size = os.path.getsize(path)
        first, last = m.groups()
        if first:
            start, end = int(first), min(int(last or size - 1), size - 1)
        else:  # "bytes=-500" means the last 500 bytes
            start, end = max(0, size - int(last or 0)), size - 1
        if start > end:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        f = open(path, "rb")
        f.seek(start)
        self.left = end - start + 1
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(self.left))
        self.end_headers()
        return f

    def copyfile(self, source, outputfile):
        if self.left is None:
            return super().copyfile(source, outputfile)
        while self.left > 0:
            chunk = source.read(min(65536, self.left))
            if not chunk:
                break
            outputfile.write(chunk)
            self.left -= len(chunk)

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()


if __name__ == "__main__":
    # The preview app moves the server to another port when the one in launch.json is taken, and says so in the PORT variable.
    port, folder = int(os.environ.get("PORT") or sys.argv[1]), sys.argv[2]
    print(f"Serving {folder} on port {port}", flush=True)
    ThreadingHTTPServer(("", port), partial(RangeHandler, directory=folder)).serve_forever()
