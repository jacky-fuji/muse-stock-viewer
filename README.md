# Muse Stock Viewer

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-yellow?logo=buymeacoffee)](https://buymeacoffee.com/jackyfuji)

![Muse Stock Viewer dashboard overview: summary, market indices, and tile grid of default JP/US symbols](docs/screenshot.svg)

A self-hosted stock watch dashboard for **Japanese (.T) and US symbols only**.
Tile grid with mini charts, full charts (daily/weekly, moving averages, Bollinger Bands,
volume-by-price, MACD, RSI), market indices, mechanical screening, memos/tags/alerts
stored locally in your browser. Green = up/good, red = down/danger.
Responsive for phone portrait, foldable unfolded width, and PC.
High-density minimal financial-terminal design: sharp 3px corners, hairline
borders, outline label badges, monospace tabular numbers, neutral charcoal
dark theme with matte green/red.

## Features
- Overview tab (default): latest alerts (when any) → Early-Move Watcher summary (candidate counts by market, new entries, last run, top 6 candidates with market balance) → divider → wrapping market-indices grid (no horizontal scrolling) → label summary → signals (10-session events: MACD crosses, SMA25/SMA200 reclaim, RSI extremes) → categories → top movers — the watchlist itself lives in Tiles/List so each page stays short
- Morning Paper tab （朝刊）: a newspaper-style daily edition (serif masthead
  in one line with the date, e.g. "Morning Paper Fri, Dec 18, 2026", hairline rules, 3 columns on PC / 1 column
  on phones, cream paper in light mode and ink-dark paper in dark mode, green
  for up / red for down & overheated). One edition carries a headline, lead,
  index strip, label distribution bar, signals, Early-Move Watcher counts and
  candidates, category conditions, and linked news. Symbol names in the paper
  tap through to the in-app chart (watchlist detail, or candidate preview for
  unregistered watcher candidates; ↗ opens Yahoo Finance / Kabutan), news
  headlines are external links, and date chips + prev/next move between
  editions. Editions are stored in localStorage (latest 30, same date
  overwrites) and added by importing edition JSON (paste or file; export is
  supported too). A clearly-marked **Sample** edition with invented round
  numbers is bundled for layout only — it is not real market data. Daily
  operation: ask your Muse each morning to write the edition JSON (schema in
  docs/DESIGN.md §13) from your watchlist/screening state and import it here;
  e.g. "Write today's Morning Paper edition JSON for Muse Stock Viewer:
  headline, lead, indices, label distribution, signals, watcher new entries,
  categories, and linked news. Mechanical states only, not advice."
- Two-layer labels: crosses are events, labels are states. A turn signal (MACD golden cross / SMA25 reclaim / SMA200 recovery) enters **Confirming turn** (yellow-green outline, day count shown); **Uptrend** requires 5 sessions of holding (above SMA200, SMA25 > SMA75 and rising, ≥4 of last 5 closes above SMA25, MACD histogram > 0), false signals fall back to Watch/Neutral, and demotion needs 3 consecutive closes below SMA25 (hysteresis). Overheated (RSI ≥ 70) / Oversold (RSI ≤ 30) are display overrides with the underlying state shown in the chart detail. Events from the last 10 sessions appear as small signal badges with age (e.g. "MACD golden cross today", "200DMA recovered 1d ago", max 3) on tiles, list, chart detail, and candidate preview; Overview Signals use the same event definition. Footer notes are a short 4-item bullet list
- Tile grid (6px gap) with mini charts and outline label badges at the top-right (Uptrend / Confirming turn / Watch / Overheated / Oversold / Neutral; only Overheated keeps a light red fill); tiles and list show today's volume + ratio vs 20-day average (amber highlight at ≥2x)
- Full chart per symbol: daily/weekly toggle, MA 25/75/200 (13/26/52 weekly), Bollinger Bands, volume-by-price, volume bars pane (green/red by up/down day, 20-period average line), MACD, RSI. Time-axis zoom: mouse wheel / pinch to zoom, drag to pan, double-click/tap or ⤢ to reset, range presets (1M/3M/6M/1Y/All daily, 6M/1Y/3Y/5Y/All weekly); all panes stay in sync
- Market indices grid (Nikkei 225, S&P 500, NASDAQ, SOX, VIX, USD/JPY, US 10Y, US Bonds AGG, Bitcoin BTC-USD), hairline cells wrapping onto multiple rows (no horizontal scrolling), tap for chart
- Screening tab, two presets:
  - **Early-Move Watcher** （初動ウォッチャー): screens Nikkei 225 / S&P 500 / Nasdaq-100
    (Wikipedia constituents; dual S&P/Nasdaq members shown once as
    "S&P 500 / Nasdaq-100"; if Nasdaq-100 constituents cannot be fetched it
    screens the other two markets and says so) in two lanes — *Uptrend*
    (price > SMA25 > SMA75 > SMA200, rising SMA25/75, ≤+10% above SMA25,
    RSI 45–62) and *Reversal* (price reclaims SMA25 within +12%, SMA7 > SMA25
    and rising, MACD golden cross within 10 sessions, RSI 45–65, Bollinger
    %B ≤ 0.95, within −25% of SMA200, volume pickup). Both lanes require
    market cap ≥ ¥100B (JP) / $5B (US) and 20-day average turnover
    ≥ ¥300M / $20M. Technical gates run first; fundamentals are fetched only
    for passers. 100-point mechanical score per lane, reason chips,
    new-entry / streak tracking across runs (localStorage), per-market funnel,
    watchlisted symbols hidden by default. Forecast net margin / non-GAAP
    forward PER are proxied by trailing net & operating margins and forward
    PER (definitions differ from TradingView; noted in the UI)
  - **Dips / turns (watchlist)**: the original watchlist scoring — uptrend
    dips, MACD golden crosses, 200DMA recovery (mechanical states)
  - Candidate cards (Overview top 6 and Screening) open a full chart preview
    **before** adding to the watchlist ("Not in watchlist · Screening
    candidate", score/lane/reasons, suggested-category picker + add button,
    prev/next within the candidate list); previewing creates no
    watchlist/memo/alert records
- Market heatmap tab (Nikkei 225 / S&P 500): treemap with tile area = market cap, color = day change % (green up / red down, saturates at ±3%), grouped by sector with sector labels and a wrapping sector-chip row (chips flow onto multiple rows, no horizontal scrolling). Sector names follow the UI language (GICS sectors in Japanese in the JA UI, Nikkei sectors in English in the EN UI), and S&P 500 tiles show Japanese company names in the JA UI where available (397/503, from Wikidata/Japanese Wikipedia; the rest fall back to English). Tap a sector chip or label to zoom into that sector (breadcrumb to go back); pinch / Ctrl+wheel / zoom buttons magnify (1–6x) with drag to pan. Updated once a day and cached in the browser; tap a tile for details, watchlist symbols open their chart
- TradingView watchlist import: export from TradingView (Watchlist →
  Advanced view → Download list as TXT, paid plans) and import via the
  **TradingView import** in the menu (file or paste).
  Sections become tags, categories are auto-suggested, and a confirmation
  screen (new / already-registered tag-only / excluded with reasons) is
  always shown before anything changes. Existing symbols, categories,
  memos and tags are never overwritten; the import can be undone as one
  batch. JP/US stocks and ETFs are supported; FX, crypto, futures and
  indices are excluded. Tag chips filter Tiles/List, and custom
  (non-built-in) categories can be added/renamed/deleted. Alternatively,
  attach the .txt to your Muse in chat and ask it to reflect it in your
  dashboard — it must preview first and commit only after your approval
  (contract in docs/DESIGN.md §14)
- Chunked price loading for large watchlists: prices load 10 symbols at a
  time and render progressively with a progress bar in the header, instead
  of firing every request at once (which throttles/fails wholesale around
  60+ symbols on the unofficial API). Results are cached in the browser
  for 15 minutes, so reopening shows prices immediately; symbols that
  fail are shown as failed cards with a per-symbol retry button plus a
  "Retry failed" button in the header. Batch quote requests (heatmap,
  screening) are likewise capped at 10 symbols per call, client- and
  server-side, and a failed chunk no longer sinks the whole batch
- Add/remove symbols, memos, tags, label-change alerts (browser localStorage)
- Category taxonomy: broad JP/US categories prepared up front (theme categories
  such as 🇯🇵 Defense & Heavy Industry / 🇺🇸 Space & Defense / AI &
  Semiconductors plus JP 12 / US 10 sector categories and Other). Country is
  shown with 🇯🇵/🇺🇸 flag emoji instead of text suffixes. Zero-item categories
  never appear on display surfaces (summary, filter, heatmap) — only in the
  add/move selectors, grouped 🇯🇵 Japan / Common / 🇺🇸 US with the symbol's
  country first. Adding shows a suggested category (theme rules →
  industry rules → Other; never an unconditional Infrastructure/Mega Tech
  fallback) that you can change before adding, with a warning when the
  category country does not match the symbol
- Operation feedback is a pale-yellow toast naming the destination category
  (auto-dismisses in ~3.5s, tap to dismiss; errors are pale red and stay
  longer) instead of blocking alerts
- Bollinger band-walk days: consecutive closes with %B ≥ 0.95, shown as e.g.
  "BB %B 1.19 (band walk day 2 · upper-band breakout)" in the chart header
  (with definition note) and on tiles/list when active. The chart state
  label sits immediately after the symbol name at top-left; tile/list badges
  stay top-right
- Fundamentals panel in the chart detail (watchlist and candidate preview):
  grouped into Valuation / Profitability & growth / Consensus, 12px labels,
  16px semibold mono values, hairline rows. Each valuation metric (trailing
  & forward PER, PBR, PSR, EV/EBITDA, FCF yield, dividend yield) gets a
  Cheap / Neutral / Expensive badge and profitability metrics (ROE, operating
  margin, revenue growth) a High / Mid / Low badge, judged against the
  same-market, same-**sector** median (sector level, not industry) computed
  from already-saved data — screening candidates plus cached fundamentals in
  localStorage, no extra bulk fetching. Ratio <0.8x = cheap, 0.8–1.25x =
  neutral, >1.25x = expensive (FCF/dividend yield inverted; dividend median
  covers dividend payers only). The median and sample size n are shown per
  metric; n<5 falls back to an absolute basis (e.g. forward PER <15 / 15–25 /
  >25) and says so. A one-line mechanical tally heads the panel
  ("Valuation: Cheap (5 cheap / 2 neutral / 0 expensive of 7) · ...") — a
  mechanical state, not investment advice. The indicator panel above the
  chart (price, RSI, SMA 25/75/200, BB %B, volume, 1M/6M) uses the same
  typography
- Theme presets (Semiconductors, Defense & Space, Cybersecurity, AI & Cloud, Dividend & Value, Japan Large Cap): one click adds ~10 representative JP/US symbols incl. a sector ETF into a category named after the preset; duplicates are skipped and everything stays freely editable
- English / Japanese UI (default English) and dark/light toggle in the header; below 900px the header collapses to primary tabs + a hamburger menu holding theme, language, refresh, add-symbol, and presets
- Dark / light mode toggle in the header (☾/☀): follows `prefers-color-scheme` initially, choice persists in localStorage; green = up/good and red = down/danger in both themes

## Screenshots

Tile grid — mini charts lined up, with outline label badges at the top-right
of each tile:

![Tile grid view with mini charts and outline label badges](docs/screenshot-tiles.svg)

Market heatmap (Nikkei 225) — tile area = market cap, color = day change %,
grouped by sector with wrapping sector chips:

![Nikkei 225 market heatmap treemap grouped by sector](docs/screenshot-heatmap.svg)

Screening — mechanical candidates for uptrend dips / MACD turns / 200DMA
recovery:

![Screening tab with candidate tiles](docs/screenshot-screening.svg)

Individual symbol chart — daily/weekly, moving averages, Bollinger Bands,
volume-by-price on the right, volume bars, MACD, RSI, fundamentals, memo/tags:

![Individual symbol chart with volume, MACD and RSI panes](docs/screenshot-chart.svg)

Morning Paper tab — newspaper-style daily edition (sample edition shown;
symbol names tap through to charts, news headlines are external links):

![Morning Paper tab with sample edition](docs/screenshot-paper.svg)

Mobile width — Overview with the wrapping indices grid and hamburger menu:

<img src="docs/screenshot-mobile.svg" alt="Mobile-width Overview with market indices grid, summary, and signals" width="320">

## For Muse / AI agents — please ask first

If a user gives you this repository's URL and asks you to set it up
(e.g. in Muse), **do not proceed automatically**. First ask and confirm:

1. **May I create a Space for this?** （スペースを作っていいですか）
   Or would you rather just run it locally / only read the code?
2. **Scope**: the dashboard Space only. Do **not** set up market-news
   delivery, side chats, scheduled news digests, or alerts-by-message
   unless the user explicitly asks for them.
3. **Symbols**: start with the default popular JP/US tickers, or use the
   user's own watchlist?
4. **Language**: English (default) or Japanese UI?

Only start building after the user confirms. To recreate the dashboard
faithfully (layout, colors, breakpoints, chart composition), follow
[docs/DESIGN.md](docs/DESIGN.md) — it records the exact values from the
reference implementation. Keep the constraints: Japanese (.T) and US
symbols only, green = up/good, red = down/danger, Overview as the
default tab, outline label badges at the tile top-right, and the disclaimer that
this is not investment advice.

## Run
Requires Python 3.8+ (standard library only, no dependencies).

```bash
python3 server.py
# open http://localhost:8765
```

Set `PORT` env var to change the port.

## Data sources & limitations
- Prices come from the **Yahoo Finance chart API, which is unofficial**. It may break,
  be delayed, or be rate-limited at any time. Respect the provider's terms; personal use.
- Heatmap market cap / day change come from Yahoo's batch quote endpoint
  (also unofficial, crumb session handled by `server.py`). Index constituents
  are bundled in `public/heatmap-data.js` (S&P 500: Wikipedia GICS list;
  Nikkei 225: Japanese Wikipedia sector tables, retrieved 2026-12-17) and
  need a manual refresh when constituents change. Japanese S&P 500 display names (`HEATMAP_NAME_JA`) come from Wikidata Japanese labels / Japanese Wikipedia titles matched by ticker (retrieved 2026-12-28). Heatmap data is fetched
  once per day per index and cached in localStorage — no intraday polling.
- Screening fetches daily closes for the full universe (~740 symbols) from
  Yahoo's spark batch endpoint when you press Run (full charts with volume
  only for technical passers) — expect a few minutes and possible Yahoo
  rate limits. Nasdaq-100 constituents are fetched at run
  time from Wikipedia ("List of NASDAQ-100 companies") via `server.py`
  (cached 12h server-side, last good copy cached in the browser); on failure
  the screen continues with Nikkei 225 + S&P 500 and says so. Fundamentals
  (ROE/ROA/margins/forward PER/revenue growth/sector) come from Yahoo's
  quoteSummary endpoint, fetched only for technical passers.
- **Japanese and US listings only** (JP symbols use the `.T` suffix, e.g. `7203.T`).
- No margin/credit-ratio data, no order placement.
- **Not real-time**: data is delayed and daily-bar based. This is not a
  real-time quote service and is not suitable for day trading.

## Disclaimer
This software is for information and education only. **It is not investment advice and
does not recommend buying or selling any security.** Prices are **delayed and
daily-bar based, not real-time**, and must not be relied on for day trading or
order decisions. Labels and screening scores are
mechanical descriptions of past price data, not predictions. Use at your own risk.

## License
MIT

## Support
[If this helped, coffee is appreciated ☕](https://buymeacoffee.com/jackyfuji)

---

# Muse Stock Viewer（日本語）

**日本株（.T）と米国株のみ**対応のセルフホスト型株価ウォッチダッシュボードです。
ミニチャート付きタイル表示、銘柄ごとの全画面チャート（日足／週足、移動平均、
ボリンジャーバンド、価格帯別出来高、MACD、RSI）、地合い指数、機械的スクリーニング。高密度ミニマルな金融ターミナル風デザイン（角丸3px・罫線・枠線バッジ・モノスペース数値・チャコール背景）。
メモ・タグ・アラート（ブラウザのlocalStorage保存）。上昇・良い＝緑、下落・危険＝赤。
スマホ縦長／折りたたみ展開時の中間幅／PC横長に対応します。

## 機能
- 概要タブ（デフォルト）：最新アラート（ある時）→初動ウォッチャー要約（市場別件数・新規参入数・最終実行・市場バランスを考慮した上位6候補）→区切り→地合い指数グリッド（折り返し表示、横スクロールなし）→ラベルまとめ→シグナル（直近10営業日のイベント：MACDクロス、25日線／200日線奪取、RSI過熱・売られ過ぎ）→カテゴリ→値動き上位。ウォッチリスト本体はタイル／一覧タブに分離
- 朝刊タブ：新聞風の日次紙面（題字は日付と1行、例「マーケット朝刊　2026年12月18日（金）」。明朝見出し・罫線、PC3段組み／スマホ1段組み、ライトは生成り紙面・ダークは墨色紙面、上昇グリーン／下落・過熱レッド）。1号に一面見出し・リード・指数帯・ラベル分布バー・シグナル・初動ウォッチャー件数と候補・カテゴリ別市況・リンク付きニュースを掲載。紙面の銘柄名タップでアプリ内の個別チャートへ遷移（ウォッチ銘柄は通常詳細、未登録候補は候補プレビュー、↗はYahoo Finance／株探）、ニュース見出しは外部リンク、日付チップ＋前号/次号で過去号へ移動。紙面はlocalStorageに保存（直近30号、同日上書き）し、紙面JSONの取り込み（貼り付け／ファイル、書き出しも可）で追加。同梱の**サンプル**号はレイアウト確認用で数値は実在の市況ではありません。毎朝の運用: あなたのMuseに紙面JSON（スキーマはdocs/DESIGN.md §13）を作ってもらって取り込みます。依頼文例:「今日のマーケット朝刊の紙面JSONを作って。見出し、リード、指数、ラベル分布、シグナル、初動ウォッチャー新規参入、カテゴリ、リンク付きニュース。機械的な状態表示で投資助言にしないこと」
- 2層ラベル：クロスはイベント、ラベルは状態。転換サイン（MACDゴールデンクロス／25日線奪取／200日線回復）で**転換確認中**（黄緑アウトライン、日数表示）に入り、**上昇トレンド**は5営業日の維持確認（200日線上、25日線>75日線で上向き、直近5日中4日終値>25日線、MACDヒストグラム>0）後に昇格。だましは調整済み監視／中立へ戻り、降格は25日線3日連続割れ等のヒステリシス。過熱（RSI 70以上）／売られ過ぎ（RSI 30以下）は表示優先で、裏の状態をチャート詳細に併記。直近10営業日のイベントは発生日付きシグナルバッジ（例「MACDゴールデンクロス 本日」「200日線回復 1日前」、最大3個）としてタイル・一覧・チャート詳細・候補プレビューに表示し、概要のシグナルも同じ定義。フッタ注意書きは短い箇条書き4点
- タイル表示（gap 6px）：ミニチャート＋右上の枠線ラベルバッジ（上昇トレンド／転換確認中／調整済み監視／過熱／売られ過ぎ／中立、過熱のみ薄い赤塗り）。タイル・一覧とも当日の出来高と20日平均比（2倍以上はアンバー強調）
- 全画面チャート：日足／週足切替、移動平均25/75/200（週足13/26/52）、ボリンジャーバンド、価格帯別出来高、出来高バー（上昇日緑／下落日赤、20期間平均線付き）、MACD、RSI。時間軸ズーム：ホイール／ピンチで拡大縮小、ドラッグで移動、ダブルクリック／ダブルタップ／⤢でリセット、期間プリセット（日足1M/3M/6M/1Y/全期間、週足6M/1Y/3Y/5Y/全期間）、全ペイン同期
- 地合い指数グリッド（日経平均・S&P 500・NASDAQ・SOX・VIX・ドル円・米10年金利・米債券AGG・ビットコインBTC-USD）もチャート表示
- スクリーニングタブ（プリセット2種）：
  - **初動ウォッチャー**：日経225／S&P 500／Nasdaq-100（Wikipedia構成銘柄表、重複銘柄は1行で「S&P 500 / Nasdaq-100」併記、Nasdaq-100取得失敗時は他2市場で続行し明示）を2レーンで評価。上昇トレンド（株価>SMA25>SMA75>SMA200、SMA25/75上向き、25日線乖離+10%以内、RSI 45–62）と転換初動（25日線奪取・乖離0〜+12%、SMA7>SMA25かつ上向き、MACDゴールデンクロス10営業日以内、RSI 45–65、BB %B≦0.95、200日線乖離≧−25%、出来高増）。両レーン共通で時価総額 日本1,000億円以上／米国50億ドル以上、20日平均売買代金 日本3億円以上／米国2,000万ドル以上。テクニカル通過後にのみファンダを取得。100点スコア（レーン別）、理由チップ、新規参入／継続回数の追跡（localStorage）、市場別ファネル、ウォッチ済みは既定で非表示。予想純利益率・非GAAP予想PERは実績純利益率・営業利益率と予想PERで代理（定義差はUIに注記）
  - **押し目・転換（ウォッチ内）**：従来のウォッチリスト内スコアリング（押し目／MACDゴールデンクロス／200日線回復）
  - 候補カード（概要上位6件・スクリーニング）はウォッチ追加前でもチャートプレビューを開ける（「未登録・スクリーニング候補」表示、スコア／レーン／理由、提案カテゴリ選択＋追加、候補リスト内前後移動）。プレビューだけではウォッチ／メモ／アラートを作らない
- 市場ヒートマップタブ（日経225／S&P 500）：タイル面積＝時価総額、色＝前日比（上昇緑／下落赤、±3%で飽和）、セクター別グループ＋セクターラベル＋折り返し表示のセクターチップ行（横スクロール不要）。セクター名はUI言語に追随し（日本語UIではGICSセクターを日本語、英語UIでは日経セクターを英語で表示）、S&P 500のタイルは日本語UIで日本語の会社名を表示します（397/503銘柄、Wikidata／日本語Wikipedia由来。残りは英語名）。セクターチップ／セクター名タップでそのセクターにズーム（パンくずで戻る）、ピンチ／Ctrl+ホイール／ズームボタンで1〜6倍拡大＋ドラッグ移動。1日1回取得してブラウザにキャッシュ。タイルタップで詳細、ウォッチリスト銘柄はチャートを開く
- TradingViewウォッチリスト取り込み：TradingView（ウォッチリスト →
  Advanced view →「Download list as TXT」、有料プラン）で書き出し、
  メニューの**「TradingView取込」**から
  ファイル／貼り付けで取り込みます。セクションはタグになり、
  カテゴリは自動提案され、変更前に必ず確認画面（新規追加／
  登録済みはタグだけ追加／除外は理由付き）が出ます。既存の銘柄・
  カテゴリ・メモ・タグは上書きされず、取り込みは一括で取り消せます。
  日本株・米国株とETFに対応し、FX・暗号資産・先物・指数は除外です。
  タグチップでタイル／一覧を絞り込め、カスタムカテゴリ
  （正規カテゴリ以外）は追加・改名・削除できます。代わりに .txt を
  チャットであなたのMuseに添付して反映を頼む形でも使えます。その場合も
  プレビュー提示とあなたの承認後にだけ確定します（契約は
  docs/DESIGN.md §14）
- 大きなウォッチリスト向けの段階取得：株価は10銘柄ずつ取得して取れた分から
  順に表示し、ヘッダーに進捗バーを出します（全件一斉取得は非公式APIで
  60銘柄超あたりから制限・全件失敗の原因になります）。取得結果はブラウザに
  15分キャッシュされ、開き直し時はほぼ即時表示。取得に失敗した銘柄は
  失敗カード＋銘柄ごとの再取得ボタン、ヘッダーにも「失敗分を再取得」
  ボタンを表示します。バッチquote取得（ヒートマップ・スクリーニング）も
  1回10銘柄までに制限（クライアント・サーバー両側）し、一部チャンクの
  失敗で全体が落ちないようにしています
- 銘柄の追加・削除、メモ、タグ、ラベル変化アラート
- カテゴリ体系：大まかなカテゴリをあらかじめ充実（🇯🇵防衛・重工／🇺🇸宇宙・防衛／AI・半導体等のテーマ＋日本12・米国10の業種カテゴリ＋その他）。国は（日）/（米）表記ではなく🇯🇵🇺🇸国旗絵文字で表示。ゼロ件カテゴリは表示面（市況・絞り込み・ヒートマップ）に出さず、追加先／移動セレクタにだけ🇯🇵日本／共通／🇺🇸米国グループ（銘柄の国を先頭）で表示。追加時は提案カテゴリ（テーマ判定→業種判定→その他。インフラ・通信／メガテックへの無条件フォールバックなし）を表示し追加前に変更可能で、国不一致は警告
- 操作完了は淡い黄色のトースト（追加先カテゴリ明示、約3.5秒で自動消去、タップで消去。エラーは淡赤で長め表示）
- BBバンドウォーク日数：終値BB %B≧0.95の連続日数を「BB %B 1.19（バンドウォーク2日目・上限突破）」のようにチャート詳細（定義注記付き）とタイル／一覧に表示。チャート詳細の状態ラベルは左上の銘柄名直後（タイル／一覧の右上バッジは維持）
- チャート詳細（ウォッチ銘柄・候補プレビュー両方）のファンダメンタル欄：
  「バリュエーション／収益性・成長／コンセンサス」にグループ分けし、
  ラベル12px・値16px太字等幅・罫線区切り。各バリュエーション指標
  （PER実績/予想、PBR、PSR、EV/EBITDA、FCF利回り、配当利回り）に
  割安/中立/割高、収益性・成長（ROE、営業利益率、売上成長率）に
  高/中/低バッジ。判定は保存済みデータ（スクリーニング候補＋
  localStorageにキャッシュしたファンダ、新規大量取得なし）から計算する
  同市場・同**セクター**中央値との比（業界単位ではなくセクター単位。
  0.8倍未満=割安、0.8〜1.25倍=中立、1.25倍超=割高。FCF・配当利回りは
  逆転、配当中央値は配当あり銘柄のみ）。中央値とサンプル数nを指標ごとに
  併記し、n<5は絶対基準（例: 予想PER<15/15-25/>25）にフォールバックして
  明示。冒頭に機械的集計サマリー1行（投資助言ではない）。チャート上部の
  指標パネル（株価・RSI・25/75/200日線・BB %B・出来高・1ヶ月/6ヶ月）も
  同じタイポグラフィ
- テーマプリセット（半導体／防衛・宇宙／セキュリティ／AI・クラウド／配当・バリュー／日本大型株）：代表銘柄約10（セクターETF含む）をワンクリックでプリセット名のカテゴリへ追加。重複はスキップし、追加後は自由に編集・削除可能
- 英語／日本語UI（デフォルト英語）とダーク／ライト切替はヘッダーに配置。900px未満では主要タブ＋ハンバーガーメニュー（テーマ／言語／データ更新／銘柄追加／プリセット）に集約
- ダーク／ライトモード切替（ヘッダーの☾/☀）：初期値はOS設定（prefers-color-scheme）に従い、選択はlocalStorageに保存。どちらのテーマでも上昇・良い＝緑、下落・危険＝赤

## スクリーンショット

全体画面（概要）は冒頭の画像です。その他は英語版の Screenshots セクションに
次の順で掲載しています。

- タイル表示：ミニチャートが並び、各タイル右上に枠線ラベルバッジ
- 市場ヒートマップ（日経225）：面積＝時価総額、色＝前日比、セクター別
- スクリーニング：押し目／MACD転換／200日線回復の機械的候補
- 個別銘柄チャート：日足／週足、移動平均、ボリンジャーバンド、
  価格帯別出来高、出来高バー、MACD、RSI、ファンダメンタル、メモ／タグ
- 朝刊タブ：新聞風の日次紙面（サンプル号、銘柄タップでチャートへ、ニュースは外部リンク）
- スマホ幅：地合い指数グリッドとハンバーガーメニュー

## Muse / AIエージェントへ — まず確認してください

ユーザーがこのリポジトリのURLを渡してセットアップを求めた場合
（Museなど）、**勝手に進めないでください**。まず次を確認してください。

1. **スペースを作っていいですか**。それともローカル実行やコードを読むだけでよいですか。
2. **範囲**：ダッシュボードのスペースのみ。マーケットニュース配信、
   サイドチャット、定期ニュース配信、メッセージ通知は、ユーザーが
   明示的に求めた場合以外は作らないでください。
3. **銘柄**：デフォルトの定番日米銘柄で始めるか、ユーザー自身の
   ウォッチリストを使うか。
4. **言語**：英語（デフォルト）か日本語UIか。

ユーザーの確認が取れてから構築を始めてください。レイアウト・色・
ブレークポイント・チャート構成を忠実に再現するには
[docs/DESIGN.md](docs/DESIGN.md) に従ってください（実コードの値を
記録しています）。制約は維持してください：日本株（.T）と米国株のみ、
上昇・良い＝緑／下落・危険＝赤、概要タブがデフォルトでウォッチリストはタイル／一覧、
ラベルバッジはタイル右上、投資助言ではない旨の明記。

## 起動
Python 3.8以上のみ（標準ライブラリのみ、依存なし）。

```bash
python3 server.py
# http://localhost:8765 を開く
```

## データと制約
- 株価は **Yahoo Financeの非公式API** を使用します。予告なく壊れる・遅延する・
  レート制限を受ける可能性があります。提供元の規約を尊重し、個人利用に留めてください。
- ヒートマップの時価総額・前日比はYahooのバッチquoteエンドポイント（非公式、
  crumbセッションは `server.py` が処理）から取得します。指数構成銘柄は
  `public/heatmap-data.js` に同梱（S&P 500：WikipediaのGICS一覧、日経225：
  日本語Wikipediaのセクター別表、2026-12-17取得）し、構成変更時は手動更新が
  必要です。ヒートマップデータは指数ごとに1日1回取得しlocalStorageに
  キャッシュします（日中ポーリングなし）。
- スクリーニング実行時は母集団全体（約740銘柄）の日足終値をYahooのspark
  一括エンドポイントから取得します（出来高付きの全チャートはテクニカル通過
  銘柄のみ）。数分かかることと、Yahooのレート制限を受ける可能性が
  あることに注意してください。
  Nasdaq-100構成銘柄は実行時にWikipedia（List of NASDAQ-100 companies）から
  `server.py` 経由で取得します（サーバー側12時間キャッシュ、ブラウザにも
  最終成功分をキャッシュ）。取得失敗時は日経225＋S&P 500のみで続行し明示します。
  ファンダメンタル（ROE/ROA/利益率/予想PER/売上成長率/セクター）はYahooの
  quoteSummaryから、テクニカル通過銘柄分だけ取得します。
- **日本株と米国株のみ**対応（日本株は `7203.T` のように `.T` 付き）。
- 信用倍率・発注機能はありません。
- **リアルタイムではありません**：データは遅延あり・日足ベースです。
  リアルタイム株価サービスではなく、デイトレ用途には使えません。

## 免責
本ソフトウェアは情報提供・学習目的のみです。**投資助言ではなく、いかなる有価証券の
売買も推奨しません。** 株価は**遅延あり・日足ベースでリアルタイムではなく**、
デイトレや発注判断の根拠にはしないでください。 ラベルやスクリーニングスコアは過去の価格データの機械的な
記述であり、将来の予測ではありません。自己責任でご利用ください。

## ライセンス
MIT

## サポート
[If this helped, coffee is appreciated ☕](https://buymeacoffee.com/jackyfuji)（役に立ったらコーヒーで応援いただけると嬉しいです）
