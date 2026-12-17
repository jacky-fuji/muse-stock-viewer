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
- Overview tab (default): wrapping market-indices grid (no horizontal scrolling), label summary, signals (MACD crosses / RSI extremes), categories, top movers — the watchlist itself lives in Tiles/List so each page stays short
- Tile grid (6px gap) with mini charts and outline label badges at the top-right (Uptrend / Watch / Overheated / Oversold; only Overheated keeps a light red fill); tiles and list show today's volume + ratio vs 20-day average (amber highlight at ≥2x)
- Full chart per symbol: daily/weekly toggle, MA 25/75/200 (13/26/52 weekly), Bollinger Bands, volume-by-price, volume bars pane (green/red by up/down day, 20-period average line), MACD, RSI. Time-axis zoom: mouse wheel / pinch to zoom, drag to pan, double-click/tap or ⤢ to reset, range presets (1M/3M/6M/1Y/All daily, 6M/1Y/3Y/5Y/All weekly); all panes stay in sync
- Market indices grid (Nikkei 225, S&P 500, NASDAQ, SOX, VIX, USD/JPY, US 10Y, US Bonds AGG, Bitcoin BTC-USD), hairline cells wrapping onto multiple rows (no horizontal scrolling), tap for chart
- Screening tab: uptrend dips, MACD golden crosses, 200DMA recovery (mechanical states)
- Market heatmap tab (Nikkei 225 / S&P 500): treemap with tile area = market cap, color = day change % (green up / red down, saturates at ±3%), grouped by sector with sector labels and a wrapping sector-chip row (chips flow onto multiple rows, no horizontal scrolling). Tap a sector chip or label to zoom into that sector (breadcrumb to go back); pinch / Ctrl+wheel / zoom buttons magnify (1–6x) with drag to pan. Updated once a day and cached in the browser; tap a tile for details, watchlist symbols open their chart
- Add/remove symbols, memos, tags, label-change alerts (browser localStorage)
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
  need a manual refresh when constituents change. Heatmap data is fetched
  once per day per index and cached in localStorage — no intraday polling.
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
- 概要タブ（デフォルト）：地合い指数グリッド（折り返し表示、横スクロールなし）、ラベルまとめ、シグナル（MACDクロス／RSI過熱・売られ過ぎ）、カテゴリ、値動き上位。ウォッチリスト本体はタイル／一覧タブに分離し、各ページの縦スクロールを短く
- タイル表示（gap 6px）：ミニチャート＋右上の枠線ラベルバッジ（上昇トレンド／調整済み監視／過熱／売られ過ぎ、過熱のみ薄い赤塗り）。タイル・一覧とも当日の出来高と20日平均比（2倍以上はアンバー強調）
- 全画面チャート：日足／週足切替、移動平均25/75/200（週足13/26/52）、ボリンジャーバンド、価格帯別出来高、出来高バー（上昇日緑／下落日赤、20期間平均線付き）、MACD、RSI。時間軸ズーム：ホイール／ピンチで拡大縮小、ドラッグで移動、ダブルクリック／ダブルタップ／⤢でリセット、期間プリセット（日足1M/3M/6M/1Y/全期間、週足6M/1Y/3Y/5Y/全期間）、全ペイン同期
- 地合い指数グリッド（日経平均・S&P 500・NASDAQ・SOX・VIX・ドル円・米10年金利・米債券AGG・ビットコインBTC-USD）もチャート表示
- スクリーニングタブ：押し目／MACDゴールデンクロス／200日線回復の機械的抽出
- 市場ヒートマップタブ（日経225／S&P 500）：タイル面積＝時価総額、色＝前日比（上昇緑／下落赤、±3%で飽和）、セクター別グループ＋セクターラベル＋折り返し表示のセクターチップ行（横スクロール不要）。セクターチップ／セクター名タップでそのセクターにズーム（パンくずで戻る）、ピンチ／Ctrl+ホイール／ズームボタンで1〜6倍拡大＋ドラッグ移動。1日1回取得してブラウザにキャッシュ。タイルタップで詳細、ウォッチリスト銘柄はチャートを開く
- 銘柄の追加・削除、メモ、タグ、ラベル変化アラート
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
