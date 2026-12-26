// Unit test for the TradingView import pure logic in public/index.html.
// Run: node tests/tradingview-import.test.mjs
import { readFileSync } from "node:fs";
import assert from "node:assert";

const html = readFileSync(new URL("../public/index.html", import.meta.url), "utf8");
const m = html.match(/\/\* TV_IMPORT_PURE_START \*\/([\s\S]*?)\/\* TV_IMPORT_PURE_END \*\//);
assert(m, "pure section markers not found");
const { parseTradingViewList, buildImportPreview, applyImportToState,
        undoImportFromState, allTagCounts, tvSanitizeTag } =
  new Function(m[1] + ";return{parseTradingViewList,buildImportPreview,applyImportToState,undoImportFromState,allTagCounts,tvSanitizeTag}")();

// Sample: JP stock, JP ETF, alphanumeric JP code, US stock, US ETF,
// class share, same symbol in two sections, FX, crypto, index, OTC,
// unknown exchange, bare symbol, empty section, section with comma.
const sample = [
  "###防衛",
  "TSE:7011,NASDAQ:KTOS",
  "###半導体, AI",
  "NASDAQ:NVDA,TSE:8035",
  "###ETF",
  "NYSEARCA:SPY,TSE:1306",
  "###その他",
  "NYSE:BRK.B,TSE:186A,NASDAQ:NVDA",
  "###",
  "NASDAQ:AAPL",
  "OANDA:USDJPY,BINANCE:BTCUSDT,TVC:SPX,OTC:ABCD,FOO:XYZ,AAPL",
].join("\n");

const parsed = parseTradingViewList(sample);
const bySym = Object.fromEntries(parsed.items.map(i => [i.sym, i]));
assert.deepStrictEqual(Object.keys(bySym).sort(),
  ["1306.T", "186A.T", "7011.T", "8035.T", "AAPL", "BRK-B", "KTOS", "NVDA", "SPY"]);
assert.deepStrictEqual(bySym["NVDA"].tags, ["半導体・ AI", "その他"]); // multi-section accumulates
assert.deepStrictEqual(bySym["7011.T"].tags, ["防衛"]);
assert.deepStrictEqual(bySym["AAPL"].tags, []); // empty section = no tag
assert.strictEqual(tvSanitizeTag(" a,b "), "a・b");
assert.deepStrictEqual(parsed.excluded.map(e => e.reason),
  ["fx", "crypto", "index", "otc", "unknown_exchange", "no_exchange"]);

// Preview against an existing watchlist containing NVDA and AAPL.
const suggest = sym => sym.endsWith(".T") ? "その他（日）" : "その他（米）";
const preview = buildImportPreview(parsed, ["NVDA", "AAPL"], suggest);
assert.deepStrictEqual(preview.counts,
  { jp: 4, us: 5, total: 9, added: 7, existing: 2, excluded: 6, untagged: 1 });
assert.strictEqual(preview.tagCounts["防衛"], 2);
assert.strictEqual(preview.tagCounts["その他"], 3);

// Apply: existing NVDA keeps category/memo, only tags are added.
const before = {
  watch: [
    { sym: "NVDA", name: "NVIDIA", cat: "AI・半導体" },
    { sym: "AAPL", name: "Apple", cat: "メガテック" },
  ],
  tags: { NVDA: "watch-me" },
};
const memos = { NVDA: "keep this memo" };
const { state, batch, result } = applyImportToState(before, preview, "b1");
assert.strictEqual(result.added, 7);
assert.strictEqual(result.tagAddedSymbols, 1); // NVDA only; AAPL untagged
assert.strictEqual(state.watch.length, 9);
assert.strictEqual(state.watch.find(w => w.sym === "NVDA").cat, "AI・半導体");
assert.strictEqual(memos.NVDA, "keep this memo"); // memos never touched
assert.strictEqual(state.tags.NVDA, "watch-me, 半導体・ AI, その他");
assert.strictEqual(state.watch.find(w => w.sym === "7011.T").cat, "その他（日）");
assert.strictEqual(state.tags["7011.T"], "防衛");
assert.strictEqual(allTagCounts(state.watch, state.tags)["防衛"], 2);

// Undo restores the pre-import state exactly.
const restored = undoImportFromState(state, batch);
assert.deepStrictEqual(restored.watch, before.watch);
assert.deepStrictEqual(restored.tags, before.tags);

console.log("tradingview-import tests passed");
