// Unit test for the chunked price-loading pure logic in public/index.html.
// Run: node tests/chunked-load.test.mjs
import { readFileSync } from "node:fs";
import assert from "node:assert";

const html = readFileSync(new URL("../public/index.html", import.meta.url), "utf8");
const m = html.match(/\/\* CHUNKED_LOAD_PURE_START \*\/([\s\S]*?)\/\* CHUNKED_LOAD_PURE_END \*\//);
assert(m, "pure section markers not found");
const { LOAD_CHUNK, LOAD_CACHE_TTL, chunkSymbols, serializeAnalysis,
        deserializeAnalysis, cacheFresh } =
  new Function(m[1] + ";return{LOAD_CHUNK,LOAD_CACHE_TTL,chunkSymbols,serializeAnalysis,deserializeAnalysis,cacheFresh}")();

assert.strictEqual(LOAD_CHUNK, 10);
assert.strictEqual(LOAD_CACHE_TTL, 15 * 60 * 1000);

// 91 symbols (the reported TradingView-import case) -> 9x10 + 1, never >10.
const syms91 = Array.from({ length: 91 }, (_, i) => "SYM" + i);
const chunks = chunkSymbols(syms91);
assert.deepStrictEqual(chunks.map(c => c.length), [10, 10, 10, 10, 10, 10, 10, 10, 10, 1]);
assert.deepStrictEqual(chunks.flat(), syms91); // order preserved, none lost
assert.deepStrictEqual(chunkSymbols([]), []);
assert.deepStrictEqual(chunkSymbols(["A"]), [["A"]]);
assert.deepStrictEqual(chunkSymbols(syms91.slice(0, 60)).map(c => c.length),
  [10, 10, 10, 10, 10, 10]);

// Cache round-trip keeps the summary + sparkline closes, drops full bars.
const bars = Array.from({ length: 250 }, (_, i) => ({ ts: i, o: i, h: i, l: i, c: 100 + i, v: i }));
const d = { price: 349, prev: 348, chg: 0.29, chg1m: 1, chg6m: 2, dev200: 3,
  dev25: 0.5, rsi: 55, s7: 1, s25: 2, s75: 3, s200: 4, label: "uptrend",
  baseLabel: "uptrend", turningDays: null, events: [{ kind: "gc", daysAgo: 1 }],
  gc: true, dc: false, volume: 123, volAvg20: 100, volRatio: 1.23,
  bbPctB: 0.8, bandWalkDays: 0, bars };
const entry = { at: 1_000_000, d: serializeAnalysis(d) };
assert.strictEqual(entry.d.spark.length, 90);
assert.strictEqual(entry.d.spark.at(-1), 349);
assert(!("bars" in entry.d));
const back = deserializeAnalysis(entry);
assert.strictEqual(back.price, 349);
assert.strictEqual(back.label, "uptrend");
assert.deepStrictEqual(back.events, [{ kind: "gc", daysAgo: 1 }]);
assert.strictEqual(back.bars.length, 90);
assert.strictEqual(back.bars.at(-1).c, 349);
assert.strictEqual(deserializeAnalysis(null), null);
assert.strictEqual(deserializeAnalysis({ at: 1, d: {} }), null);

// Freshness: inside 15 minutes is fresh, at/past it is stale.
assert(cacheFresh(entry, entry.at));
assert(cacheFresh(entry, entry.at + LOAD_CACHE_TTL - 1));
assert(!cacheFresh(entry, entry.at + LOAD_CACHE_TTL));
assert(!cacheFresh(null, entry.at));
assert(!cacheFresh({ at: entry.at, d: {} }, entry.at));

console.log("chunked-load tests passed");
