# 混雑予測カレンダー月次更新自動化計画

更新日: 2026-03-13

## 現状フロー

### 1. GitHub Pages の公開構成

- GitHub Pages の本番は `main` ブランチ上の静的サイトで運用されている。
- Git で追跡されているのは `README.md`、`index.html`、`car.png`、`person.png` のみで、予測処理一式は `origin/main` に含まれていない。
- `car_prediction/` 配下はローカルに存在するが未追跡であり、現状は属人的なローカル作業に依存している。

### 2. 予測入力の準備

- `car_prediction/inf.py` は、2025-06-01 から 2025-06-30 までの固定日付で予測入力テンプレートを作成する。
- 同スクリプトは `holiday`、曜日フラグ、`day_of_week_*` を生成し、`highest`、`lowest`、`wind`、各種イベント列を `0` で初期化して `hour_test1.csv` を出力する。
- コメントに「必要に応じて手入力」とあり、気象値とイベント値は別途人手で補完する前提になっている。
- 実際に予測に使われている入力は `hour_test1_250608.csv` であり、`hour_test1.csv` を生成した後に人が編集し、別名保存している運用とみられる。

### 3. 予測処理

- `car_prediction/main.py` が Python 側の予測処理の入口になっている。
- `hour_train1.csv` を学習データとして読み込み、`Unnamed: 0`、`date`、`car` を除いた列を特徴量として LightGBM を毎回学習している。
- 学習後に `hour_test1_250608.csv` を読み込み、予測値を `predicted_car` に格納する。
- `predicted_people` は `predicted_car * 2.73` を四捨五入して整数化している。
- その後、2025年6月のみを抽出して `2025_june_prediction.csv` を出力し、別途 `feature_importance.csv` も保存している。
- 同スクリプトは `plt.show()` を呼んでおり、ローカルでの対話実行を前提としている。

### 4. 公開データへの反映

- 予測結果はそのまま GitHub Pages に置かれておらず、Google Sheets に転記して公開 CSV として配信している。
- `index.html` は以下の 2 本の Google Sheets 公開 CSV を読み込む。
  - current month 用 URL
  - next month 用 URL
- `index.html` は祝日 API `https://holidays-jp.github.io/api/v1/date.json` と Google Sheets CSV を `fetch` し、CSV をクライアント側で分解して `date,cars,people` 形式へ変換している。

### 5. 毎月の運用で発生している手作業

- `inf.py` の対象月を書き換える。
- `hour_test1.csv` を生成し、気象値とイベント値を人手で補完する。
- 補完後の CSV を別名で保存し、`main.py` 側の入力ファイル名と合わせる。
- 予測結果を Google Sheets に転記する。
- `index.html` の current month / next month 用 URL を必要に応じて差し替える。
- Git 履歴上、Google Sheets URL は 2025-07-15 と 2025-08-30 に差し替えられており、月送りのたびに URL ローテーションが発生していた形跡がある。

## 問題点

### 1. 月次運用のハードコード

- `car_prediction/inf.py` は 2025年6月固定であり、毎月コード修正が必要。
- `car_prediction/main.py` は `hour_test1_250608.csv` と `2025_june_prediction.csv` を固定参照しており、対象月ごとにファイル名変更が必要。
- `car_prediction/fig.py` と `car_prediction/fig_l.py` も 2025年6月固定で、印刷物生成まで同じ問題を抱えている。

### 2. Google Sheets 依存が強い

- 公開データの最終配信元が GitHub Pages 内のファイルではなく Google Sheets 公開 CSV になっている。
- current month と next month の 2 本の URL を `index.html` に直書きしているため、毎月 URL 差し替えが必要になる。
- データの転記・公開・参照先切替が手作業で分断されている。

### 3. Git 管理が不完全

- `origin/main` に含まれるのは静的サイトの最小構成だけで、`car_prediction/` は Git 未追跡。
- 予測ロジック、学習データ、入力 CSV、出力 CSV が GitHub 上で再現できない。
- `.gitignore` も存在せず、将来 Git に取り込む対象と除外対象の整理がされていない。

### 4. 実行環境の再現性が低い

- `requirements.txt`、`pyproject.toml` などの依存定義が存在しない。
- 現環境では `jpholiday` が未導入であり、`car_prediction/inf.py` はそのままでは動作しない。
- `lightgbm`、`scikit-learn`、`matplotlib` などもローカル環境依存になっている。

### 5. 自動化しにくい実装

- `main.py` は学習、評価、予測、可視化、CSV 出力を 1 ファイルで実行しており、バッチ処理の入口として再利用しにくい。
- `plt.show()` を含むため、GitHub Actions のような headless 環境でそのまま動かしにくい。
- `feature_importance.csv` は公開用データではないが、同じ実行フローで生成されている。

### 6. データ契約が曖昧

- 学習側の `day_of_week_*` は `bool`、予測入力側は `int64` で型が一致していない。
- 公開側では Google Sheets から読んだ値を `parseInt` で処理しているため、小数を含む `predicted_car` は暗黙に切り捨てられる。
- 入力テンプレート、モデル入力、公開 CSV の各段階でスキーマ定義が明文化されていない。

### 7. 学習データ更新経路が不明

- `hour_train1.csv` の末尾は 2025-02-28 までで止まっている。
- どこで最新実績データを集計・更新するのかがこのリポジトリからは分からない。
- 月次予測を自動化しても、学習データ更新が別運用のままでは精度維持が難しい。

### 8. 予測に使う説明変数が限定的

- 現状の特徴量は曜日、祝日、気象、手入力イベントが中心であり、直近需要の流れを直接表す情報を十分に使えていない。
- 最新の実績駐車台数が継続投入されていないため、需要構造の変化をモデルに反映しにくい。
- 気象列は手入力前提であり、予報ベースの降水量、降雪、天気区分のような説明変数が不足している。
- 交通規制、臨時駐車場、シャトル運行、連休や学校休暇など、需要や供給を左右する要因を十分に扱えていない。
- `predicted_people` は `predicted_car * 2.73` の固定倍率換算であり、観光客数を目的変数として直接学習していない。

## 提案構成

### 1. 基本方針

- Google Sheets は「月次入力の編集場所」として残す。
- GitHub Pages は repo 内の静的データファイルだけを参照する。
- 予測処理は GitHub Actions から実行できるバッチ入口へ整理する。
- 本番ブランチは `main` のまま維持し、開発は専用ブランチ、公開確認は preview 用 GitHub Pages に分離する。

### 2. 想定アーキテクチャ

#### 入力取得

- Google Sheets 公開 CSV を 1 本だけ入力元として使う。
- URL は repo variable `FORECAST_INPUT_CSV_URL` で注入する。
- Google Sheets では人が翌月以降の気象値とイベント値を編集する。

#### 前処理

- Python 側で `date` から `year`、`month`、`day`、`week`、曜日フラグ、`day_of_week_*` を生成する。
- Google Sheets 入力では以下の列を必須契約とする。
  - `date`
  - `highest`
  - `lowest`
  - `wind`
  - `lightup`
  - `higurashi`
  - `doburoku`
  - `alpen`
  - `kouyou`
  - `japanet`
  - `shogatsu`
  - `goldenweek`
  - `obon`
- イベント列の空欄は `0` 扱いとし、対象日欠落や必須列欠落はジョブ失敗にする。

#### 予測

- 将来の入口は `scripts/run_monthly_forecast.py` に統一する。
- 想定 CLI は以下とする。

```bash
python3 scripts/run_monthly_forecast.py \
  --sheet-url ... \
  --base-month YYYY-MM \
  --months 3 \
  --train-data car_prediction/hour_train1.csv \
  --out data/forecast/latest.csv \
  --dry-run
```

- 学習データは当面 `car_prediction/hour_train1.csv` を使用する。
- 出力前に `predicted_car` と `predicted_people` を公開用フォーマットへ正規化する。

#### 予測精度改善のために追加すべきデータ

- TODO: `最新の実績駐車台数`
  - 学習データを継続更新する。最優先。
- TODO: `対象日の天気予報`
  - `highest`、`lowest`、`wind` に加えて、降水量、降雪、天気区分を候補にする。
- TODO: `直近需要のラグ特徴量`
  - 前週同曜日、直近7日平均、前年同日、前年同週を候補にする。
- TODO: `連休・学校休暇・繁忙期情報`
  - 3連休、春休み、夏休み、年末年始、紅葉期などを期間特徴量として扱う。
- TODO: `地域イベント・交通規制・駐車場供給情報`
  - 祭り、ライトアップ、通行止め、臨時駐車場、シャトル運行の有無を候補にする。
- 将来拡張: `駐車場別実績、時間帯別実績、宿泊予約や検索トレンド、道路交通データ`
  - 将来的なモデル改善候補として保持する。

予測精度改善で追加する説明変数は、予測時点で取得可能なデータだけを対象にする。対象日後にしか確定しない実績値を説明変数として使うとリークが発生し、本番運用時に再現できないため避ける。

#### 公開

- GitHub Pages 用の公開データは `data/forecast/latest.csv` 1 本に集約する。
- 公開 CSV の列は `date,cars,people` に固定する。
- `index.html` は Google Sheets 2 本読みをやめ、`./data/forecast/latest.csv` だけを読む構成へ移行する。
- 祝日 API は Phase 1 では据え置きにし、祝日取得の静的化は後続フェーズに回す。

### 3. Git / デプロイ運用

- `main` は本番固定とし、GitHub Pages の本番配信元を変更しない。
- 実装は `main` から切った専用ブランチで行う。
- preview は別 GitHub Pages URL を持つ別リポジトリで検証する。
- preview で検証完了後に `main` へ PR を作成し、merge で本番へ反映する。
- 本番で問題が出た場合は `main` 上で `revert` する。

### 4. 完成形の自動化フロー

#### どこから何を取ってくるか

完成形では、過去実績と未来のローカル要因を別々の private Google Sheets から取得する。車両実績は `actuals` 用のスプレッドシートを正本とし、自治体側または研究側が毎月 `date` と `car` を追記する。GitHub Actions 上の Python は service account を使ってこの Sheets を読み込み、過去日付ごとの実績車数を学習データの起点にする。

未来側は、別の private Google Sheets を「未来のローカル要因シート」として使い、`date` をキーにライトアップ、祭り、交通規制、臨時駐車場、シャトル運行、学校休暇など、人が判断しないと入れられない情報だけを管理する。曜日、祝日、週番号などの日付由来情報は Python 側で自動生成し、天気は API から取得する。最終的な公開物は Python が生成する [latest.csv](/Users/otsuka_haruto/Desktop/shirakawa-calendar/data/forecast/latest.csv) に集約し、GitHub Pages はこのファイルだけを参照する。

#### 未来の変数はどこに書くか

未来の変数は、すべてを Google Sheets に書くのではなく、人が判断すべきローカル情報だけを `date` キーで管理する。ここで扱うのは `lightup`、`higurashi`、`doburoku`、`alpen`、`kouyou`、`japanet`、`shogatsu`、`goldenweek`、`obon` に加え、交通規制、臨時駐車場、シャトル運行、学校休暇などの運用要素である。将来の予測に必要な説明変数のうち、地域事情を知らないと入れられない部分を Sheets に寄せ、その他は Python 側で機械的に補う。

曜日、祝日、週番号、天気予報値などの自動生成列は Python が毎回作る前提にし、Sheets には書き戻さない。こうしておくと、手編集の対象がローカル情報だけに限定され、誤編集や列崩れのリスクを減らせる。Sheets は「人が確認・更新する入力画面」、Python 側は「学習と予測に必要な完全な特徴量を組み立てる場所」と役割を分ける。

#### どこで Python を実行して予測するか

Python の実行場所は GitHub Actions に固定し、中心となる workflow は `run-monthly-forecast` の 1 本に寄せる。この workflow は毎月20日 09:00 JST に自動実行し、必要なときだけ `workflow_dispatch` で手動再実行できる形にする。学習用データは人が直接編集する CSV を維持するのではなく、毎回 Sheets と外部データから内部で組み立てる `processed` 学習データとして扱い、`Parquet` などの内部生成物として処理する。

`run-monthly-forecast` が行う処理順は固定する。まず `actuals` Sheets から実績車数を取得し、次に未来のローカル要因シートを取得する。その後、過去日付には historical weather を結合して内部の学習データを生成し、未来日付には forecast weather を結合して予測入力を作る。ここで日付由来の列、祝日、曜日、週番号なども補完する。特徴量が揃ったら LightGBM で学習と予測を実行し、`predicted_car` と当面 `predicted_car * 2.73` で算出する `predicted_people` を [latest.csv](/Users/otsuka_haruto/Desktop/shirakawa-calendar/data/forecast/latest.csv) の公開形式へ整形する。最後に GitHub Pages 側はこの出力だけを読む。

#### 最終的にどのように見える形になるか

完成後の見え方は単純で、自治体側は `actuals` Sheets に実績車数を追記し、必要に応じて未来のローカル要因シートを更新するだけになる。研究側は GitHub Actions と Python の保守を担い、月1回の定期実行または必要時の手動再実行で予測を作る。予測が完了すると [latest.csv](/Users/otsuka_haruto/Desktop/shirakawa-calendar/data/forecast/latest.csv) が更新され、GitHub Pages が自動で新しい混雑予測カレンダーを表示する。

開発中は preview 用 GitHub Pages で確認し、本番 `main` は切替の直前まで触らない。本番移行後も、直接 `main` を更新するのではなく、公開データ更新の PR を自動生成して確認後に merge する形を採れば、安全性を維持したまま月次更新を自動化できる。

#### 手作業をどこまで減らせるか

この構成にすると、日付列、曜日、祝日、週番号の生成、天気取得、学習データ整形、LightGBM による予測、公開 CSV 更新、GitHub Pages 反映までは自動化対象にできる。人が残しておくべき作業は、`actuals` Sheets への車数追記と、地域イベント、交通規制、臨時駐車場、シャトル運行などのローカル要因シートの確認・更新にほぼ限定される。

つまり、完全自動化を目指すのではなく、「自治体や研究側が現地事情だけを入力し、機械的に処理できる部分はすべて Python に寄せる」という分担にするのが現実的である。Phase 1 ではこの分担を成立させることを優先し、入力元を Sheets に揃えたうえで、それ以外の整形・予測・公開を自動化する。

## 段階移行案

### Phase 0: 調査・設計のみ

- 本ドキュメントを作成する。
- 本番コード、予測コード、公開設定には手を入れない。

### Phase 1: バッチ入口と repo 静的データ化

- `car_prediction/` 配下から再利用すべきソースを Git 管理対象へ整理する。
- `requirements.txt` もしくは `pyproject.toml` を追加し、依存関係を固定する。
- `actuals` Sheets と未来のローカル要因 Sheets を正本として定義し、列構成と権限管理を固定する。
- `scripts/run_monthly_forecast.py` を追加し、Google Sheets からの入力取得、historical / forecast weather の結合、前処理、予測、`data/forecast/latest.csv` 出力を `workflow_dispatch` で実行可能にする。
- `index.html` はまだ本番では切り替えず、preview 環境で `latest.csv` 読みを検証する。
- 学習データは Sheets を正本にし、Python が内部の `processed` 学習データを生成する運用へ切り替える。
- 天気データの取得方式を決め、手入力依存を減らしつつ future の自動特徴量生成に着手する。

### Phase 2: 定期実行と本番切替

- GitHub Actions に毎月20日 09:00 JST 実行の cron を設定する。
- preview 環境で月次生成から表示までを通しで確認する。
- 問題がなければ `main` に取り込み、本番 GitHub Pages のデータ参照先を repo 内静的ファイルへ切り替える。
- 本番切替後しばらくは手動再実行 `workflow_dispatch` を併用できる状態を残す。
- ラグ特徴量を追加し、直近需要の流れをモデルに反映する。
- 連休、学校休暇、繁忙期フラグを整理し、期間特徴量として投入する。

### Phase 3: 印刷物・周辺機能の自動化

- `fig.py` と `fig_l.py` の印刷物生成を headless 化する。
- `feature_importance.csv` と印刷物出力は Pages 公開物ではなく artifact として扱う。
- 必要であれば祝日データも静的化し、外部 API 依存を減らす。
- `predicted_people` の固定倍率換算を見直し、人数を直接予測する構成を検討する。
- 駐車場別または時間帯別モデリングを検討し、粒度の高い需要推定へ拡張する。
- 交通規制、駐車場供給制約、道路交通データの統合を検討する。

### 各フェーズの確認観点

- 2025-06 の既存サンプル入力から 30 日分の予測結果が再現できること。
- Google Sheets 入力の必須列欠落、対象日欠落、異常値で fail-fast できること。
- `index.html` が `latest.csv` だけで current month / next month を表示できること。
- preview で確認後に `main` へ反映し、必要なら即時 `revert` できること。

## 変更対象ファイル一覧

### 現行調査対象

- `car_prediction/main.py`
  - 予測処理の入口、CSV 出力、特徴量重要度出力が集中している。
- `car_prediction/inf.py`
  - 月次入力テンプレート生成と祝日・曜日派生列生成を行っている。
- `index.html`
  - Google Sheets 依存、GitHub Pages 側のデータ参照、current month / next month の扱いが入っている。
- `car_prediction/hour_train1.csv`
  - 学習データの実体であり、更新頻度と更新経路の整理が必要。
- `car_prediction/hour_test1_250608.csv`
  - 現状の月次手入力後ファイルの実体として、将来の入力契約設計に関わる。
- `car_prediction/2025_june_prediction.csv`
  - 現状の公開前出力の実体として、公開用データフォーマット設計に関わる。

### 将来追加・変更対象

- `docs/automation-plan.md`
  - 本計画書。
- `requirements.txt` または `pyproject.toml`
  - Python 依存関係の固定。
- `scripts/run_monthly_forecast.py`
  - 月次更新バッチの入口。
- `.github/workflows/monthly-forecast.yml`
  - 手動実行と定期実行の定義。
- `data/forecast/latest.csv`
  - GitHub Pages が参照する公開用静的データ。
- `index.html`
  - Google Sheets 参照から repo 内静的データ参照への切替。
- `.gitignore`
  - 一時生成物と Git 管理対象の整理。

## 想定リスク

### 1. 本番切替リスク

- `index.html` の参照先を切り替える際、公開 CSV の列名や値型が合わないと本番表示が崩れる。
- current month / next month の表示条件が新しい `latest.csv` と噛み合わない可能性がある。

### 2. 実行環境リスク

- GitHub Actions 上で `lightgbm` や `matplotlib` の実行環境調整が必要になる可能性がある。
- headless 環境では `plt.show()` を残したままでは動作しない。
- service account の権限設定が不十分だと、private Google Sheets を取得できずジョブが停止する。

### 3. 入力品質リスク

- Google Sheets 側の入力漏れや型揺れがジョブ失敗の主要因になる可能性がある。
- `actuals` Sheets とローカル要因 Sheets の日付範囲がずれると、学習や予測の対象日が欠落する。
- Sheets の誤編集や列名変更が起こると、自動処理全体が止まりやすい。
- 入力担当が不明なままだと、仕組みができても運用で止まる。

### 4. 学習データリスク

- `actuals` Sheets への追記が滞ると、月次更新だけ自動化してもモデル品質が徐々に劣化する。
- historical weather や過去イベント列の付与方式が曖昧なままだと、内部の `processed` 学習データの再現性が下がる。

### 5. Git 運用リスク

- `main` で直接作業すると本番へ未検証変更が流入する。
- preview 用 repo と本番 repo の更新手順が曖昧だと、切替時の差分確認が漏れる。

## 未確定事項

- `actuals` Sheets とローカル要因 Sheets の実運用担当者、および入力完了の判断タイミング。
- preview 用 GitHub Pages リポジトリ名と URL。
- `latest.csv` に含める公開期間を 2 か月にするか 3 か月にするかの最終判断。
- `predicted_car` を小数のまま保持するか、公開時点で整数化するかの最終仕様。
- historical weather と forecast weather をそれぞれどの API / データソースから取得するか。
- ローカル要因 Sheets に含める列定義をどこまで広げるか。
- 未来の入力対象期間を何か月先までにするか。
- 学校休暇、交通規制、臨時駐車場情報の一次ソースを何にするか。
- `predicted_people` を固定倍率のまま維持するか、将来は別モデルで直接予測するか。
- 印刷物自動化を Phase 3 でどこまで行うか。
- 祝日 API を将来も外部参照のまま維持するか、repo 内静的ファイルへ移すか。
- `car_prediction/` をそのまま Git 追跡するか、再編して `scripts/` や `src/` に移すか。
