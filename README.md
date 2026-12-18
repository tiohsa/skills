# skills

ソフトウェア開発・アーキテクチャ設計・仕様策定・デバッグ・テスト・コードレビュー・ドキュメント作成向けの再利用可能な AI エージェントスキル集です（`plugin.json` 管理、**v3.0.0** / 全 16 スキル）。

Open Agent Skills 仕様に準拠しており、OpenAI Codex、Anthropic Claude、Google Antigravity / Gemini CLI、GitHub Copilot などの環境で共通して利用できます。

## ディレクトリ構成

```text
.
├── plugin.json                 # プラグインメタデータ（名称・バージョン・リポジトリ情報）
├── README.md                   # リポジトリ全体の概要・スキル一覧（本書）
├── AGENTS.md                   # このリポジトリの編集規約・検証手順・保護境界
└── skills/
    └── <skill-name>/           # 各スキルの独立ディレクトリ（kebab-case）
        ├── SKILL.md            # スキル本体（必須、英語・YAML フロントマター + 手順）
        ├── README.md           # 人間向けの日本語概要・使い方
        ├── references/         # 詳細チェックリスト・テンプレート・補足資料（任意）
        ├── assets/             # 静的テンプレートや設定雛形（任意）
        └── scripts/            # 決定的な検証・補助スクリプト（任意）
```

## スキル一覧

### アーキテクチャ・リポジトリ整備

| スキル | 概要 | 定義 |
| :--- | :--- | :--- |
| [agent-first-architecture](skills/agent-first-architecture/README.md) | Clean Architecture 境界・静的解析・任意 `ast-grep`・分割ルール・単一検証コマンドを整備 | [SKILL.md](skills/agent-first-architecture/SKILL.md) |
| [agents-md-writer](skills/agents-md-writer/README.md) | ツール非依存な `AGENTS.md` を新規作成・監査・統合 | [SKILL.md](skills/agents-md-writer/SKILL.md) |
| [speckit-constitution-sync](skills/speckit-constitution-sync/README.md) | Spec Kit の `constitution.md` を `AGENTS.md` への薄い参照ポインタとして生成・監査 | [SKILL.md](skills/speckit-constitution-sync/SKILL.md) |
| [research-project](skills/research-project/README.md) | 未知のコードベースを調査し、`docs/` 配下にオンボーディング・構成資料を作成 | [SKILL.md](skills/research-project/SKILL.md) |

### 仕様策定・実装・品質改善

| スキル | 概要 | 定義 |
| :--- | :--- | :--- |
| [spec-author](skills/spec-author/README.md) | 実装前に、受け入れ基準付きの bounded な `SPEC.md` を作成 | [SKILL.md](skills/spec-author/SKILL.md) |
| [implementation-decision-log](skills/implementation-decision-log/README.md) | 仕様・計画に沿った実装中の判断・妥協・仕様逸脱を Markdown で記録 | [SKILL.md](skills/implementation-decision-log/SKILL.md) |
| [karpathy-guidelines](skills/karpathy-guidelines/README.md) | 勝手な推測や過剰実装を抑え、最小限の差分で検証付きに実装・レビュー | [SKILL.md](skills/karpathy-guidelines/SKILL.md) |
| [clean-code](skills/clean-code/README.md) | 命名・関数分割・条件分岐・エラー処理をクリーンコード原則で実装・セルフレビュー | [SKILL.md](skills/clean-code/SKILL.md) |
| [refactoring](skills/refactoring/README.md) | 外部挙動を変えずにコードスメル除去・段階的リファクタリングを実施 | [SKILL.md](skills/refactoring/SKILL.md) |
| [test-driven-development](skills/test-driven-development/README.md) | Red-Green-Refactor サイクルとユニットテスト・モック設計をガイド | [SKILL.md](skills/test-driven-development/SKILL.md) |
| [performance-optimizer](skills/performance-optimizer/README.md) | ローカル実測に基づきボトルネック・SQL・N+1 を最小差分で最適化（編集前承認制） | [SKILL.md](skills/performance-optimizer/SKILL.md) |

### レビュー・デバッグ・調査

| スキル | 概要 | 定義 |
| :--- | :--- | :--- |
| [code-review-gate](skills/code-review-gate/README.md) | PR や `git diff` に対して受入条件を検証し、マージゲート判定を実施 | [SKILL.md](skills/code-review-gate/SKILL.md) |
| [bug-investigator](skills/bug-investigator/README.md) | Read-Only で事実収集・切り分けを行い、根本原因特定または確率付き仮説を報告 | [SKILL.md](skills/bug-investigator/SKILL.md) |
| [error-analysis](skills/error-analysis/README.md) | エラー・スタックトレースを解釈し、5 Whys 等の根本原因分析（RCA）を実施 | [SKILL.md](skills/error-analysis/SKILL.md) |

### スキル作成・ドキュメント支援

| スキル | 概要 | 定義 |
| :--- | :--- | :--- |
| [skill-author](skills/skill-author/README.md) | ポータブルな `SKILL.md` スキルの新規作成・プロンプト変換・品質監査を実施 | [SKILL.md](skills/skill-author/SKILL.md) |
| [m365-copilot-pptx-builder](skills/m365-copilot-pptx-builder/README.md) | Microsoft 365 Copilot 向けの PowerPoint テンプレート設計・構成案・プロンプトを生成 | [SKILL.md](skills/m365-copilot-pptx-builder/SKILL.md) |

## 使い方・配置方法

利用したいスキルのディレクトリ（`skills/<skill-name>/`）を、プロジェクトまたはユーザー環境のスキル配置先へコピーして利用します。

- **リポジトリ単位（チーム共有）**: `.agents/skills/<skill-name>/`
- **ユーザー単位（個人共通）**: `~/.agents/skills/<skill-name>/`

また、`plugin.json` を通じてプラグイン全体（`skills` v3.0.0）としても管理されています。各スキルの具体的なプロンプト例や入出力仕様は、上記一覧の個別 `README.md` を参照してください。

## スキルの追加・編集と検証

このリポジトリでスキルを追加・更新する際は、[AGENTS.md](AGENTS.md) の規約および [skills/skill-author/SKILL.md](skills/skill-author/SKILL.md) の設計基準に従ってください。

ローカル環境に `skillevaluator` が導入されている場合は、変更したスキルに対して静的検証を実行できます。

```bash
.venv/bin/skillevaluator tier1 skills/<skill-name>
# または PATH 上のコマンドを利用する場合
skillevaluator tier1 skills/<skill-name>
```

ツール未導入時やドキュメント更新時は、以下を手動で確認してください。

- YAML フロントマター（`name`・`description`）とディレクトリ名の一致
- `SKILL.md` 本体の 500 行未満制限
- `references/`・`assets/`・`README.md` への相対リンク切れや孤立ファイルの有無
- 既存スキルとのトリガー重複、およびローカル絶対パス・機密情報の混入がないこと
