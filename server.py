#!/usr/bin/env python3
"""Muse Stock Viewer - zero-dependency server (Python stdlib only).
Serves the static frontend and proxies Yahoo Finance chart/quote APIs
(unofficial). JP (.T) and US symbols only.
"""
import http.cookiejar, json, os, re, threading, urllib.request, urllib.error
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, quote

PORT = int(os.environ.get("PORT", "8765"))
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
SYMBOL_RE = re.compile(r"^[A-Za-z0-9.\-^=]{1,15}$")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))

# The batch quote endpoint (market cap, day change %) needs a Yahoo crumb
# tied to a session cookie. Cache both; refresh once on 401/403.
_crumb_lock = threading.Lock()
_crumb = {"opener": None, "value": None}

def _new_crumb():
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    try:  # sets the session cookie (404 body is fine)
        opener.open(urllib.request.Request("https://fc.yahoo.com", headers={"User-Agent": UA}), timeout=20).read()
    except Exception:
        pass
    req = urllib.request.Request("https://query1.finance.yahoo.com/v1/test/getcrumb", headers={"User-Agent": UA})
    value = opener.open(req, timeout=20).read().decode("utf-8").strip()
    _crumb["opener"], _crumb["value"] = opener, value
    return opener, value

def fetch_quotes(symbols):
    """Batch quote: price, day change %, market cap. Up to ~200 symbols/call."""
    with _crumb_lock:
        opener, crumb = (_crumb["opener"], _crumb["value"]) if _crumb["value"] else _new_crumb()
        for attempt in (1, 2):
            url = ("https://query1.finance.yahoo.com/v7/finance/quote?symbols="
                   + ",".join(quote(s) for s in symbols)
                   + "&crumb=" + quote(crumb))
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                data = json.loads(opener.open(req, timeout=30).read().decode("utf-8"))
                break
            except urllib.error.HTTPError as e:
                if e.code in (401, 403) and attempt == 1:
                    opener, crumb = _new_crumb()
                    continue
                raise
    out = []
    for q in data.get("quoteResponse", {}).get("result", []):
        out.append({
            "symbol": q.get("symbol"),
            "name": q.get("longName") or q.get("shortName"),
            "price": q.get("regularMarketPrice"),
            "changePercent": q.get("regularMarketChangePercent"),
            "marketCap": q.get("marketCap"),
            "currency": q.get("currency"),
            "marketTime": q.get("regularMarketTime"),
        })
    return out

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
        if u.path == "/api/quotes":
            q = parse_qs(u.query)
            syms = [s for s in (q.get("symbols") or [""])[0].split(",") if s]
            if not syms or len(syms) > 200 or not all(SYMBOL_RE.match(s) for s in syms):
                return self.send_json({"error": "bad symbols"}, 400)
            try:
                return self.send_json({"quotes": fetch_quotes(syms)})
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
