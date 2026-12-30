# AGENTS.md

再利用可能な AI エージェントスキル集（`plugin.json` 管理、`skills` v3.4.1）の作業指示。本ファイルは 100 行未満に保ち、詳細ルールは `agents/rules/` に分離する。

## プロジェクト概要と構成
- **モード**: Brownfield Ratchet（既存構成を保持し、変更箇所中心に段階的強化）。
- **目的**: Markdown・テンプレート資産・必要最小限の補助スクリプトで構成（ビルド対象なし）。
- **ディレクトリ構成**:
  - `plugin.json`: プラグインのメタデータ（名称・バージョン・リポジトリ情報）。
  - `README.md`: リポジトリ全体の概要・スキル一覧・使い方（日本語）。
  - `skills/<skill-name>/`: 各スキル（kebab-case）。`SKILL.md`（必須）、`README.md`（任意・日本語）、`references/`、`assets/`、`scripts/`（必要な場合のみ。例: `skills/performance-optimizer/scripts/compare_bench.py`）。
  - `skills/*-reports/`: 評価ツール生成レポート（手動編集しない）。
  - `.sb-run/`: 実行時の受け渡し用一時出力（`.gitignore` 管理、コミット禁止）。

## アクティブルール（`agents/rules/`、ローカル管理外）
- `agents/rules/clean-code.md` — 補助スクリプト（`skills/*/scripts/`、`scripts/`）の作成・修正・リファクタリング時。
- `agents/rules/testing-anti-patterns.md` — テストの作成・修正時（0件実行・`.skip`/`xfail`/`.only` 禁止）。
- `agents/rules/logging-and-secrets.md` — ログ・標準出力/エラー出力・外部 I/O・機密情報/PII 扱い時。

## スキル作成・編集規約
- スキルの新規作成・監査は `skills/skill-author/SKILL.md` の基準に従う。
- **命名・フロントマター**: ディレクトリ名と `name` を一致（小文字英数字とハイフンのみ、64文字以内）。`name`・`description` を先頭に置き、三人称で発動条件（先頭57文字以内に `Use when ...`）と非発動境界（`Do not use for ...`）を明記（50〜150文字推奨）。
- **段階的開示**: `SKILL.md` 本体は 500 行未満。長い仕様・テンプレートは `references/`・`assets/` へ分離し（100行超の `references/` は目次必須）、`SKILL.md` から相対リンクで1階層直接参照する。
- **言語・パス・ツール非依存**: `SKILL.md` と `references/` は原則英語、`README.md` は日本語。パス区切りは `/` のみ、環境依存のローカルパスや特定エージェント独自機能への依存を埋め込まない。
- **抑制コメント禁止**: ファイル単位の抑制（`eslint-disable`、`@ts-ignore`、`# noqa`、`# ruff: noqa` 等）は禁止。外部SDK境界等での行単位抑制は理由コメント必須。

## 標準開発・検証ワークフロー

| スキル | 役割 | セッション境界 |
| --- | --- | --- |
| `sb-setup` | リポジトリ構成・ガードレール整備 | 承認・コミット後にセッション分割 |
| `sb-spec` | タスク仕様のドラフト・凍結 | 実装前に人間承認ゲートで分割 |
| `sb-tdd` | Red-Green-Refactor 実装・単体テスト | `sb-e2e` へ継続可 |
| `sb-e2e` | 隔離ローカル/Docker E2E 検証 | レビュー前に新規セッションへ分割 |
| `sb-review-gate` | 差分根拠のレビュー・マージ判定 | 新規コンテキスト（推論非共有・別モデル推奨） |

- **単一検証コマンド**:
  ```bash
  bash scripts/verify.sh            # 構造検証 + 変更スキルの skillevaluator + ruff ratchet + Control Plane 検査
  bash scripts/verify.sh --all      # 全スキル・全 Python ファイルを検証
  ```
- **個別検証（`.venv/bin/skillevaluator` または `PATH` 上）**: `tier1 skills/<skill-name>`、`quality-check`、`security-scan`、`pii-scan`、`harness-check`。
- ツール未導入時は手動でフロントマター・500行制限・相対リンク切れ・既存スキルとのトリガー重複を確認する。

## 作業方針（基本行動原則）
- **実装前に考える**: 仮定を明示し、曖昧さや複数解釈がある場合は推測せず確認する。より単純な方法があれば提案する。
- **シンプルさ優先**: 依頼外の機能・抽象化・不要な設定を追加しない。
- **最小限の差分**: 依頼に関係する箇所のみ変更し、無関係なスキルや既存文言を勝手に書き換えない。
- **目標駆動と検証**: 成功条件と検証基準を明確にし、`bash scripts/verify.sh` を通してから完了とする。2〜3回の修正で解消しない失敗・仕様曖昧性・公開契約変更は人間へエスカレーションする。

## 継続的強化・保護ファイル・安全境界
- **Three-Strike Rule**: レビュー指摘や検証失敗が 3 回以上再発したら、静的チェックやスクリプト（`scripts/`）へ昇格する。
- **手動編集しない**: `skills/*-reports/` 配下の生成レポート（`skillevaluator-tier1.html` / `.json` 等）。
- **Control Plane 保護**: `AGENTS.md`、`agents/rules/`、`.agents/hooks.json`、`.githooks/`、`scripts/check-*.mjs` 等は、明示的な人間承認（コミット時は `GUARDRAIL_ALLOW_CHANGE=1`）なしで弱体化・改変しない（`scripts/check-guardrail-diff.mjs` で検査）。
- **リモート／本番・機密の禁止**: リモート・ステージング・本番環境や DB への接続・デプロイ・変更を行わない。API キー・トークン・PII・端末固有の絶対パスをコミットしない。
- **実行前に確認する操作**: 既存スキルの削除・リネーム、`plugin.json` のバージョン・メタデータ変更、破壊的ファイル/Git 操作、評価レポートや `.gitignore` 対象外の一時生成物のコミット。

## PR・レビュー観点
- 既存スキル（`skills/*/SKILL.md`）とのトリガー条件・責務の重複がないか
- ツール固有の前提やローカルパス・機密情報が混入していないか
- `SKILL.md` と `README.md`・`references/` の内容・リンクに不整合がないか
