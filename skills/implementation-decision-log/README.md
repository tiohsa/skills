# Implementation Decision Log スキル

仕様書・設計書・計画書に基づいて実装を行う際に、ドキュメントに明記されていなかった実装時の判断・解釈・妥協・仕様逸脱を Markdown 形式で記録するためのスキルです。

## 概要

このディレクトリには、AIコーディングエージェント向けの `implementation-decision-log` スキル定義と、意思決定ログ用のテンプレートが含まれています。

- **[SKILL.md](SKILL.md)**: スキルの適用判定（Activation Check）、コアルール、ワークフロー、判断エントリの記録基準、仕様逸脱の扱い、品質基準、トラブルシューティング・制限事項を定義しています（英語）。
- **[references/decision-log-template.md](references/decision-log-template.md)**: 実装判断ログの標準 Markdown テンプレート（メタデータ、依頼と参照元の要約、判断一覧、変更・逸脱、妥協点と残課題、検証と制約、結果）を定義しています（日本語）。

## 主な適用場面

- 仕様書や計画書に沿って実装しつつ、実装中に発生した設計判断や仕様ギャップをレビュー可能な形で残したいとき
- 「参照元に書かれていたこと」と「実装時に補った・変更したこと」の差分を明確にしたいとき
- ※ 実装前の事前計画書や単なる変更履歴（Changelog）の作成には使用しません。

## 使い方

### プロンプト例

参照元となる仕様書や設計書、Issue などを指定して実装と記録を依頼します。

- 「`docs/spec.md` の仕様書に沿って実装を進めてください。実装中に判断した内容や仕様との差分は `implementation-decision-log` を使って記録してください。」
- 「この Issue の設計方針に従って実装し、仕様の曖昧な箇所や妥協点を意思決定ログに残してください。」
- `"Implement this feature against docs/spec.md and record runtime decisions with implementation-decision-log."`

### 入力と出力

1. **入力**: 実装の基準となる仕様書・設計書・Issue・計画書（またはプロンプト上の明示的要件）。
2. **出力**: `{project_root}/docs/implementation-decisions/YYYY-MM-DD-short-task-slug.md` に作成・更新される Markdown 形式の意思決定ログ（テンプレート: [references/decision-log-template.md](references/decision-log-template.md)）、および完了時のログ保存先と主な判断のサマリー報告（既存のローカル規約パスがある場合はそちらを優先します）。

## ワークフロー

1. **対象特定**: プロジェクトルートと参照元ドキュメント（仕様書・設計書・Issue・計画書・プロンプト等）を特定します。
2. **ログ作成**: 実装編集を始める前に `{project_root}/docs/implementation-decisions/YYYY-MM-DD-short-task-slug.md`（既存のローカル規約があればそれに従う）を [references/decision-log-template.md](references/decision-log-template.md) から作成します。
3. **随時記録**: 仕様ギャップの補完、実装方式の選択、曖昧な記述の解釈、スコープ調整、技術制約への対応などの判断が発生するたびに、根拠・代替案・影響・可逆性・ユーザー確認の要否を追記します。
4. **完了前スイープ**: 最終コードと参照元を比較し、未記録の判断・逸脱・検証上の制約を補完してステータスを更新したうえで、ログの保存先と主な判断をユーザーへ報告します。

## 前提条件・制限事項

- **前提条件**: 実装の基準となる仕様書・要件定義書・設計書・Issue・計画書（またはプロンプト上の明示的要件）があり、対象リポジトリへ Markdown ログを作成・更新できること。
- **制限事項**: 実装と参照元を比較せずに未記録の判断を自動検出することはできません。また、デフォルトの保存先（`{project_root}/docs/implementation-decisions/`）が `.gitignore` で除外されている場合はローカルのみに残るため、追跡されている規約パスの有無を確認し、制約があればユーザーへ報告します。
