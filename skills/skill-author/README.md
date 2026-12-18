# Skill Author スキル

Open Agent Skills 仕様に準拠し、複数の LLM 環境（OpenAI Codex、Anthropic Claude、Google Antigravity / Gemini CLI、GitHub Copilot 等）でポータブルに動作する `SKILL.md` スキルを新規作成・プロンプト変換・監査するためのスキルです。

## 概要

このディレクトリには、AI コーディングエージェント向けの `skill-author` スキル定義と、品質チェックリスト・テンプレート例が含まれています。

- **[SKILL.md](SKILL.md)**: スキル設計・作成・監査のコア原則、Mode A（新規作成・変換）/ Mode B（監査・改善）のワークフロー、Progressive Disclosure ルール、セキュリティ境界、トラブルシューティングを定義しています（英語）。
- **[references/best-practices-checklist.md](references/best-practices-checklist.md)**: フロントマター・発見性、コンテキスト効率、ワークフロー正確性、セキュリティ・ガードレール、ポータビリティの詳細チェックリストをまとめています（英語）。
- **[references/skill-template-examples.md](references/skill-template-examples.md)**: 最小 `SKILL.md` スケルトン、本番品質の Golden Example、フロントマター・構成・ガードレールの Good / Bad 比較を収録しています（英語）。

## 主な適用場面

- **Mode A（新規作成・変換）**: ゼロから新しいエージェントスキルを設計したいとき、または既存のプロンプト・運用手順を再利用可能なスキルへ変換したいとき
- **Mode B（監査・改善）**: 既存の `SKILL.md` やスキルディレクトリを、発見性・コンテキスト効率・安全性・ポータビリティの観点でレビュー・改善したいとき
- **使わない場面**: スキル化を伴わない単発プロンプトの相談や、一般的な `README.md` の編集のみ

## 使い方

### プロンプト例

- **Mode A（新規作成・変換）**:
  - 「PR の差分からリリースノートを作成する既存プロンプトを、`skill-author` を使って再利用可能なスキルに変換して」
  - `"Use skill-author to design a portable skill for validating database migrations."`
- **Mode B（監査・改善）**:
  - 「`skills/my-skill/SKILL.md` を `skill-author` の基準で監査し、優先度付きの改善点を報告して」
  - `"Audit this SKILL.md against best practices and suggest minimal targeted fixes."`

### 出力構成

- **Mode A の出力**:
  1. ディレクトリ構成ツリー（`SKILL.md` および必要な `references/`・`assets/`・`scripts/`）
  2. 各ファイルの完全な内容（デフォルトではチャット出力のみ）
  3. 準拠サマリー（フロントマター制約、行数、1 階層リンク、パス可搬性、セキュリティ境界）
  4. 評価シナリオ（正常系・情報不足/境界系・非トリガー系の最低 3 件）
- **Mode B の出力**:
  1. 5 観点（発見性、コンテキスト効率、ワークフロー正確性、セキュリティ、汎用性/可搬性）の総合評価テーブル
  2. 維持すべき良い点（Strengths）
  3. 優先度付き指摘事項（High / Medium / Low：箇所・リスク・修正案）
  4. 確認後の差分修正または改訂版の提案

## 設計原則・ガードレール

- **単一責務（Scope Gate）**: 1 スキル 1 責務を原則とし、独立した複数ワークフローが混在する場合は分割を提案します。
- **Progressive Disclosure**: `SKILL.md` 本体は 500 行未満に保ち、詳細なチェックリスト・テンプレート・静的資産は `references/`・`assets/`・`scripts/` へ分離して 1 階層で直接リンクします。
- **発見性の最適化**: `description` は 50〜150 文字（推奨・上限 200 文字目安）で先頭 57〜60 文字以内に `Use when ...` を配置し、`Do not use for ...` で誤発動を防ぎます。
- **Read-Only デフォルト**: 明示的なファイル作成・保存指示がない限り、チャット上での出力に留め、ワークスペースを無断で書き換えません。
- **安全性とポータビリティ**: 未導入ツールの無断インストール禁止、エージェント固有の内部設定ディレクトリへの参照禁止（`.agents/skills/<skill-name>/` 等の中立パスを使用）、パス区切り `/` の統一、`<REDACTED>` による機密情報保護を徹底します。

## 前提条件・制限事項

- **前提条件**: 作成・変換対象となるワークフローやプロンプト、または監査対象の `SKILL.md` が必要です（重複チェックを行う場合は既存スキルへの読み取りアクセスを使用します）。
- **制限事項**: 静的な設計・監査ガイドであり、LLM によるライブ評価実行自体は行いません。単一責務に反する複合ワークフロー要求は Scope Gate で分割を提案します。
