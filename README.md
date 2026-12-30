# skills

ソフトウェア開発・アーキテクチャ設計・仕様策定・デバッグ・テスト・コードレビュー・ドキュメント作成向けの再利用可能な AI エージェントスキル集です（`plugin.json` 管理、**v3.4.0** / 全 12 スキル）。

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
| [agents-md-writer](skills/agents-md-writer/README.md) | ツール非依存な `AGENTS.md` を新規作成・監査・統合 | [SKILL.md](skills/agents-md-writer/SKILL.md) |
| [speckit-constitution-sync](skills/speckit-constitution-sync/README.md) | Spec Kit の `constitution.md` を `AGENTS.md` への薄い参照ポインタとして生成・監査 | [SKILL.md](skills/speckit-constitution-sync/SKILL.md) |
| [research-project](skills/research-project/README.md) | 未知のコードベースを調査し、`docs/` 配下にオンボーディング・構成資料を作成 | [SKILL.md](skills/research-project/SKILL.md) |

### 実装・テスト・品質改善

| スキル | 概要 | 定義 |
| :--- | :--- | :--- |
| [implementation-decision-log](skills/implementation-decision-log/README.md) | 仕様・計画に沿った実装中の判断・妥協・仕様逸脱を Markdown で記録 | [SKILL.md](skills/implementation-decision-log/SKILL.md) |
| [prototype-coding](skills/prototype-coding/README.md) | 目的別 4 モード（UI モック・技術スパイク・業務フロー検証・最小垂直スライス）でプロトタイプを最短実装 | [SKILL.md](skills/prototype-coding/SKILL.md) |
| [clean-code](skills/clean-code/README.md) | クリーンコード原則での新規実装・機能変更と、変更前の Read-Only セルフレビューを実施 | [SKILL.md](skills/clean-code/SKILL.md) |
| [refactoring](skills/refactoring/README.md) | 既存・レガシーコードの外部挙動を変えずにコードスメル除去・段階的リファクタリングを実施 | [SKILL.md](skills/refactoring/SKILL.md) |
| [wslc-local-e2e](skills/wslc-local-e2e/README.md) | Windows PowerShell から `wslc.exe` でローカル開発コンテナおよび E2E テスト環境を構築・実行・デバッグ | [SKILL.md](skills/wslc-local-e2e/SKILL.md) |
| [performance-optimizer](skills/performance-optimizer/README.md) | ローカル実測に基づきボトルネック・SQL・N+1 を最小差分で最適化（編集前承認制） | [SKILL.md](skills/performance-optimizer/SKILL.md) |

### レビュー・デバッグ・調査

| スキル | 概要 | 定義 |
| :--- | :--- | :--- |
| [bug-investigator](skills/bug-investigator/README.md) | Read-Only で事実収集・切り分けを行い、根本原因特定または確率付き仮説を報告 | [SKILL.md](skills/bug-investigator/SKILL.md) |
| [error-analysis](skills/error-analysis/README.md) | 障害・エラーのポストモーテム根本原因分析（5 Whys・特性要因図・氷山モデル）と再発防止策を整理 | [SKILL.md](skills/error-analysis/SKILL.md) |

### スキル作成・ドキュメント支援

| スキル | 概要 | 定義 |
| :--- | :--- | :--- |
| [skill-author](skills/skill-author/README.md) | ポータブルな `SKILL.md` スキルの新規作成・プロンプト変換・品質監査を実施 | [SKILL.md](skills/skill-author/SKILL.md) |

## 使い方・配置方法

利用したいスキルのディレクトリ（`skills/<skill-name>/`）を、プロジェクトまたはユーザー環境のスキル配置先へコピーして利用します。

- **リポジトリ単位（チーム共有）**: `.agents/skills/<skill-name>/`
- **ユーザー単位（個人共通）**: `~/.agents/skills/<skill-name>/`

また、`plugin.json` を通じてプラグイン全体（`skills` v3.4.0）としても管理されています。各スキルの具体的なプロンプト例や入出力仕様は、上記一覧の個別 `README.md` を参照してください。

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
