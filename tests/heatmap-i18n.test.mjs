// Heatmap localization: every sector in both universes must have a label in
// both UI languages, and HEATMAP_NAME_JA must only carry sourced Japanese
// names for S&P 500 symbols.
import { readFileSync } from "node:fs";
import assert from "node:assert";

const data = readFileSync(new URL("../public/heatmap-data.js", import.meta.url), "utf8");
const html = readFileSync(new URL("../public/index.html", import.meta.url), "utf8");

const { HEATMAP_UNIVERSES, HEATMAP_NAME_JA } = new Function(
  data + ";return {HEATMAP_UNIVERSES, HEATMAP_NAME_JA};")();

function extractMap(name) {
  const m = html.match(new RegExp("const " + name + "=(\\{[^}]*\\});"));
  assert(m, name + " not found in index.html");
  return new Function("return " + m[1])();
}
const SECTOR_EN = extractMap("SECTOR_EN");
const SECTOR_JA = extractMap("SECTOR_JA");

// GICS sectors (S&P 500) must localize to Japanese; Nikkei sectors to English.
for (const [, , sector] of HEATMAP_UNIVERSES.sp500)
  assert(SECTOR_JA[sector], `no JA label for GICS sector: ${sector}`);
for (const [, , sector] of HEATMAP_UNIVERSES.nikkei)
  assert(SECTOR_EN[sector], `no EN label for Nikkei sector: ${sector}`);
// Standard GICS Japanese names.
assert.equal(SECTOR_JA["Information Technology"], "情報技術");
assert.equal(SECTOR_JA["Communication Services"], "コミュニケーション・サービス");
assert.equal(SECTOR_JA["Consumer Discretionary"], "一般消費財");
assert.equal(SECTOR_JA["Consumer Staples"], "生活必需品");
assert.equal(SECTOR_JA["Industrials"], "資本財");
assert.equal(SECTOR_JA["Utilities"], "公益事業");

// Japanese symbol names: keys are S&P 500 symbols, values contain Japanese.
const spSyms = new Set(HEATMAP_UNIVERSES.sp500.map(x => x[0]));
const JP = /[\u3040-\u30ff\u4e00-\u9fff]/;
for (const [sym, name] of Object.entries(HEATMAP_NAME_JA)) {
  assert(spSyms.has(sym), `HEATMAP_NAME_JA key not in S&P 500: ${sym}`);
  assert(JP.test(name), `HEATMAP_NAME_JA[${sym}] has no Japanese: ${name}`);
}
const coverage = Object.keys(HEATMAP_NAME_JA).length;
assert(coverage >= 350, `JA name coverage too low: ${coverage}`);
console.log(`heatmap-i18n tests passed (JA names ${coverage}/${HEATMAP_UNIVERSES.sp500.length})`);
