#!/usr/bin/env python3
"""Local server that behaves like the Vercel deploy: applies vercel.json
redirects (path-to-regexp sources like "/bradford(/?)"), trailingSlash: true
(308 to the slashed URL), directory index.html, and 404.html.

    python3 tools/dev_server.py [port]     # default 8099
"""
import http.server, json, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "vercel.json").read_text())


def to_regex(source):
    # Vercel sources here use literal paths, unnamed regex groups "(...)" and
    # path-to-regexp params like "/:path*" (zero or more segments).
    out, i = "", 0
    while i < len(source):
        m = re.match(r"/:(\w+)\*", source[i:])
        if m:
            out += f"(?:/(?P<{m.group(1)}>.+?))?"; i += m.end()
        elif source[i] == "(":
            depth, j = 1, i + 1
            while depth:
                depth += {"(": 1, ")": -1}.get(source[j], 0); j += 1
            out += source[i:j]; i = j
        else:
            out += re.escape(source[i]); i += 1
    return re.compile("^" + out + "$")


RULES = [(to_regex(r["source"]), r["destination"], r.get("statusCode", 308)) for r in CFG["redirects"]]


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(ROOT), **k)

    def log_message(self, *a):
        pass

    def _route(self):
        path = urllib.parse.urlsplit(self.path).path
        for rx, dest, code in RULES:
            m = rx.match(path)
            if m:
                loc = re.sub(r"/:(\w+)\*", lambda k: "/" + (m.groupdict().get(k.group(1)) or "") if m.groupdict().get(k.group(1)) else "", dest)
                loc = re.sub(r"/+", "/", loc) or "/"
                self.send_response(code); self.send_header("Location", loc); self.end_headers(); return True
        fs = ROOT / path.lstrip("/")
        if CFG.get("trailingSlash") and not path.endswith("/") and "." not in path.rsplit("/", 1)[-1]:
            if (fs / "index.html").exists():
                self.send_response(308); self.send_header("Location", path + "/"); self.end_headers(); return True
        if path.endswith("/") and not (fs / "index.html").exists() or (not path.endswith("/") and not fs.exists()):
            body = (ROOT / "404.html").read_bytes()
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            if self.command != "HEAD": self.wfile.write(body)
            return True
        return False

    def do_GET(self):
        if not self._route(): super().do_GET()

    def do_HEAD(self):
        if not self._route(): super().do_HEAD()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
    http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
