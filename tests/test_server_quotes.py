"""Unit tests for server.fetch_quotes chunking (no network).

Run: python3 -m unittest tests.test_server_quotes  (from repo root)
 or: python3 tests/test_server_quotes.py
"""
import json
import os
import sys
import unittest
from unittest import mock
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import server


class FakeResponse:
    def __init__(self, payload):
        self._body = json.dumps(payload).encode()

    def read(self):
        return self._body


class FakeOpener:
    """Records requested symbol lists; can fail selected chunks."""

    def __init__(self, fail_first_symbol=None):
        self.requests = []
        self.fail_first_symbol = fail_first_symbol

    def open(self, req, timeout=None):
        qs = parse_qs(urlparse(req.full_url).query)
        syms = qs["symbols"][0].split(",")
        self.requests.append(syms)
        if self.fail_first_symbol and syms[0] == self.fail_first_symbol:
            raise OSError("simulated chunk failure")
        result = [{"symbol": s, "regularMarketPrice": 100.0,
                   "regularMarketChangePercent": 1.0, "marketCap": 10**9}
                  for s in syms]
        return FakeResponse({"quoteResponse": {"result": result}})


class FetchQuotesChunkingTest(unittest.TestCase):
    def run_fetch(self, symbols, opener):
        with mock.patch.dict(server._crumb, {"opener": opener, "value": "crumb"}):
            return server.fetch_quotes(symbols)

    def test_91_symbols_split_into_chunks_of_10(self):
        opener = FakeOpener()
        syms = ["SYM%d" % i for i in range(91)]
        out = self.run_fetch(syms, opener)
        self.assertEqual([len(r) for r in opener.requests],
                         [10] * 9 + [1])
        self.assertEqual([q["symbol"] for q in out], syms)
        self.assertTrue(all(q["price"] == 100.0 for q in out))

    def test_failed_chunk_does_not_sink_the_batch(self):
        opener = FakeOpener(fail_first_symbol="SYM10")  # second chunk
        syms = ["SYM%d" % i for i in range(25)]
        out = self.run_fetch(syms, opener)
        got = [q["symbol"] for q in out]
        self.assertEqual(len(got), 15)
        self.assertNotIn("SYM10", got)
        self.assertIn("SYM0", got)
        self.assertIn("SYM24", got)

    def test_all_chunks_failing_raises(self):
        opener = FakeOpener(fail_first_symbol="SYM0")
        with self.assertRaises(OSError):
            self.run_fetch(["SYM0", "SYM1"], opener)

    def test_chunks_helper(self):
        self.assertEqual(server._chunks(list(range(21))),
                         [list(range(10)), list(range(10, 20)), [20]])
        self.assertEqual(server._chunks([]), [])


if __name__ == "__main__":
    unittest.main()
