# Muse Stock Viewer

A self-hosted stock watch dashboard for **Japanese (.T) and US symbols only**.
Tile grid with mini charts, full charts (daily/weekly, moving averages, Bollinger Bands,
volume-by-price, MACD, RSI), market indices, mechanical screening, memos/tags/alerts
stored locally in your browser. Green = up/good, red = down/danger.
Responsive for phone portrait, foldable unfolded width, and PC.

## Features
- Tile grid (default) with mini charts and label chips (Uptrend / Watch / Overheated / Oversold)
- Full chart per symbol: daily/weekly toggle, MA 25/75/200 (13/26/52 weekly), Bollinger Bands, volume-by-price, MACD, RSI
- Market indices tiles (Nikkei 225, S&P 500, NASDAQ, SOX, VIX, USD/JPY, US 10Y) with charts
- Screening tab: uptrend dips, MACD golden crosses, 200DMA recovery (mechanical states)
- Add/remove symbols, memos, tags, label-change alerts (browser localStorage)
- English / Japanese UI, switcher in the header (default English)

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
- **Japanese and US listings only** (JP symbols use the `.T` suffix, e.g. `7203.T`).
- No margin/credit-ratio data, no real-time quotes, no order placement.

## Disclaimer
This software is for information and education only. **It is not investment advice and
does not recommend buying or selling any security.** Labels and screening scores are
mechanical descriptions of past price data, not predictions. Use at your own risk.

## License
MIT

---

# Muse Stock Viewer（日本語）

**日本株（.T）と米国株のみ**対応のセルフホスト型株価ウォッチダッシュボードです。
ミニチャート付きタイル表示、銘柄ごとの全画面チャート（日足／週足、移動平均、
ボリンジャーバンド、価格帯別出来高、MACD、RSI）、地合い指数、機械的スクリーニング、
メモ・タグ・アラート（ブラウザのlocalStorage保存）。上昇・良い＝緑、下落・危険＝赤。
スマホ縦長／折りたたみ展開時の中間幅／PC横長に対応します。

## 機能
- タイル表示（デフォルト）：ミニチャート＋ラベルチップ（上昇トレンド／調整済み監視／過熱／売られ過ぎ）
- 全画面チャート：日足／週足切替、移動平均25/75/200（週足13/26/52）、ボリンジャーバンド、価格帯別出来高、MACD、RSI
- 地合い指数（日経平均・S&P 500・NASDAQ・SOX・VIX・ドル円・米10年金利）もチャート表示
- スクリーニングタブ：押し目／MACDゴールデンクロス／200日線回復の機械的抽出
- 銘柄の追加・削除、メモ、タグ、ラベル変化アラート
- 英語／日本語UI（ヘッダーで切替、デフォルト英語）

## 起動
Python 3.8以上のみ（標準ライブラリのみ、依存なし）。

```bash
python3 server.py
# http://localhost:8765 を開く
```

## データと制約
- 株価は **Yahoo Financeの非公式API** を使用します。予告なく壊れる・遅延する・
  レート制限を受ける可能性があります。提供元の規約を尊重し、個人利用に留めてください。
- **日本株と米国株のみ**対応（日本株は `7203.T` のように `.T` 付き）。
- 信用倍率・リアルタイム株価・発注機能はありません。

## 免責
本ソフトウェアは情報提供・学習目的のみです。**投資助言ではなく、いかなる有価証券の
売買も推奨しません。** ラベルやスクリーニングスコアは過去の価格データの機械的な
記述であり、将来の予測ではありません。自己責任でご利用ください。

## ライセンス
MIT
