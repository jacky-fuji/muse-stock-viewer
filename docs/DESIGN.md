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
- Server proxies Yahoo Finance chart API (**unofficial**):
  `GET /api/chart?symbol=&range=&interval=` and best-effort
  `GET /api/quote?symbol=` for fundamentals. Symbol regex
  `^[A-Za-z0-9.\-^=]{1,15}$`; ranges `3mo|6mo|1y|2y|5y|10y`;
  intervals `1d|1wk`.
- User state (watchlist, memos, tags, alerts, previous labels, language, theme)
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
   - **Overview (default)**: Market Indices as a **slim ticker bar**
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
     opens chart) → Categories (chips with counts, click jumps to
     Tiles filtered) → Top movers (5 largest |day change| rows) →
     latest alerts (if any) → "View watchlist" button.
   - **Controls row** (Tiles/List only): category filter `<select>`
     (All + categories present), add-symbol input (placeholder
     `e.g. AAPL or 7203.T`), Add button, theme-preset `<select>` +
     "Add preset" button (see §10). Below 560px add/preset hide here
     (they live in the hamburger menu); category filter stays.
3. **Main view** per selected tab (Overview is the default):   - **Tiles**: responsive tile grid (see §5).
   - **List**: full-width card rows (not a table), same zones as tiles
     laid out horizontally — header zone / price zone / metrics grid —
     with a footer line (category · tags). Volume = latest day,
     compact (EN K/M/B, JA 万/億), shown small under the volume-ratio
     cell in both tile and list views; volume ratio = latest volume ÷ mean of
     prior 20 trading days (today excluded), shown as e.g. `1.8x`,
     amber-bold highlight when ≥ 2x; `—` when no volume data.
     Row click opens chart. See §5 for the exact grid.
   - **Screening**: muted explanation line + tile grid of candidates only.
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

Computed from daily bars (2y range):
- `Overheated`: RSI(14) ≥ 70.
- `Oversold`: RSI(14) ≤ 30.
- `Uptrend`: price > SMA200 and SMA25 > SMA75.
- `Watch`: price < SMA200.
- `Neutral`: otherwise.
Priority: Overheated → Oversold → Uptrend → Watch → Neutral.
Label changes vs previous visit append an alert (`{old} → {new}`).

## 7. Full chart view (modal sheet)

Opened by clicking any tile, list row, or ticker-bar index. Backdrop click or
Close button dismisses. Header row: symbol (bold 18px), label badge
(static position), `Daily` / `Weekly` toggle buttons (active = accent tint),
`RSI {value} · Volume {compact} ({ratio}x)` muted, Close pushed right.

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

Below panes: fundamentals line (PER / PBR / ROE / dividend yield,
best-effort, `—` when unavailable). For watchlist symbols (not indices):
memo textarea (flex-1) + tags input + Save + Remove buttons in one row.

## 8. Screening (mechanical)

Over the current watchlist: +3 uptrend dip (price > SMA200 and
40 ≤ RSI ≤ 55), +3 MACD golden cross (today), +3 200DMA recovery
(prev close < SMA200 ≤ price), −3 if RSI ≥ 70. Show score > 0 sorted
descending as tiles, with a muted note that score is a mechanical state,
not a recommendation.

## 9. Default watchlist (popular names only)

US Mega Tech: AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA.
JP Large Cap: 7203.T Toyota, 6758.T Sony, 9984.T SoftBank Group,
8306.T MUFG, 6861.T Keyence, 7974.T Nintendo.
ETFs: SPY, QQQ, 1306.T.
No personal watchlists, memos, or holdings ever ship in this repo.

## 10. Interactions summary

- Tab switch re-renders main view; category filter applies to Tiles/List.
- Add symbol: uppercase, dedupe, validate by fetching chart; category
  auto-guessed (`.T` → JP Large Cap, else US Mega Tech); failure alerts
  `not found: {sym}`.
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
  add-symbol / presets, same handlers as the header/toolbar controls;
  add and preset jump to the Tiles tab on success.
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
  sectors are GICS (English names, JA translations in `SECTOR_JA`).
- Data: Yahoo batch quote endpoint via `GET /api/quotes?symbols=...`
  (server-side crumb+cookie session, cached, refreshed once on 401/403;
  chunks of 100 symbols). Fields used: regularMarketPrice,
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

## Data freshness
Data is delayed and daily-bar based, **not real-time**, and not for day
trading. Show this discreetly in the summary note (bilingual) and in the
README disclaimer. Do not present quotes as live.
