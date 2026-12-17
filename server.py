#!/usr/bin/env python3
"""Muse Stock Viewer - zero-dependency server (Python stdlib only).
Serves the static frontend and proxies Yahoo Finance chart API (unofficial).
JP (.T) and US symbols only.
"""
import json, os, re, urllib.request, urllib.error
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, quote

PORT = int(os.environ.get("PORT", "8765"))
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
SYMBOL_RE = re.compile(r"^[A-Za-z0-9.\-^=]{1,15}$")

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 muse-stock-viewer"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)
    def log_message(self, *a):
        pass
    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/chart":
            q = parse_qs(u.query)
            sym = (q.get("symbol") or [""])[0]
            rng = (q.get("range") or ["2y"])[0]
            interval = (q.get("interval") or ["1d"])[0]
            if not SYMBOL_RE.match(sym) or rng not in ("3mo","6mo","1y","2y","5y","10y") or interval not in ("1d","1wk"):
                return self.send_json({"error": "bad params"}, 400)
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(sym)}?range={rng}&interval={interval}"
            try:
                return self.send_json(fetch_json(url))
            except Exception as e:
                return self.send_json({"error": str(e)}, 502)
        if u.path == "/api/quote":
            q = parse_qs(u.query)
            sym = (q.get("symbol") or [""])[0]
            if not SYMBOL_RE.match(sym):
                return self.send_json({"error": "bad symbol"}, 400)
            url = (f"https://query1.finance.yahoo.com/ws/fundamental/v1/financials/{quote(sym)}")
            try:
                return self.send_json(fetch_json(url))
            except Exception:
                # fundamentals are best-effort; empty object is fine
                return self.send_json({})
        return super().do_GET()

if __name__ == "__main__":
    print(f"Muse Stock Viewer: http://localhost:{PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
