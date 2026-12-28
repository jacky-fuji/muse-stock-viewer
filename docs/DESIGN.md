# Design & Layout Spec — Muse Stock Viewer

This document exists so that another Muse (or any AI agent / developer) can
recreate this dashboard faithfully — same layout, colors, and interactions —
without guessing. All values below are extracted from the actual code
(`public/index.html`, `server.py`). If code and this spec disagree, code wins;
please update this spec in the same commit.

## 1. Product shape

- Single-page stock watch dashboard with dark / light themes. **Japanese (.T) and US
  symbols only.**
- Zero-dependency: Python 3.8+ stdlib server (`server.py`, default port
  8765, `PORT` env override) serving one static file `public/index.html`
  (vanilla JS + Canvas, no build step, no CDN).
- Server proxies Yahoo Finance APIs (**unofficial**):
  `GET /api/chart?symbol=&range=&interval=`, batch quotes
  `GET /api/quotes?symbols=` (≤200, crumb session), normalized fundamentals
  `GET /api/fundamentals?symbols=` (≤80, quoteSummary assetProfile /
  summaryDetail / defaultKeyStatistics / financialData / price, fetched
  concurrently server-side; per-symbol failures return null fields) and
  `GET /api/quote?symbol=` (single-symbol fundamentals),
  `GET /api/spark?symbols=` (≤20, batch daily closes, no volume), plus
  `GET /api/constituents?index=nasdaq100` (Wikipedia "List of NASDAQ-100
  companies" table parsed server-side, 12h in-process cache; error JSON on
  failure so the frontend can continue with the other markets). Symbol regex
  `^[A-Za-z0-9.\-^=]{1,15}$`; ranges `3mo|6mo|1y|2y|5y|10y`;
  intervals `1d|1wk`.
- User state (watchlist, memos, tags, alerts, previous labels, language, theme,
  screening preset/result/entry-tracking, Nasdaq-100 constituent cache)
  lives only in browser `localStorage`. Nothing is sent anywhere else.
- UI languages: English (default) and Japanese, switcher always visible in
  the header top-right (`EN` / `日本語` buttons).
- Theme: dark / light toggle button (☾ in dark, ☀ in light) in the header,
  immediately left of the language switcher. Initial theme follows
  `prefers-color-scheme`; toggling persists `theme` in localStorage.
  Applied as `data-theme` on `<html>` by an inline head script (no flash).
  Canvas chart colors are read from the CSS variables at draw time, so
  sparklines/candles/MACD histogram follow the theme; toggling re-renders.

Design language: **high-density minimal financial terminal** (TradingView /
Koyfin style). Sharp corners (radius 2–4px, cards 3px), 1px hairline
borders, no drop shadows or hover lift on cards, outline label badges
instead of filled pills, monospace tabular numbers, neutral charcoal
dark background, matte green/red. Avoid generic SaaS styling: large
radius, floating cards, pill chips, saturated gradients, slate-blue
backgrounds.

## 2. Color system (exact hex values)

| Token | Hex | Use |
|---|---|---|
| `--bg` | `#0c0c0e` | page background (neutral charcoal), header, chart sheet |
| `--card` | `#141416` | tiles, ticker bar, summary, inputs |
| `--text` | `#e8e8ea` | primary text |
| `--muted` | `#9a9aa2` | secondary text, captions, inactive tabs |
| `--green` | `#2ea36b` | **up / good** (matte; positive change, Uptrend badge, up candles, sparkline up) |
| `--red` | `#da4f4f` | **down / danger** (matte; negative change, Watch & Overheated badges, down candles) |
| `--neutral` | `#8a8a93` | Neutral / Oversold badge |
| `--accent` | `#5b8db8` | desaturated steel blue: active-tab underline, focus/active borders, MACD line, volume-by-price (`rgba(91,141,184,.5)`) |
| `--amber` | `#c98a2d` | volume ratio ≥ 2x highlight, MA short, MACD signal, volume average line |
| `--border` | `#26262a` | 1px hairlines everywhere |
| MA short | `#c98a2d` | MA25 daily / MA13 weekly; MACD signal line |
| MA mid | `#5b8db8` | MA75 daily / MA26 weekly |
| MA long | `#8a7ca8` | MA200 daily / MA52 weekly; RSI line |
| Bollinger | `--grid` | ±2σ bands |
| Axis (`--grid`) | `#3a3a40` | MACD zero line, RSI 30/70 lines |
| `--overlay` | `rgba(0,0,0,.72)` | chart modal backdrop |

Light theme (`:root[data-theme="light"]`, `color-scheme: light`; dark is
`color-scheme: dark`):

| Token | Dark | Light |
|---|---|---|
| `--bg` | `#0c0c0e` | `#f4f4f5` |
| `--card` | `#141416` | `#ffffff` |
| `--text` | `#e8e8ea` | `#1c1c1f` |
| `--muted` | `#9a9aa2` | `#5f5f68` |
| `--green` | `#2ea36b` | `#1e7f4f` |
| `--red` | `#da4f4f` | `#c23333` |
| `--neutral` | `#8a8a93` | `#6b6b74` |
| `--accent` | `#5b8db8` | `#3d6f9e` |
| `--amber` | `#c98a2d` | `#a66a12` |
| `--border` | `#26262a` | `#dcdce0` |
| `--grid` | `#3a3a40` | `#c4c4ca` |
| `--overlay` | `rgba(0,0,0,.72)` | `rgba(24,24,27,.45)` |

Green/red are deepened in light mode for contrast on white; the meaning
never changes. Strong color fills are reserved for true signals:
heatmap tiles (±3% saturation), the Overheated badge's light red tint,
and the amber volume-ratio ≥ 2x highlight.

**Color rule (non-negotiable): green = up/good, red = down/danger,
grey = neutral.** Never invert (e.g. Japanese-market red-up convention is
explicitly NOT used).

## 3. Typography & spacing

- Font stack: `system-ui, -apple-system, "Segoe UI", sans-serif`.
  Numbers use `--font-mono: ui-monospace, "SF Mono", SFMono-Regular,
  Menlo, Consolas, "Liberation Mono", monospace` — tickers, prices,
  day change, metric values, volume, index values, heatmap tile labels,
  zoom level, canvas pane labels — always with
  `font-variant-numeric: tabular-nums` so columns never jitter.
- Hierarchy: price 20px/700 mono > day change 13px/600 mono >
  metric value 13px/500 mono > caption 10px muted uppercase
  (letter-spacing `.04em`) / footer 11px muted. Company name 15px bold
  (first, ellipsis), ticker 11px muted mono below it. H1 15px;
  H2 section headings 12px/700 uppercase letter-spacing `.08em` muted,
  margin `14px 0 6px`. Chip 10px/600. Buttons 13px.
- Page padding `10px 12px`; content max-width 1600px centered.
- Grid gap 6px (dense card type — cards stay separate boxes, tightly
  packed; not a 1px table). Card padding `10px 11px`, radius 3px,
  1px border, internal zone gap 7px. Summary padding `9px 12px`,
  radius 3px, 1px border. Buttons/inputs radius 3px, min-height 40px
  (header actions 36px, tabs 44px). Chart sheet radius 3px, padding
  12px, max-width 1100px, margin 12px auto, 1px border.
- No card shadows, no hover lift: hover only shifts border color to
  `--muted`, press to `--accent` (120ms border transition). The only
  shadow left is the hamburger dropdown (functional overlay).

## 4. Layout structure (top to bottom)

1. **Sticky header** (`position:sticky; top:0`, bg `--bg`, bottom border,
   padding `4px 12px`, flex **wrap**, gap `2px 10px`):
   title left → primary tab nav (`Overview` / `Tiles` / `List` /
   `Heatmap` / `Screening` / `Alerts`, **wraps onto multiple rows —
   no horizontal scrolling anywhere in the UI**) → header actions
   pushed right (theme ☾/☀, EN / 日本語).
   Tabs are borderless text buttons, inactive muted; **active tab =
   bold `--text` with a 2px `--accent` underline** (inset box-shadow),
   never a filled pill. Other active toggles (language, universe,
   timeframe) = `--accent` text/border on a 10% accent tint.
   Below 900px (phone + foldable unfolded) the header actions collapse
   into a **hamburger menu** (44px button, dropdown panel) holding
   theme, language, refresh-data, add-symbol, and theme presets;
   below 560px the title hides; tabs wrap beside the hamburger.
   All tap targets ≥44px. Menu closes on outside click / Esc.
2. **Information architecture — one job per tab, short pages.**
   The old single long page (summary + indices + controls + watchlist)
   is split: **Overview (default)** carries indices → summary →
   signals → categories → top movers; Tiles/List carry only the
   watchlist + a compact controls row; Heatmap / Screening / Alerts
   carry only their own content. No tab repeats another tab's blocks.
   - **Overview (default)**: latest alerts first (only when alerts exist),
     then the **Early-Move Watcher summary** (see §8: counts by market
     🇯🇵 Nikkei 225 / 🇺🇸 S&P 500 / 🇺🇸 Nasdaq-100, new-entry count, last run
     time, top-6 candidate cards picked with market balance — up to 2 per
     market group, then filled by score; one muted line when not run yet or
     no candidates), a hairline divider, then Market Indices as a **slim ticker bar**
     (~40px per row, single bordered strip, items separated by 1px
     hairlines via `gap:1px` on a `--border` background, **wrapping
     onto multiple rows on narrow widths — never horizontally
     scrollable**; each item `flex:1 1 150px` so rows fill evenly; ≤560px items go
     two-per-row with the name on its own line above value + change;
     Nikkei 225 `^N225`, S&P 500 `^GSPC`, NASDAQ `^IXIC`, SOX `^SOX`,
     VIX `^VIX`, USD/JPY `JPY=X`, US 10Y `^TNX`, US Bonds `AGG`,
     Bitcoin `BTC-USD`; muted uppercase name, mono value, mono day
     change % green/red with ▲▼, click/Enter opens chart). Indices
     deliberately do NOT reuse the symbol-tile box design. → Summary card (label distribution
     counts + muted JP/US-only / delayed-data note) → Signals
     (MACD golden/dead cross, RSI ≥70, RSI ≤30 chip groups, click
     opens chart) → Categories (chips with counts, flag-prefixed names,
     click jumps to Tiles filtered) → Top movers (5 largest |day change|
     rows) → "View watchlist" button.
   - **Controls row** (Tiles/List only): category filter `<select>`
     (All + categories present only — zero-item categories never appear on
     display surfaces; flag-prefixed labels), add-symbol input (placeholder
     `e.g. AAPL or 7203.T`), suggested-category `<select>` (see §12;
     suggestion refreshes from a fundamentals lookup when the symbol input
     changes, user can override, country mismatch shows an amber warning),
     Add button, theme-preset `<select>` + "Add preset" button (see §10).
     Below 560px add/preset hide here (they live in the hamburger menu,
     which carries the same add + category controls); category filter stays.
3. **Main view** per selected tab (Overview is the default):   - **Tiles**: responsive tile grid (see §5).
   - **List**: full-width card rows (not a table), same zones as tiles
     laid out horizontally — header zone / price zone / metrics grid —
     with a footer line (category · tags). Volume = latest day,
     compact (EN K/M/B, JA 万/億), shown small under the volume-ratio
     cell in both tile and list views; volume ratio = latest volume ÷ mean of
     prior 20 trading days (today excluded), shown as e.g. `1.8x`,
     amber-bold highlight when ≥ 2x; `—` when no volume data.
     Row click opens chart. See §5 for the exact grid.
   - **Screening**: preset toggle (Early-Move Watcher / Dips-turns watchlist),
     run button + progress, funnel lines, candidate card grid (see §8).
   - **Alerts**: stacked summary cards, or muted empty-state text.

## 5. Card grid & card anatomy (tiles and list rows)

Cards are information-dense, so every card is divided into clear zones
with consistent alignment. The same zones appear in tile view (stacked
vertically) and list view (laid out horizontally); only the arrangement
changes. Height may grow — readability wins over compactness.

- Tile grid: `repeat(auto-fill, minmax(260px, 1fr))`, gap 6px.
  - ≤560px (phone portrait / folded): `minmax(168px, 1fr)`.
  - 700–1100px (foldable unfolded intermediate width): `minmax(220px, 1fr)`.
  - >1100px (PC wide): 260px minimum as above.
- Card zones, top→bottom in a tile:
  1. **Header zone** (`.card-head`, flex, space-between, min-height 34px):
     left = company name first (15px bold, ellipsis) over ticker symbol
     (11px muted mono);
     right = **label badge at top-right** (outline style: radius 2px,
     1px border in the label color, text/icon in the label color,
     background = label color at 8% tint, padding `1px 6px`,
     10px/600, letter-spacing `.04em`, never wraps, inline-flex).
     Badge color: Uptrend → green; Watch / Overheated → red;
     Neutral / Oversold → `--neutral`. **Overheated is the only badge
     with a stronger fill** (20% red tint, weight 700) so it still
     pops. Each badge carries an 11px inline SVG icon
     (stroke `currentColor`, width 2.2, no emoji):
     Uptrend = trending-up arrow, Overheated = flame outline,
     Watch = eye, Oversold = down-arrow in circle, Neutral = minus.
  2. **Price zone** (`.price-row`, baseline-aligned): price
     (20px/700 mono) + day change % (13px/600 mono, two decimals, sign
     always shown, green if ≥0 else red) prefixed with a small ▲/▼
     arrow (10px, `aria-hidden`) so direction never relies on color
     alone. Same mono treatment in the index ticker bar.
  3. **Sparkline** (tiles only): Canvas, last 90 daily closes, 2× device
     pixels, height 70 CSS px (140 backing), line width 3 (backing),
     green if last ≥ first else red, 8px vertical padding. A vertical
     gradient fill under the line (line color at 11% alpha → transparent)
     and an end-point dot (r=6 backing px, line-color fill, 3px
     `--card`-color ring) mark the latest close.
  4. **Metrics grid** (`.metrics`): 4 aligned columns
     (`repeat(4, 1fr)`, gap 6px, top border + 7px padding),
     each cell = small caption over value:
     `RSI` (one decimal) · `1M` / `1ヶ月` (change vs close 21 trading
     days ago, signed %, green/red) · `vs 200DMA` / `200日線比`
     (price ÷ SMA200 − 1, signed %, green/red, `—` until 200 bars) ·
     `Vol ratio` / `出来高比` (latest volume ÷ prior-20-day mean,
     e.g. `1.8x`, amber-bold when ≥ 2x, `—` when no volume data),
     with the actual latest volume small and muted (11px `.sub`)
     directly under the ratio, compact (EN K/M/B, JA 万/億).
     Captions are 10px muted uppercase; values 13px/500 mono tabular-nums.
     At ≤420px the grid becomes 2×2.
  5. **Footer zone** (`.card-foot`, top border, 11px muted, ellipsis):
     category, plus ` · {tags}` if set.
- **List rows** (`.list-card`): CSS grid
  `minmax(170px,1.1fr) minmax(150px,.8fr) minmax(340px,2fr)`
  (header / price / metrics), gap `7px 20px`, top-aligned (`align-items:start`);
  footer spans the full width. The metrics grid drops its top border
  in this arrangement. At ≤900px it becomes two columns
  (header / price) with the metrics grid full-width below
  (top border restored) — this covers folded phone and unfolded
  foldable widths; the 2×2 metrics rule at ≤420px still applies.
- **Vertical alignment**: tile grid rows stretch to the tallest card,
  but card content is always top-aligned (`.tile` is a flex column with
  `justify-content:flex-start`, grid `align-items:stretch`). A card
  without an extra row (e.g. no signal line) must never center its
  content and leave a blank gap at the top — spare height collects at
  the card bottom, so name/price tops line up across the row.
- Indices are not cards at all — see the ticker bar in §4.
- Whole card is clickable and opens the full chart (§7). Hover only
  shifts the border to `--muted`; press shifts it to `--accent`.
  No lift, no shadow, no scale. Under
  `prefers-reduced-motion: reduce`, transitions and the skeleton
  shimmer are disabled.
- While a symbol's data loads, its tile/list row renders as a
  **skeleton card** (same zones: name/symbol header plus shimmering
  placeholder bars for badge, price, sparkline, metrics; gradient
  `--border → --bg → --border`, 1.2s loop, `pointer-events:none`,
  radius 2px). Ticker-bar values show `…` until their quote arrives.

## 6. Labels (mechanical states, not advice)

Two layers: **crosses are events, labels are states**. A golden cross is a
signal, not a trend; the state label requires persistence.

State label (one per symbol), computed deterministically by walking the
last ~60 daily bars (2y range) as a state machine — no persisted state:
- Turn trigger (MACD golden cross, close reclaiming SMA25, or close
  recovering SMA200) enters `Confirming turn` （転換確認中， yellow-green
  outline, shown with day count, e.g. `転換確認中 3日目`).
- Promotion to `Uptrend` （上昇トレンド） only after ≥5 sessions from the
  trigger **and** price > SMA200, SMA25 > SMA75, SMA25 rising vs 5
  sessions ago, ≥4 of the last 5 closes above their SMA25, and MACD
  histogram > 0. A symbol already satisfying structure + persistence at
  the start of the walk starts as `Uptrend`.
- `Confirming turn` continues while close > SMA25 and MACD histogram > 0.
  False-signal failure — (close < SMA25 and histogram < 0) or 3
  consecutive closes below SMA25 — returns to `Watch` （調整済み監視，
  price < SMA200) or `Neutral` （中立）.
- Demotion hysteresis: `Uptrend` drops only on 3 consecutive closes below
  SMA25, SMA25 < SMA75, or 3 consecutive closes below SMA200. One down
  day never demotes.
- `Overheated` （過熱， RSI(14) ≥ 70) and `Oversold` （売られ過ぎ，
  RSI(14) ≤ 30) are display overrides; the underlying state machine keeps
  running and the chart detail shows the underlying state. Distribution
  counts use the display label.

Signal badges (event layer): events from the last 10 sessions — MACD
golden/dead cross, SMA25 reclaim/break, SMA200 recovery/break — shown as
small outline chips with age (`MACDゴールデンクロス 本日`,
`200日線回復 1日前`; EN `MACD golden cross today`), max 3, on tiles,
list rows, chart detail, and candidate preview. Overview Signals groups
use the same 10-session event definition. The one-line label definition
note sits under the Overview summary; footer notes are a short 4-item
bullet list (data source/delay, mechanical states not advice, valuation
badge/target definitions, screening universe).

Alerts fire on state-label changes only. A label-definition version in
localStorage (`labelDefVer`) makes the first load after a definition
change a baseline reset, so redefinition does not flood alerts.
Early-Move Watcher lane判定 (screening) is a separate definition and is
unchanged.

## 7. Full chart view (modal sheet)

Opened by clicking any tile, list row, ticker-bar index, or screening
candidate card (preview before adding, see §8). Backdrop click or
Close button dismisses. Header row: company name (bold 18px, ellipsis)
with the **state label badge immediately after the name** (tile/list badges
stay top-right), symbol muted mono, `Not in watchlist · Screening
candidate` badge for previews, prev/next buttons when opened from a
candidate list, `Daily` / `Weekly` toggle buttons (active = accent tint),
Close pushed right. Second block: indicator panel (`.detail-metrics`) — price (day change
▲▼ as sub-line), RSI, SMA 25 / 75 / 200 (25/200 with deviation sub-line),
BB %B (band-walk text as sub-line when active, see below), volume
(ratio sub-line), 1M, 6M. Labels 12px semibold muted, values 16px
semibold mono tabular, 11px mono sub-lines, hairline row separators;
grid `auto-fit minmax(128px,1fr)`, 3 columns at ≤560px, no horizontal
scroll. Candidate previews add a lane-badge / score / reasons row.

Chart controls row (above the panes): range preset buttons
(daily `1M` 21 / `3M` 63 / `6M` 126 / `1Y` 250 bars; weekly `6M` 26 /
`1Y` 52 / `3Y` 156 / `5Y` 260 bars; plus `All` / `全期間`), `−` / `+`
zoom buttons, `⤢` reset, a mono muted visible-range label
(`YYYY-MM-DD – YYYY-MM-DD · {bars}`), and a muted hint
(`Wheel / pinch: zoom · drag: pan · double-click: reset`, hidden at
≤560px). Presets anchor to the latest bar; the active preset is
accent-tinted.

**Time-axis zoom.** The chart keeps a visible window `[start, end)` of
bar indices into the full fetched series (default: last 250 daily /
260 weekly bars; min span 20 bars, max = full series). Indicators
(MA, Bollinger, volume average, MACD, RSI) are computed once over the
full series when the chart opens, then sliced to the window, so values
never change with zoom. All four panes share the same window and the
same plot width (140px backing right gutter reserved in every pane),
so time axes align vertically. Gestures on the pane stack
(`.chart-wrap`, `touch-action: pan-y` so vertical page scroll still
works on touch, `overflow: hidden`, no horizontal page scroll):
plain or Ctrl mouse wheel zooms anchored at the cursor (page scroll is
prevented only over the chart), two-finger pinch zooms anchored at the
midpoint (with midpoint pan), one-pointer drag pans horizontally,
double-click / double-tap / `⤢` resets to the default window, and
`−`/`+` zoom anchored at the latest bar. Window is clamped to the
data range. Switching Daily/Weekly refetches and resets the window.
Redraw on window resize while the modal is open.

Four stacked Canvas panes (each full width, 2× backing pixels):

1. **Main pane** (420 CSS px tall): candlesticks (green up / red down,
   body width 60% of slot, min 2px), moving averages
   (daily 25/75/200, weekly 13/26/52; colors per §2), Bollinger Bands
   (20-period, ±2σ, `--grid`), and **volume-by-price on the right**:
   24 price buckets over the visible range, bars in a 140px (backing)
   right gutter, `rgba(91,141,184,.5)`. Visible bars: the zoom window
   (default last 250 daily / last 260 weekly). Price range padded 5%
   top/bottom; volume-by-price is recomputed over the visible window.
   Daily fetch: range `2y`, interval `1d`. Weekly: range `10y`, `1wk`.
2. **Volume pane** (90 CSS px): volume bars aligned with the main pane
   (same visible bars, same 140px right gutter reserved), green on up days
   (close ≥ open) / red on down days at 75% opacity, 20-period average
   volume line `#c98a2d` (20-day daily / 20-week weekly), label top-left
   `Volume (20d avg)` / `出来高 (20d avg)` muted.
3. **MACD pane** (120 CSS px): histogram bars green/red by sign of
   (MACD − signal), MACD line `#5b8db8`, signal `#c98a2d`, zero line
   `--grid`, `MACD` label top-left in muted 24px (backing) mono.
   EMA 12/26, signal EMA 9. Same zoom window as the main pane.
4. **RSI pane** (120 CSS px): RSI(14) line `#8a7ca8`, solid
   guide lines at 30 and 70 (`--grid`), `RSI` label top-left.
   Y scale fixed 0–100. Same zoom window as the main pane.

Below panes: band-walk definition note (muted), then the fundamentals
panel (see below). For watchlist symbols: category move `<select>` (grouped,
flag-prefixed; changing moves immediately with a toast) + memo textarea
(flex-1) + tags input + Save + Remove buttons. For unregistered symbols
(candidate preview): suggested-category `<select>` + "Add to watchlist"
button; after adding, the sheet re-renders in place as the normal
watchlist view without closing. Previewing alone creates no
watchlist/memo/tag/alert records.

**Band-walk days.** Consecutive closes (counting back from the latest)
with Bollinger %B ≥ 0.95. %B ≥ 1.0 = upper-band breakout, 0.95–1.0 =
along the upper band. Displayed as `BB %B 1.19 (band walk day 2 ·
upper-band breakout)` / `BB %B 1.19（バンドウォーク2日目・上限突破）` in the
chart header (definition note below the panes) and appended to the
tile/list footer line when ≥1 day. Not shown when %B < 0.95.

**Fundamentals panel.** Grouped into Valuation / Profitability & growth /
Consensus with a one-line mechanical tally on top
(`Valuation: Cheap (5 cheap / 2 neutral / 0 expensive of 7) ·
Profitability & growth: Low` / `バリュエーション: 割安（7指標中
割安5・中立2・割高0）／収益性・成長: 低`). Typography matches the
indicator panel (12px semibold muted labels, 16px semibold mono values,
hairline separators; grid `auto-fit minmax(215px,1fr)`, 2 columns at
≤560px). Consensus shows target price (mean), gap vs current price,
analyst count, rating, plus a one-line note (small/negative gap =
expectations already priced in; mechanical tally, not investment advice).

Badges: valuation metrics (trailing PER, forward PER, PBR, PSR,
EV/EBITDA, FCF yield, dividend yield) get Cheap / Neutral / Expensive
（割安/中立/割高）; profitability metrics (ROE, operating margin, revenue
growth) get High / Mid / Low （高/中/低）. Judgment is the ratio to the
same-market (JP `.T` vs US), same-**sector** median — sector level, not
industry — computed from already-saved data only: screening candidates
plus every fundamentals response cached in localStorage (`fundCache`,
capped at 400 symbols, oldest pruned). No extra bulk fetching. The
symbol itself is excluded from its pool. Ratio <0.8x = cheap,
0.8–1.25x = neutral, >1.25x = expensive; FCF/dividend yield are
inverted (higher = cheaper) and the dividend-yield median covers
dividend payers only. Non-positive multiples are excluded from medians
and get no badge. Each metric shows `Technology median 35.5x (n=25)` /
`Technology中央値 35.5x（n=25）`. With n<5 the badge falls back to an
absolute basis and labels it (`absolute basis <15.0x / >25.0x` /
`絶対基準 …`): PER (trailing & forward) <15 / 15–25 / >25, PBR <1.5 /
1.5–3 / >3, PSR <2 / 2–5 / >5, EV/EBITDA <10 / 10–18 / >18,
FCF yield >5% / 2–5% / <2%, dividend yield >3% / 1.5–3% / <1.5%;
profitability absolute fallback: ROE ≥15% / ≤8%, operating margin
≥20% / ≤10%, revenue growth ≥15% / ≤5% (negative values are Low).
Overall label: the majority side when it holds at least half of judged
metrics, otherwise "Somewhat cheap/expensive" （やや割安/やや割高）,
else Neutral （中立）; profitability mirrors this with High/Low.
Server fields: PSR = `priceToSalesTrailing12Months`, EV/EBITDA =
`enterpriseToEbitda`, FCF yield = `freeCashflow / marketCap`, consensus
from `targetMeanPrice` / `numberOfAnalystOpinions` /
`recommendationKey` (all best-effort, `—` when unavailable).

## 8. Screening (mechanical)

Two presets, toggle at the top of the Screening tab (persisted
`screenPreset`):

**Early-Move Watcher （初動ウォッチャー）** — the main preset. Universe:
Nikkei 225 + S&P 500 (bundled `heatmap-data.js`) + Nasdaq-100 (Wikipedia
constituents via `/api/constituents`, browser-cached last-good copy ≤7
days; on failure screen the other two markets and show an explicit note).
Dual S&P 500 / Nasdaq-100 members are evaluated once and labeled
`S&P 500 / Nasdaq-100`. A run fetches 2y daily closes for the whole
universe (~740 symbols) via Yahoo spark batches (`GET /api/spark`,
20 symbols/call, concurrency 6, progress `done/total` shown; spark has
no volume; expect a few minutes and possible Yahoo rate limiting),
applies price technical gates first, then fetches full charts with
volume, market cap, and fundamentals **only for technical passers**
(funnel technical-pass counts are from the spark stage). Results, funnel, and entry tracking persist in localStorage
(`shodoResult`, `shodoState`).

Lanes (a symbol can pass both; shown once with both badges):

- *Uptrend lane* hard gates: price > SMA25 > SMA75 > SMA200; SMA25 and
  SMA75 higher than 5 sessions earlier; price ≤ +10% above SMA25;
  RSI14 45–62.
- *Reversal lane* hard gates: price > SMA25 with deviation 0 to +12%;
  SMA7 > SMA25 and SMA7 higher than 5 sessions earlier; MACD golden cross
  within the last 10 sessions; RSI14 45–65; Bollinger %B ≤ 0.95;
  200DMA deviation ≥ −25% (above SMA75/SMA200 not required); volume
  pickup (max 5-day volume ratio ≥ 1.15 vs prior-20-day base, or 5-day
  average / prior-20-day average ≥ 1.05).
- Both lanes: market cap ≥ ¥100B (JP) / $5B (US) and 20-day average
  turnover ≥ ¥300M (JP) / $20M (US). Missing market cap/turnover excludes
  the symbol and counts as data-missing in the funnel; missing
  fundamentals alone never excludes — the card shows a "Check data"
  （要確認） flag (also flagged: forward PER > 40). Forecast net margin /
  non-GAAP forward PER are proxied by trailing net & operating margins
  and forward PER; the definition difference is noted in the UI.

100-point mechanical score per lane (quality subscores renormalized over
available fundamental fields): Uptrend = trend alignment 30 / entry
timing 30 / quality 25 / valuation+liquidity 15. Reversal = freshness of
the turn 30 / momentum 30 / recovery room 20 / quality+valuation 20.
Card score = max lane score. Candidate cards show score, lane badges with
lane scores, entry badge, market, sector, price, RSI, 25DMA/200DMA
deviation, 1M/6M change, market cap, 20-day average turnover, ROE, ROA,
net margin, forward PER, revenue growth, reason chips, flags, and an
add row (suggested-category select + add button; hidden when already
watchlisted). Watchlisted symbols are hidden by default (toggle to show).
Entry tracking compares each run's candidate set with the previous run
(once per calendar day): `New` （新規参入） / `{n} runs in a row` （継続n回） /
`First run` （初回）, with first-seen date retained while continuous.
Per-market funnel lines report evaluated / technical pass → candidates /
data-missing / size-liquidity excluded / volume excluded. Clicking a card
opens the chart preview (§7) with prev/next inside the visible candidate
list; the add button/select never trigger the card click; cards are
keyboard-focusable (Enter opens).

**Dips / turns (watchlist)** — the original preset, unchanged: over the
current watchlist, +3 uptrend dip (price > SMA200 and 40 ≤ RSI ≤ 55),
+3 MACD golden cross (today), +3 200DMA recovery (prev close < SMA200 ≤
price), −3 if RSI ≥ 70. Show score > 0 sorted descending as tiles, with a
muted note that score is a mechanical state, not a recommendation.

## 9. Default watchlist (popular names only)

US Mega Tech: AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA.
JP Large Cap: 7203.T Toyota, 6758.T Sony, 9984.T SoftBank Group,
8306.T MUFG, 6861.T Keyence, 7974.T Nintendo.
ETFs: SPY, QQQ, 1306.T.
No personal watchlists, memos, or holdings ever ship in this repo.

## 10. Interactions summary

- Tab switch re-renders main view; category filter applies to Tiles/List.
- Add symbol: uppercase, dedupe, validate by fetching chart; suggested
  category shown in a select before adding (see §12) and changeable;
  completion is a pale-yellow toast naming the destination category,
  failure a pale-red toast `Not found: {sym}`. No blocking `alert()`
  anywhere; preset add/remove/memo-save also toast.
- Theme presets: six generic presets (Semiconductors / Defense & Space /
  Cybersecurity / AI & Cloud / Dividend & Value / Japan Large Cap), each
  ~10 representative JP/US symbols including a sector ETF (SMH / ITA /
  CIBR / BOTZ / SCHD+VYM / 1306.T). Choosing one and clicking "Add preset"
  adds all its symbols into a category named after the preset in the
  current UI language (EN/JA names), skipping symbols already on the
  watchlist, then switches the category filter to that category and
  reports added/skipped counts. Presets are starting points only:
  categories and symbols remain fully user-editable afterwards, and new
  presets are welcome via pull request. Preset symbols must be verified
  to return data from the Yahoo chart API before shipping.
- Language switch re-renders everything and persists in localStorage.
- Hamburger menu (≤899px): theme / language / refresh-data /
  add-symbol (+ suggested-category select) / presets, same handlers as the
  header/toolbar controls; add and preset jump to the Tiles tab on success.
- All data loads in parallel on start; tiles/list rows show skeleton
  cards until loaded; index tiles load after main render.

6. **Footer**: centered muted small text — `Muse Stock Viewer · If this helped, coffee is appreciated ☕` linking to https://buymeacoffee.com/jackyfuji (new tab, `rel="noopener"`). Keep it discreet; no popups or banners.


## 11. Market heatmap (treemap)

- Tab order: Overview / Tiles / List / Heatmap / Screening / Alerts.
  Deep links: `#heatmap` (etc.) opens the tab;
  `?uni=sp500&lang=ja&theme=dark` presets universe/language/theme.
- Universes: Nikkei 225 (225) and S&P 500 (503), bundled in
  `public/heatmap-data.js` as `[symbol, name, sector]` triples (sources and
  retrieval date in the file header). Nikkei sectors are the Nikkei industry
  classification (Japanese names, EN translations in `SECTOR_EN`); S&P 500
  sectors are GICS (English names, JA translations in `SECTOR_JA` using
  standard GICS Japanese names). Sector chips, labels, breadcrumb, tooltips
  and the detail line all render through `sectorName()`; grouping keys stay
  in the source language. S&P 500 tiles show Japanese company names in the
  JA UI from `HEATMAP_NAME_JA` in `heatmap-data.js` (397/503; Wikidata
  Japanese labels / Japanese Wikipedia titles matched by ticker on
  NYSE/Nasdaq/Cboe/IEX, retrieved 2026-12-28; tickers whose Wikidata entity
  is a different or predecessor company are omitted and fall back to the
  English name). Coverage and sector-label completeness are asserted by
  `tests/heatmap-i18n.test.mjs`.
- Data: Yahoo batch quote endpoint via `GET /api/quotes?symbols=...`
  (server-side crumb+cookie session, cached, refreshed once on 401/403;
  chunks of 10 symbols — larger batches can fail wholesale on the
  unofficial endpoint, reported around 60+ symbols; a failed chunk is
  skipped and reported, not fatal). Watchlist prices likewise load
  10 symbols at a time with progressive rendering, a header progress
  bar, a 15-minute localStorage cache (`quoteCacheV1`, analysis summary
  + sparkline closes only), and per-symbol / retry-all buttons for
  failures instead of silent skeleton tiles. Fields used: regularMarketPrice,
  regularMarketChangePercent, marketCap, currency, regularMarketTime.
  Fetched once per day per universe and cached in localStorage
  (`heatmap:<universe>`, keyed by local date) — no intraday polling; a
  manual Refresh button forces a refetch. Show "Data as of" from the
  latest regularMarketTime plus coverage count (e.g. 225/225).
- Layout: squarified treemap, two levels — sectors first (area = summed
  market cap), then stocks inside each sector. Sector label strip (16px,
  card background) when the sector rect is >70px wide and >44px tall.
  Map height `clamp(480px, 72vh, 900px)`, full content width; re-layout on
  debounced window resize. Works at phone / foldable / PC widths; small
  tiles simply drop their labels.
- Color: day change % clamped to ±3%, interpolated from neutral grey
  `rgb(92,92,100)` toward matte green `rgb(46,163,107)` / matte red
  `rgb(190,64,64)` (k = 0.2 + 0.8·|pct|/3). Tile text always white,
  mono; 1px gaps in `--bg`. Legend bar −3% … +3% above the map
  (8px tall, radius 2px). Same colors in dark and light themes.
- **Sector chips**: below the legend, one small outline chip per
  sector (radius 2px, 11px, muted text) in a **wrapping flex row**
  (`flex-wrap:wrap`) — chips flow onto multiple rows as needed so the
  row never needs horizontal scrolling, for both Nikkei 225 and
  S&P 500. Tapping a chip zooms into that sector (same as the sector
  label strip); tapping the active chip again returns to all sectors.
  Active chip = accent border + 12% accent tint + bold.
- Tile labels: ticker (`.T` stripped) + signed % when tile >52×30px;
  company name added when >120×58px (EN UI uses Yahoo longName for Nikkei
  names). `title` tooltip always carries name/ticker/%.
- Tap: watchlist symbol → full chart modal; otherwise a detail bar above
  the map (name, ticker, sector, day change with ▲▼, price, market cap
  formatted 兆円/億円 in JA, $T/$B in EN).
- **Sector zoom**: sector chips (above) and sector label strips are buttons (magnifier icon,
  keyboard-focusable). Tapping one re-layouts the treemap to that
  sector only (full map area, lower label thresholds so more names
  show) with a breadcrumb row (`← Back · All sectors › <sector>`).
- **Magnify**: pinch (two-pointer), Ctrl/⌘+wheel (trackpad pinch),
  and an overlay zoom control (− / % / + / ⤢ reset, bottom-right)
  scale the canvas 1–6x around the gesture point; drag pans while
  zoomed (`touch-action:pan-y` at 1x so page scroll still works,
  `none` when zoomed). Pan is clamped so the canvas always covers
  the viewport; clicks are suppressed after a drag/pinch so tile
  taps don't fire accidentally. Transform transition 0.18s, disabled
  under `prefers-reduced-motion` and during gestures.
- Note under the map (bilingual): area = market cap, color = day change
  saturating at ±3%, sector grouping, once-daily cached update, delayed
  data not real-time.

## 12. Categories, suggestion, toast

Stored category names are Japanese strings (legacy English defaults /
preset names stay as stored). Display replaces the country marker with a
flag emoji — `🇯🇵 防衛・重工`, `🇺🇸 宇宙・防衛`, `🇺🇸 セキュリティ` — in both UI
languages (EN uses translated names from `CAT_EN`); country-less
categories (AI & Semiconductors, Observability, Infrastructure &
Telecom, Mega Tech, Observation, ETFs, presets) get no flag. Stored names
never change for display.

Taxonomy prepared up front so suggestions land somewhere sensible:
theme categories （防衛・重工（日）/ 宇宙（日）/ セキュリティ（日）/
ロボット・FA（日）/ 宇宙・防衛（米）/ 米セキュリティ / AI・半導体 /
オブザーバビリティ / インフラ・通信 / メガテック / 観察枠）, JP sector
categories ×12 （素材・化学 / 機械・電機 / 自動車・モビリティ / 金融 /
消費・小売 / 食品・ヘルスケア / 不動産・建設 / 運輸・物流 /
エネルギー・電力 / メディア・エンタメ / IT・サービス / その他， all （日）),
US sector categories ×10 （米素材・工業 / 米金融 / 米消費・小売 /
米ヘルスケア / 米エネルギー / 米不動産・REIT / 米運輸・物流 /
米メディア・エンタメ / 米IT・サービス / その他（米）). **Zero-item
categories never appear on display surfaces** (overview category chips,
Tiles/List filter, heatmap); they appear only in add/move selectors,
grouped `🇯🇵 Japan / Common / 🇺🇸 US` with the symbol's country first
(legacy categories present on the watchlist join the Common group).

Suggestion logic (`suggestCategory(sym, name, sector, industry)`):
explicit ticker theme map first (e.g. MSI → 宇宙・防衛（米）, GEN →
米セキュリティ, CPRT → 米消費・小売）, then theme keyword rules
(semiconductors → AI・半導体， observability, security, aerospace &
defense, JP robotics/space/heavy industry — all country-aware), then
Yahoo industry rules (media/entertainment, transport, healthcare,
financials, REIT/real estate, energy/utilities, software/IT
services/consulting, telecom → Infrastructure & Telecom only for actual
telecoms, consumer/retail, JP materials), then sector rules (Nikkei
Japanese sectors / GICS / ICB), finally その他（日）/ その他（米）. There is
**no unconditional fallback** to Infrastructure & Telecom or Mega Tech
(Mega Tech only for an explicit mega-cap ticker set). Reference checks:
東宝・ネクソン → 🇯🇵 メディア・エンタメ, 住友不動産 → 🇯🇵 不動産・建設,
京成電鉄・ヤマト → 🇯🇵 運輸・物流, 明治 → 🇯🇵 食品・ヘルスケア,
ベイカレント・野村総研 → 🇯🇵 IT・サービス, セコム → 🇯🇵 セキュリティ,
BSX → 🇺🇸 ヘルスケア, GEN → 🇺🇸 セキュリティ, CPRT → 🇺🇸 消費・小売,
MSI → 🇺🇸 宇宙・防衛. Choosing a category whose country differs from the
symbol's shows an amber warning (`⚠ Adding a 🇺🇸 US stock to a 🇯🇵 Japan
category`) but remains allowed.

**Toast.** Operation feedback (add / preset add / category move / remove /
memo save) is a fixed bottom-center overlay that never pushes layout:
pale yellow background (`#fdf3c4` dark / `#fff7d1` light, text `#4a3d05`,
border `#d9bd55`), radius 3px, `role=status`, auto-dismiss ~3.5s, tap to
dismiss, message names the destination category with flag. Errors are
pale red (`#fbdcdc` / `#fde3e3`, text `#6b1111`, border `#d98a8a`),
`role=alert`, ~7s.

## 13. Morning Paper tab （朝刊）

Newspaper-style daily edition, second tab after Overview
(`overview, paper, tiles, list, heatmap, screen, alerts`; hash `#paper`).
Serif type (Georgia / Hiragino Mincho / Yu Mincho / Noto Serif JP), cream
paper in light mode (`#f7f3e8` bg, `#1c1a15` ink) and ink-dark paper in
dark mode (`#171512` bg, `#ece5d3` ink), hairline/double rules, green =
up, red = down/overheated. PC 3 columns, ≤1100px 2 columns, ≤700px
1 column; no horizontal scrolling at 390px / Fold / PC.

**Masthead is one line**: title at reduced size (30px PC / 24px phone)
followed by the date, e.g. `マーケット朝刊　2026年12月18日（金）`
(EN: `Morning Paper Fri, Dec 18, 2026`). `editionLabel` stays in the
schema for compatibility but is not displayed (the paper updates daily). No separate
small header/dateline row. Date chips + prev/next edition navigation sit
above the paper, outside it.

Edition schema (identical to the private dashboard's `addEdition`):

```json
{
  "date": "2026-12-18",
  "editionLabel": "金曜週次まとめ",
  "headline": "…", "lead": "…",
  "indices": [{"label":"S&P 500","value":"7,197","changePct":3.19,"note":""}],
  "labelDistribution": [{"label":"調整済み監視","count":44}],
  "signals": [{"kind":"overheated|macd_gc|macd_dc|label_change|dma200",
               "symbol":"MU","name":"Micron","detail":"…"}],
  "watcher": {"counts":{"jp":{"total":12,"up":9,"turn":4},
                        "sp500":{"total":28,"up":22,"turn":8},
                        "ndx":{"total":3}},
              "newCount":11, "bothLane":["BR"],
              "candidates":[{"symbol":"BR","name":"Broadridge",
                "market":"S&P 500","lanes":["上昇","転換"],"score":80.0,
                "isNew":true,"reason":"…"}]},
  "categories": [{"name":"🇯🇵 セキュリティ","avgRsi":64.0,"above200":8,"total":8}],
  "news": [{"title":"…","url":"https://…","source":"…"}],
  "note": "機械的な指標状態の報告であり、投資助言ではありません。"
}
```

Storage: `localStorage["paperEditions"]`, latest 30 editions, same date
overwrites, sorted newest first. Import UI at the bottom of the tab accepts
one edition object or an array (paste or `.json` file); export downloads
all stored editions as JSON. Validation requires `date` (YYYY-MM-DD) and
`headline`; other fields default to empty. A bundled **Sample** edition
(date 2000-01-01, `sample:true`, generic default symbols, invented round
numbers, marked SAMPLE in the masthead and date chip) shows the layout
until the first real import; it must never masquerade as real market data
and contains no personal watchlist data.

Interactions: symbol names in Signals tap to the normal chart detail;
watcher candidates tap to the candidate preview (prev/next within the
edition's candidate list), or the normal detail when already watchlisted;
↗ next to each symbol opens Yahoo Finance (US) / Kabutan （株探， JP
4-digit code). News headlines are external links (`target=_blank`).

Daily operation: the user's Muse writes each morning's edition JSON from
the watchlist/screening state (headline, lead, indices, label
distribution, signals, watcher new entries/changes only, categories,
linked news; Friday = weekly summary with all categories) and the user
imports it here — or the agent edits `localStorage` via the same schema.
Mechanical states only, not investment advice.

## 14. TradingView watchlist import, tags, custom categories

Entry: **TradingView import** in the menu (not the Tiles/List toolbar),
opening a modal panel with a `.txt` file picker and a paste
textarea. In TradingView the export is Watchlist → Advanced view →
"Download list as TXT" (paid plans; paste is the fallback).

Deterministic parser (pure functions between `TV_IMPORT_PURE_START/END`
markers in `public/index.html`, unit-tested by
`tests/tradingview-import.test.mjs`):

| TradingView | Converted |
|---|---|
| `TSE:7203` | `7203.T` (alphanumeric codes like `186A` OK; JP ETFs included) |
| `NASDAQ:` / `NYSE:` / `AMEX:` / `NYSEARCA:` | prefix stripped (US ETFs included) |
| `NYSE:BRK.B` | `BRK-B` |
| `###Section` | tag applied to following symbols until the next section |
| FX / crypto / futures / indices / OTC / unknown exchange / no prefix | excluded, listed with a reason |

Section names are trimmed; commas inside a section name become `・` (comma
is the tag separator). An empty section means no tag. The same symbol in
several sections accumulates all its tags and is added once. No Yahoo
existence lookup happens before import — the exchange whitelist is the
validation; names/prices fill in on the normal refresh afterwards.

**Confirmation is mandatory.** Before anything changes, the panel shows
JP/US counts, tags with counts, the breakdown (new adds with
auto-suggested category / already-registered tag-only / excluded with
reasons), a collapsible symbol list, and Cancel / Import buttons. There is
no per-symbol editing in the confirmation. Lists of 300+ symbols get a
refresh-load warning. Excluded entries can be copied as a ready-made
prompt for the user's Muse ("Copy for Muse"); the app itself cannot
notify Muse of a failed import.

Apply is add-only and atomic: existing symbols, categories, memos and tags
are never overwritten; registered symbols only gain missing tags; new
symbols get `suggestCategory(sym, sym, null, null)`. The completion
summary offers **Undo this import**, which removes exactly the symbols
this batch added and the tags this batch added, nothing else.

**Tag filter.** Tiles/List show a wrapping chip row (All tags + each tag
with its count) above the grid, combinable with the category filter. The
row is hidden entirely when no symbol has a tag. No new tab.

**Custom categories.** Canonical categories (the fixed JP/US/common lists)
are locked — suggestion, country flags/warnings and English names key on
their exact names, so renaming one would resurrect the old name on the
next suggestion and split symbols. Only custom (non-canonical) categories
can be added, renamed or deleted, via the **Categories** button in the
Tiles/List toolbar. Rename replaces the name on member symbols; renaming
into an existing name is a merge and asks for confirmation. Delete asks
where member symbols move (an existing category, or re-run the suggestion
per symbol); symbols are never deleted. Custom categories are never
suggestion targets — this limitation is stated in the management panel.
Empty custom categories persist in `localStorage` key `customCats` and
appear in the add/move selectors' Common group.

### Muse chat contract (`window.StockViewerImport`)

For the recommended form of use — recreated as a Muse Space, or driven
from chat with the `.txt` attached ("reflect this in my stock dashboard")
— the same deterministic path is exposed as:

```js
const pv = window.StockViewerImport.previewImport(text);
// pv = { previewId, counts:{jp,us,total,added,existing,excluded,untagged},
//        tagCounts, items:[{sym,market,tags,status,suggestedCategory}],
//        excluded:[{raw,reason}] }   // preview never mutates anything
const result = window.StockViewerImport.commitImport(pv.previewId);
// result = { added, tagAddedSymbols, tagAdditions, excluded, batchId }
window.StockViewerImport.undoImport(result.batchId);
```

Rules for agents using this contract:

- **Never commit without showing the preview and getting the user's
  approval.** `commitImport` only accepts a `previewId` issued by
  `previewImport` (single use), so the confirmation step cannot be
  bypassed by editing data directly.
- Report the breakdown (new / already-registered tag-only / excluded with
  reasons) in chat before asking. AI judgment is for explaining and
  cleaning up excluded entries, not for re-interpreting the parse.
- Do not invent symbols for excluded entries; ask the user when ambiguous.
- After commit, report added / tag-added / excluded counts and offer undo.

### Updating to a new version (instruction template for the user's Muse)

```
Update Muse Stock Viewer to the new version.
- Repository: https://github.com/jacky-fuji/muse-stock-viewer
- Target version: vX.Y.Z (tag)
- Before updating, report the currently installed version (or commit) and
  get my confirmation.
- Update code only. Never delete or overwrite my watchlist, memos, tags,
  alerts or morning-paper editions; do not clear the Space database (or
  browser localStorage in local runs); do not replace my list with
  defaults or presets.
- Count watchlist symbols before and after; if the count dropped, stop
  and tell me.
- TradingView import is done by me via the in-app button, or by attaching
  the .txt in chat: preview first, show me the breakdown, and commit only
  after my approval. Never edit the stored data directly to import.
- No broker connection, no orders.
```

## Data freshness
Data is delayed and daily-bar based, **not real-time**, and not for day
trading. Show this discreetly in the summary note (bilingual) and in the
README disclaimer. Do not present quotes as live.
