#!/usr/bin/env python3
"""Muse Stock Viewer - zero-dependency server (Python stdlib only).
Serves the static frontend and proxies Yahoo Finance chart/quote APIs
(unofficial). JP (.T) and US symbols only.
"""
import concurrent.futures, html, http.cookiejar, json, os, re, threading, time, urllib.request, urllib.error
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

QUOTE_CHUNK = 10  # symbols per Yahoo batch-quote request

def _fetch_quotes_chunk(symbols):
    """One batch-quote request for at most QUOTE_CHUNK symbols.
    Returns the raw quoteResponse result list."""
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
    return data.get("quoteResponse", {}).get("result", []) or []


def _chunks(items, size=QUOTE_CHUNK):
    return [items[i:i + size] for i in range(0, len(items), size)]

def fetch_quotes(symbols):
    """Batch quote: price, day change %, market cap.

    Yahoo's unofficial batch endpoint can reject large symbol lists
    wholesale (reported around 60+ symbols: the whole request fails and
    every symbol comes back empty), so requests are split into chunks
    of QUOTE_CHUNK. A failed chunk is skipped rather than failing the
    whole batch; only if every chunk fails is the error raised.
    """
    results = []
    last_error = None
    for chunk in _chunks(symbols):
        try:
            results.extend(_fetch_quotes_chunk(chunk))
        except Exception as e:
            last_error = e
    if not results and last_error is not None:
        raise last_error
    out = []
    for q in results:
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


def _raw(v):
    return v.get("raw") if isinstance(v, dict) else v

def fetch_fundamentals(symbols):
    """Normalized fundamentals per symbol via quoteSummary (crumb session).
    Best-effort: symbols that fail come back with null fields."""
    with _crumb_lock:
        opener, crumb = (_crumb["opener"], _crumb["value"]) if _crumb["value"] else _new_crumb()
    mods = "assetProfile,summaryDetail,defaultKeyStatistics,financialData,price"
    def one(sym, opener=opener, crumb=crumb):
        url = (f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{quote(sym)}"
               f"?modules={mods}&crumb={quote(crumb)}")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            data = json.loads(opener.open(req, timeout=20).read().decode("utf-8"))
            q = data["quoteSummary"]["result"][0] or {}
        except Exception:
            return {"symbol": sym}
        prof = q.get("assetProfile") or {}
        sd = q.get("summaryDetail") or {}
        ks = q.get("defaultKeyStatistics") or {}
        fd = q.get("financialData") or {}
        pr = q.get("price") or {}
        market_cap = _raw(pr.get("marketCap"))
        fcf = _raw(fd.get("freeCashflow"))
        return {
            "symbol": sym,
            "name": pr.get("longName") or pr.get("shortName"),
            "sector": prof.get("sector"),
            "industry": prof.get("industry"),
            "forwardPE": _raw(sd.get("forwardPE")),
            "trailingPE": _raw(sd.get("trailingPE")),
            "priceToBook": _raw(ks.get("priceToBook")),
            "psr": _raw(sd.get("priceToSalesTrailing12Months")),
            "evEbitda": _raw(ks.get("enterpriseToEbitda")),
            # FCF yield = free cash flow / market cap (either may be missing)
            "fcfYield": (fcf / market_cap) if (fcf is not None and market_cap) else None,
            "roe": _raw(fd.get("returnOnEquity")),
            "roa": _raw(fd.get("returnOnAssets")),
            "opMargin": _raw(fd.get("operatingMargins")),
            "profitMargin": _raw(ks.get("profitMargins")),
            "revGrowth": _raw(fd.get("revenueGrowth")),
            "divYield": _raw(sd.get("dividendYield")),
            "targetPrice": _raw(fd.get("targetMeanPrice")),
            "analystCount": _raw(fd.get("numberOfAnalystOpinions")),
            "recommendation": fd.get("recommendationKey"),
            "marketCap": market_cap,
            "currency": pr.get("currency"),
        }
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        return list(ex.map(one, symbols))


def fetch_spark(symbols):
    """Batch daily closes via Yahoo spark (<=20 symbols/call; no volume).
    Returns {symbol: {timestamp, close, volume, name}}; missing on failure."""
    with _crumb_lock:
        opener, crumb = (_crumb["opener"], _crumb["value"]) if _crumb["value"] else _new_crumb()
    for attempt in (1, 2):
        url = ("https://query1.finance.yahoo.com/v7/finance/spark?symbols="
               + ",".join(quote(s) for s in symbols)
               + "&range=2y&interval=1d&crumb=" + quote(crumb))
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            data = json.loads(opener.open(req, timeout=60).read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            if e.code in (401, 403) and attempt == 1:
                with _crumb_lock:
                    opener, crumb = _new_crumb()
                continue
            raise
    out = {}
    for item in data.get("spark", {}).get("result", []):
        try:
            r = item["response"][0]
            q = r["indicators"]["quote"][0]
            meta = r.get("meta") or {}
            out[item["symbol"]] = {
                "timestamp": r.get("timestamp") or [],
                "close": q.get("close") or [],
                "volume": q.get("volume") or [],
                "name": meta.get("longName") or meta.get("shortName"),
            }
        except Exception:
            continue
    return out

# Nasdaq-100 constituents from the Wikipedia table, cached in-process.
# On fetch/parse failure the endpoint returns an error and the frontend
# continues screening with the other two markets, saying so explicitly.
_constituents_cache = {"at": 0, "rows": None}
_constituents_lock = threading.Lock()

def fetch_nasdaq100():
    with _constituents_lock:
        if _constituents_cache["rows"] and time.time() - _constituents_cache["at"] < 12 * 3600:
            return _constituents_cache["rows"]
        url = "https://en.wikipedia.org/wiki/List_of_NASDAQ-100_companies"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
        rows = []
        for tm in re.finditer(r'<table class="wikitable[^"]*"[^>]*>(.*?)</table>', page, re.S):
            trs = re.findall(r"<tr[^>]*>(.*?)</tr>", tm.group(1), re.S)
            if len(trs) < 50:
                continue
            def cells(r):
                return [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                        for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
            head = cells(trs[0])
            if not head or head[0] != "Ticker":
                continue
            for r in trs[1:]:
                c = cells(r)
                if len(c) >= 4 and SYMBOL_RE.match(c[0]):
                    rows.append([c[0], c[1], c[3]])  # ticker, company, ICB industry
            if rows:
                break
        if len(rows) < 50:
            raise RuntimeError("constituent table not found")
        _constituents_cache.update(at=time.time(), rows=rows)
        return rows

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
            try:
                return self.send_json({"fundamentals": fetch_fundamentals([sym])[0]})
            except Exception:
                # fundamentals are best-effort; empty object is fine
                return self.send_json({})
        if u.path == "/api/spark":
            q = parse_qs(u.query)
            syms = [s for s in (q.get("symbols") or [""])[0].split(",") if s]
            if not syms or len(syms) > 20 or not all(SYMBOL_RE.match(s) for s in syms):
                return self.send_json({"error": "bad symbols"}, 400)
            try:
                return self.send_json({"spark": fetch_spark(syms)})
            except Exception as e:
                return self.send_json({"error": str(e)}, 502)
        if u.path == "/api/fundamentals":
            q = parse_qs(u.query)
            syms = [s for s in (q.get("symbols") or [""])[0].split(",") if s]
            if not syms or len(syms) > 80 or not all(SYMBOL_RE.match(s) for s in syms):
                return self.send_json({"error": "bad symbols"}, 400)
            try:
                return self.send_json({"fundamentals": fetch_fundamentals(syms)})
            except Exception as e:
                return self.send_json({"error": str(e)}, 502)
        if u.path == "/api/constituents":
            q = parse_qs(u.query)
            if (q.get("index") or [""])[0] != "nasdaq100":
                return self.send_json({"error": "bad index"}, 400)
            try:
                return self.send_json({"constituents": fetch_nasdaq100(),
                                       "source": "Wikipedia: List of NASDAQ-100 companies"})
            except Exception as e:
                return self.send_json({"error": str(e)}, 502)
        return super().do_GET()

if __name__ == "__main__":
    print(f"Muse Stock Viewer: http://localhost:{PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
