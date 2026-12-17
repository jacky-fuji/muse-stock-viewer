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

## 2. Color system (exact hex values)

| Token | Hex | Use |
|---|---|---|
| `--bg` | `#0f1419` | page background, header, chart sheet |
| `--card` | `#1a222c` | tiles, buttons, inputs, summary card |
| `--text` | `#e6edf3` | primary text |
| `--muted` | `#8b98a5` | secondary text, company name, RSI line |
| `--green` | `#22c55e` | **up / good** (positive change, Uptrend chip, up candles, sparkline up, active language button) |
| `--red` | `#ef4444` | **down / danger** (negative change, Watch & Overheated chips, down candles, sparkline down) |
| `--neutral` | `#64748b` | Neutral / Oversold chip background |
| `--accent` | `#3b82f6` | active tab, hover border, MACD line, volume-by-price bars (`rgba(59,130,246,.55)`) |
| `--border` | `#2a3542` | tile/button/input borders, table rules |
| MA short | `#f59e0b` | MA25 daily / MA13 weekly; MACD signal line |
| MA mid | `#3b82f6` | MA75 daily / MA26 weekly |
| MA long | `#a855f7` | MA200 daily / MA52 weekly; RSI line |
| Bollinger | `#94a3b8` | ±2σ bands |
| Axis (`--grid`) | `#475569` | MACD zero line, RSI 30/70 lines |
| `--overlay` | `rgba(0,0,0,.7)` | chart modal backdrop |

Light theme (`:root[data-theme="light"]`, `color-scheme: light`; dark is
`color-scheme: dark`):

| Token | Dark | Light |
|---|---|---|
| `--bg` | `#0f1419` | `#f6f8fa` |
| `--card` | `#1a222c` | `#ffffff` |
| `--text` | `#e6edf3` | `#1f2328` |
| `--muted` | `#8b98a5` | `#59636e` |
| `--green` | `#22c55e` | `#16a34a` |
| `--red` | `#ef4444` | `#dc2626` |
| `--neutral` | `#64748b` | `#64748b` |
| `--accent` | `#3b82f6` | `#2563eb` |
| `--border` | `#2a3542` | `#d1d9e0` |
| `--grid` | `#475569` | `#b6c2cf` |
| `--overlay` | `rgba(0,0,0,.7)` | `rgba(31,35,40,.45)` |

Green/red are slightly deepened in light mode for contrast on white;
the meaning never changes.

**Color rule (non-negotiable): green = up/good, red = down/danger,
slate = neutral.** Never invert (e.g. Japanese-market red-up convention is
explicitly NOT used).

## 3. Typography & spacing

- Font stack: `system-ui, -apple-system, "Segoe UI", sans-serif`.
- H1 (app title) 18px; H2 section headings 16px, margin `18px 0 8px`;
  company name 15px bold, single line with ellipsis; ticker symbol
  12px muted below it; price 20px weight 700; day change 14px weight 600;
  metric caption 10px muted uppercase letter-spacing `.04em`;
  metric value 14px weight 600; card footer 12px muted; chip 11px;
  buttons 14px. All card numbers use `font-variant-numeric: tabular-nums`
  so columns align across cards.
- Page padding 14px; content max-width 1600px centered.
- Grid gap 10px. Card (tile / list row) padding 14px, radius 12px, 1px
  border, internal zone gap 10px. Cards may grow taller for readability;
  do not cram metrics into one meta line.
  Summary card padding `12px 16px`, radius 12px.
  Buttons/inputs radius 8px, padding `8px 12px`, **min-height 40px**
  (touch target). Chart sheet radius 14px, padding 16px, max-width 1100px,
  margin 20px auto, over `rgba(0,0,0,.7)` backdrop.

## 4. Layout structure (top to bottom)

1. **Sticky header** (`position:sticky; top:0`, bg `--bg`, bottom border,
   padding `8px 14px`, flex **nowrap**, gap 10px):
   title left → primary tab nav (`Overview` / `Tiles` / `List` /
   `Heatmap` / `Screening` / `Alerts`, horizontally scrollable, no
   wrapping) → header actions pushed right (theme ☾/☀, EN / 日本語).
   Active tab = `--accent` background, white text.
   Active language = `--green` background, white text.
   Below 900px (phone + foldable unfolded) the header actions collapse
   into a **hamburger menu** (44px button, dropdown panel) holding
   theme, language, refresh-data, add-symbol, and theme presets;
   below 560px the title hides so tabs + hamburger fit one row.
   All tap targets ≥44px. Menu closes on outside click / Esc.
2. **Information architecture — one job per tab, short pages.**
   The old single long page (summary + indices + controls + watchlist)
   is split: **Overview (default)** carries indices → summary →
   signals → categories → top movers; Tiles/List carry only the
   watchlist + a compact controls row; Heatmap / Screening / Alerts
   carry only their own content. No tab repeats another tab's blocks.
   - **Overview (default)**: Market Indices as a horizontally
     scrolling strip (Nikkei 225 `^N225`, S&P 500 `^GSPC`, NASDAQ
     `^IXIC`, SOX `^SOX`, VIX `^VIX`, USD/JPY `JPY=X`, US 10Y `^TNX`,
     US Bonds `AGG`, Bitcoin `BTC-USD`; name, price, day change %
     green/red, click opens chart) → Summary card (label distribution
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
     accent-bold highlight when ≥ 2x; `—` when no volume data.
     Row click opens chart. See §5 for the exact grid.
   - **Screening**: muted explanation line + tile grid of candidates only.
   - **Alerts**: stacked summary cards, or muted empty-state text.

## 5. Card grid & card anatomy (tiles and list rows)

Cards are information-dense, so every card is divided into clear zones
with consistent alignment. The same zones appear in tile view (stacked
vertically) and list view (laid out horizontally); only the arrangement
changes. Height may grow — readability wins over compactness.

- Tile grid: `repeat(auto-fill, minmax(260px, 1fr))`, gap 10px.
  - ≤560px (phone portrait / folded): `minmax(168px, 1fr)`.
  - 700–1100px (foldable unfolded intermediate width): `minmax(220px, 1fr)`.
  - >1100px (PC wide): 260px minimum as above.
- Card zones, top→bottom in a tile:
  1. **Header zone** (`.card-head`, flex, space-between, min-height 36px):
     left = company name first (15px bold, ellipsis) over ticker symbol
     (12px muted);
     right = **label chip at top-right** (pill radius 999px,
     padding `2px 9px`, 11px, white text, never wraps, inline-flex).
     Chip color: Uptrend → green; Watch / Overheated → red;
     Neutral / Oversold → slate `--neutral`. Each chip carries a
     12px inline SVG icon (stroke `currentColor`, width 2.2, no emoji):
     Uptrend = trending-up arrow, Overheated = flame outline,
     Watch = eye, Oversold = down-arrow in circle, Neutral = minus.
  2. **Price zone** (`.price-row`, baseline-aligned): price
     (20px/700) + day change % (14px/600, two decimals, sign always
     shown, green if ≥0 else red) prefixed with a small ▲/▼ arrow
     (10px, `aria-hidden`) so direction never relies on color alone.
     Same treatment on index tiles.
  3. **Sparkline** (tiles only): Canvas, last 90 daily closes, 2× device
     pixels, height 70 CSS px (140 backing), line width 3 (backing),
     green if last ≥ first else red, 8px vertical padding. A vertical
     gradient fill under the line (line color at 32% alpha → transparent)
     and an end-point dot (r=6 backing px, line-color fill, 3px
     `--card`-color ring) mark the latest close.
  4. **Metrics grid** (`.metrics`): 4 aligned columns
     (`repeat(4, 1fr)`, gap `8px 6px`, top border + 10px padding),
     each cell = small caption over value:
     `RSI` (one decimal) · `1M` / `1ヶ月` (change vs close 21 trading
     days ago, signed %, green/red) · `vs 200DMA` / `200日線比`
     (price ÷ SMA200 − 1, signed %, green/red, `—` until 200 bars) ·
     `Vol ratio` / `出来高比` (latest volume ÷ prior-20-day mean,
     e.g. `1.8x`, accent-bold when ≥ 2x, `—` when no volume data),
     with the actual latest volume small and muted (11px `.sub`)
     directly under the ratio, compact (EN K/M/B, JA 万/億).
     Captions are 10px muted uppercase; values 14px/600 tabular-nums.
     At ≤420px the grid becomes 2×2.
  5. **Footer zone** (`.card-foot`, top border, 12px muted, ellipsis):
     category, plus ` · {tags}` if set.
- **List rows** (`.list-card`): CSS grid
  `minmax(170px,1.1fr) minmax(150px,.8fr) minmax(340px,2fr)`
  (header / price / metrics), gap `10px 20px`, top-aligned (`align-items:start`);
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
- Index tiles use the same header + price zones only (name, price,
  day change), no chip / sparkline / metrics / footer.
- Whole card is clickable and opens the full chart (§7). Hover lifts
  the card (`translateY(-2px)`, soft shadow, border turns `--accent`);
  press settles it (`scale(.99)`, shadow removed). Transition 150ms
  ease on transform/shadow/border. Under
  `prefers-reduced-motion: reduce`, transforms and the skeleton
  shimmer are disabled.
- While a symbol's data loads, its tile/list row renders as a
  **skeleton card** (same zones: name/symbol header plus shimmering
  placeholder bars for chip, price, sparkline, metrics; gradient
  `--border → --bg → --border`, 1.2s loop, `pointer-events:none`).
  Index tiles show a skeleton price bar until their quote arrives.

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

Opened by clicking any tile, list row, or index tile. Backdrop click or
Close button dismisses. Header row: symbol (bold 18px), label chip
(static position), `Daily` / `Weekly` toggle buttons (active = accent),
`RSI {value} · Volume {compact} ({ratio}x)` muted, Close pushed right.

Four stacked Canvas panes (each full width, 2× backing pixels):

1. **Main pane** (420 CSS px tall): candlesticks (green up / red down,
   body width 60% of slot, min 2px), moving averages
   (daily 25/75/200, weekly 13/26/52; colors per §2), Bollinger Bands
   (20-period, ±2σ, `#94a3b8`), and **volume-by-price on the right**:
   24 price buckets over the visible range, bars in a 140px (backing)
   right gutter, `rgba(59,130,246,.55)`. Visible bars: last 250 daily /
   last 260 weekly. Price range padded 5% top/bottom.
   Daily fetch: range `2y`, interval `1d`. Weekly: range `10y`, `1wk`.
2. **Volume pane** (90 CSS px): volume bars aligned with the main pane
   (same visible bars, same 140px right gutter reserved), green on up days
   (close ≥ open) / red on down days at 75% opacity, 20-period average
   volume line `#f59e0b` (20-day daily / 20-week weekly), label top-left
   `Volume (20d avg)` / `出来高 (20d avg)` muted.
3. **MACD pane** (120 CSS px): histogram bars green/red by sign of
   (MACD − signal), MACD line `#3b82f6`, signal `#f59e0b`, zero line
   `#475569`, `MACD` label top-left in muted 24px (backing) sans.
   EMA 12/26, signal EMA 9. Last 250 bars.
4. **RSI pane** (120 CSS px): RSI(14) line `#a855f7`, dashed-feel solid
   guide lines at 30 and 70 (`#475569`), `RSI` label top-left.
   Y scale fixed 0–100. Last 250 bars.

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
- Color: day change % clamped to ±3%, interpolated from neutral slate
  `rgb(71,85,105)` toward green `rgb(22,163,74)` / red `rgb(220,38,38)`
  (k = 0.2 + 0.8·|pct|/3). Tile text always white; 1px gaps in `--bg`.
  Legend bar −3% … +3% above the map. Same colors in dark and light themes.
- Tile labels: ticker (`.T` stripped) + signed % when tile >52×30px;
  company name added when >120×58px (EN UI uses Yahoo longName for Nikkei
  names). `title` tooltip always carries name/ticker/%.
- Tap: watchlist symbol → full chart modal; otherwise a detail bar above
  the map (name, ticker, sector, day change with ▲▼, price, market cap
  formatted 兆円/億円 in JA, $T/$B in EN).
- **Sector zoom**: sector label strips are buttons (magnifier icon,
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
