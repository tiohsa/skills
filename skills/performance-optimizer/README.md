# Performance Optimizer スキル

ローカル開発環境での再現可能な計測に基づき、コード・SQL クエリ・N+1 問題・I/O・メモリ処理のボトルネックを最小差分で最適化するスキルです（変更前のユーザー承認を必須とします）。リモート／本番チューニングや一般的な振る舞い変更を伴うリファクタリングは対象外です。

## 概要

このディレクトリには、`performance-optimizer` スキル定義とローカル検証用スクリプトが含まれています。

- **[SKILL.md](SKILL.md)**: スキルの目的、前提条件、ローカル専用・`<REDACTED>` マスク・変更前承認必須・1 承認サイクル最大 1 試行などのルールと禁止事項、2 フェーズのワークフロー（計測・提案 → 承認後の適用・検証）、出力フォーマット、例、制限事項・トラブルシューティングを定義しています（英語）。
- **[scripts/compare_bench.py](scripts/compare_bench.py)**: ローカル環境専用の接続先チェック（`check`）および Before/After のベンチマーク比較（`compare`）を行う Python 3.9+ 標準ライブラリ製のスクリプトです。

## 主な適用場面

- **使う場面**:
  - 計算量（例: $O(N^2) \to O(N)$）やループ内の冗長処理・過剰なオブジェクト生成など、コードやメモリのボトルネックを改善するとき
  - SQL クエリの N+1 問題や、不要な `SELECT *`・フルテーブルスキャン・ソートを解消するとき
  - 並列化やキャッシュ導入などの I/O・実行制御を、ローカルベンチマークで効果検証しながら改善するとき
- **使わない場面**:
  - 本番・ステージング・共有リモート環境のチューニングや負荷計測
  - ボトルネック計測に基づかない一般的なリファクタリングや仕様変更

## 使い方

### プロンプト例

```text
src/report.py の集計処理が遅いため、ローカルで計測してボトルネックを特定し、最小差分の最適化案を提案してください。
```

```text
API エンドポイントの N+1 クエリをローカル環境で調査し、EXPLAIN ANALYZE の結果をもとに改善案を提示してください（適用前に確認したいです）。
```

```text
Optimize this query and loop locally without changing the output order. Measure before and after first, and ask for approval before editing.
```

### 利用手順

1. **対象とローカル検証条件を伝える**: 最適化したいファイル・処理、ローカルで実行可能なテスト／ベンチマークコマンド、およびローカル DB/API 接続先（該当する場合）を指定します。
2. **Phase 1 の提案を確認して承認する**: エージェントが提示するボトルネック原因・不変条件・最小差分案・ローカル検証計画を確認し、問題なければ「承認」「適用して」などと返答します（承認前にはファイル編集が行われません）。
3. **Phase 2 の検証結果を確認する**: 承認後に最小差分が適用され、既存テスト・境界テストの合否、Before/After の計測比較結果、および一時ファイルの削除確認結果が報告されます。

### 付属スクリプト（`scripts/compare_bench.py`）の実行例

Python 3.9+ の標準ライブラリのみで動作します。最初に `--help` を確認し、リポジトリルートからは `skills/performance-optimizer/scripts/compare_bench.py` のように指定します（スキルディレクトリ内なら `scripts/compare_bench.py`）。

```bash
# 0. オプションと終了コードを確認する（リポジトリルートからの実行例）
python3 skills/performance-optimizer/scripts/compare_bench.py --help

# 1. 接続先 URL や環境変数（DATABASE_URL 等）がローカル限定か検証する
python3 skills/performance-optimizer/scripts/compare_bench.py check --check-env --target-url http://127.0.0.1:8000

# 2. レイテンシ（小さいほど良い）の前後比較（JSON / CSV / 数値テキスト）
python3 skills/performance-optimizer/scripts/compare_bench.py compare before.json after.json --field duration_ms --unit ms

# 3. スループット（大きいほど良い）の前後比較を JSON で出力する
python3 skills/performance-optimizer/scripts/compare_bench.py compare before.csv after.csv --field rps --unit req/s --higher-is-better --format json
```

- **主な出力**: `compare` はサンプル数・P50・P95・平均・最小・最大・改善率（`before <= 0` のときは `N/A`）・退行判定を Markdown 表（`--format json` で JSON）で出力します。
- **機密情報の扱い**: `check` は認証情報・userinfo・クエリ文字列の秘密情報を `<REDACTED>` にマスクして表示します。
- **終了コード**: `0`（正常終了）、`1`（CLI 使用法エラー・入力ファイル不正・サンプル不足・非有限値等）、`2`（リモート／未検証／コンテナ名／Docker ブリッジ IP／Unix ソケット／未指定の接続先をブロック）。

## ワークフローと主なルール

1. **Phase 1（計測と提案・ファイル変更なし）**:
   - DB/API 接続を含む場合は `compare_bench.py check` 等で接続先がローカル専用であることを確認し、生の DSN や認証情報を出力せずスキーム／ホスト／ポートのみ確認します。
   - Phase 1 の DML（`INSERT`/`UPDATE`/`DELETE`）ではまず実行を伴わない通常の `EXPLAIN` を推奨します。`BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;` はユーザーがローカル PostgreSQL 系 DB と確認した場合に限り使用し、トリガー、`nextval()` シーケンスの進行、非トランザクション副作用、SQL 方言差（MySQL/SQLite 等）に注意してください。
   - 最適化前後で変えてはいけない不変条件を整理し、承認前フォーマットで提案を提示して**ユーザーの明示的な承認が得られるまでファイルを編集せず待機します**。
2. **Phase 2（承認後の適用とローカル検証）**:
   - 既存のローカルテストが通ることを確認し（すでに失敗している場合は停止して報告）、必要なら `<before>` を計測します。**Step 4.2 の実測で静的仮説が反証された場合は、ファイルを変更せず停止して Phase 1 へ戻り再提案します**。
   - 1 承認サイクルにつき**最大 1 回**の最小差分のみを適用し、検証後の一時ベンチマークファイル削除を確認したうえで、テスト結果と `compare_bench.py compare` の結果を報告します。
   - テスト失敗や P50/P95 の悪化（レイテンシは `after > before`、`--higher-is-better` では `after < before`）が起きた場合は、独断で追加修正せず Step 4.3 の差分を即座にロールバックして報告します。

- **主な禁止事項**: 本番・ステージング・共有環境への接続（読み取り専用や `EXPLAIN` を含む）、承認前のファイル変更、計測根拠のない最適化、計測ツールの自動インストール、認証情報・PII の生出力（`<REDACTED>` でマスク必須）は厳禁です。

## 前提条件・制限事項

- 対象コードとローカルテストへの読み書きアクセス、ローカル限定の DB/API 接続先（`localhost`、`*.localhost`、`127.0.0.0/8`、`::1`、`:memory:`、ローカル `sqlite:`/`file:` 等）、および `scripts/compare_bench.py` 実行用の Python 3.9+ が必要です。
- コンテナ名、Docker ブリッジ IP、非ループバック IP、Unix ソケット、未指定ターゲットは `compare_bench.py` の安全チェックによりブロックされます（終了コード `2`）。
- 出力言語はユーザーの入力言語に合わせます。
