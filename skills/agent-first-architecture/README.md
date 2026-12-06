# Agent-First Architecture Skill (`agent-first-architecture`)

AIコーディングエージェントが安全に実装・検証できるリポジトリ基盤（**ディレクトリ境界・静的解析ガードレール・テスト品質Lint・分割LLMルール・単一検証コマンド**）を、新規・既存プロジェクトの双方に構築するための Agent Skill です。

---

## 1. 特徴

1. **既存環境・導入済みツールの最優先活用（Discovery-First）**
   * `package.json` / `Gemfile` / `pyproject.toml` / `Cargo.toml` / `*.csproj` などを最初にスキャンし、既に導入されている Linter・型チェッカー・テストランナー・タスクランナーを再利用します。
   * 依存境界チェックやテスト品質Lint、E2E ランナーが未導入の場合のみ、最小構成の標準ツールを提案します（明示的な承認なしにパッケージをインストールしません）。
2. **新規（Greenfield Standard / Lite）と既存（Brownfield）の両対応**
   * **新規プロジェクト（Standard）:** 複数の境界コンテキストやアダプタを持つ案件向けに、4層 Clean Architecture（`infrastructure -> adapters -> application -> domain`、`->` は依存可能方向）と依存方向ガードレールを構築します。
   * **新規プロジェクト（Lite）:** 単一コンテキスト・CLI・シンプルなCRUD向けに、`entry-points -> features/<feature-id> -> core` による機能分割と `*/internal/*` 遮断ルールを構築します。
   * **既存プロジェクト（Brownfield）:** フレームワーク標準構成（Rails `app/`、Next.js `src/app/` 等）を維持したまま、ベースライン固定（Ratchet Mode）で新規機能から段階的に境界を強制します。
3. **テストアンチパターン対策の適正分離（静的Lint ＋ レビュー）と抑制禁止**
   * 標準Linterで検出可能な項目（`*/internal/*` への直接インポート禁止、空アサーション禁止、アサーション数/テスト長の上限等）を静的Lintでブロック/警告します（エコシステムごとの対応差は明示します）。
   * ファイル単位の抑制ディレクティブ（`eslint-disable`、`@ts-ignore`、`# noqa` 等）を全面禁止し、外部SDK連携や生成ファイルに限り正当化コメント付きのルール単位インライン抑制を許容します。
   * 意味的な妥当性や境界値・異常系の網羅（ハッピーパス偏重の防止）は、`SPEC.md`（任意）または Issue/PR の受入条件とのトレーサビリティ＋コードレビューで担保します。
4. **不要な定型ファイルの削減とネイティブ機能優先**
   * 並列DBテスト分離はフレームワーク標準のトランザクションロールバックやワーカー分離を優先し、`assets/templates/test-support.ts.tmpl` は非トランザクション環境向けのフォールバックとします。
   * 検証コマンドは既存のタスクランナー（`npm run verify` / `make verify` 等）を既定とし、`verification/feature-map.json` と `verify-cli.mjs` は E2E/ブラウザ検証を行う場合の条件付きオプションとします。

---

## 2. ディレクトリ構成

- **[SKILL.md](SKILL.md)**: スキル本体（v2.5.1）。Step 1 Gate を含む5ステップの手順、前提条件、Non-Goals、制限事項を定義しています。
- **[references/blueprints-and-toolchains.md](references/blueprints-and-toolchains.md)**: Standard / Lite / Brownfield のディレクトリ設計図、エコシステム別のツール・Lint 対応表、テンプレート一覧をまとめています。
- **テンプレート群（`assets/templates/`）**:
  - [AGENTS.md.tmpl](assets/templates/AGENTS.md.tmpl): リポジトリ入口テンプレート（100行未満・ルール索引・検証コマンド・三振ルール）
  - [rule-template.md](assets/templates/rule-template.md): スキル側ルール作成雛形（必要時のみ参照）
  - [testing-rules.md](assets/templates/testing-rules.md): テストアンチパターン防止ルール雛形（`agents/rules/testing-anti-patterns.md` 用）
  - [database-rules.md](assets/templates/database-rules.md): DBマイグレーション・ロック安全・制約境界ルール雛形（DB利用時）
  - [logging-and-secrets-rules.md](assets/templates/logging-and-secrets-rules.md): 構造化ログ・シークレット保護ルール雛形
  - [test-support.ts.tmpl](assets/templates/test-support.ts.tmpl): 並列テスト分離フォールバック雛形（`tests/support/` 用）
  - [feature-map.json](assets/templates/feature-map.json): 条件付き（E2E用）機能・セレクタ・性能予算台帳雛形
  - [verify-cli.mjs](assets/templates/verify-cli.mjs): 条件付き（E2E用）JSONレポート出力ランナー雛形（`--help` / タイムアウト対応）

```text
skills/agent-first-architecture/
├── SKILL.md                             # スキル本体（v2.5.1）
├── README.md                            # 本ドキュメント
├── references/
│   └── blueprints-and-toolchains.md     # 設計図・ツールチェーン対応表・テンプレート解説
└── assets/
    └── templates/                       # オンデマンド展開用テンプレート群
        ├── AGENTS.md.tmpl               # リポジトリ入口テンプレート（<100行）
        ├── rule-template.md             # スキル側ルール作成雛形
        ├── testing-rules.md             # テストアンチパターン防止ルール雛形
        ├── database-rules.md            # DBマイグレーション・制約境界ルール雛形
        ├── logging-and-secrets-rules.md # 構造化ログ・シークレット保護ルール雛形
        ├── test-support.ts.tmpl         # 並列テスト分離フォールバック雛形
        ├── feature-map.json             # 条件付き（E2E用）機能・性能予算台帳雛形
        └── verify-cli.mjs               # 条件付き（E2E用）JSONレポート出力ランナー雛形
```

---

## 3. インストール方法（`gh skill`）

このスキルを含むリポジトリを GitHub にプッシュしたうえで、`gh skill` コマンドでローカル環境へインストールします。

```bash
# 認識されるスキルの確認（プレビュー）
gh skill preview tiohsa/skills

# 個人環境へのインストール
gh skill install tiohsa/skills agent-first-architecture
```

---

## 4. 使い方（プロンプト例）

### パターンA：既存リポジトリの調査と自動セットアップ（おまかせ）
> `agent-first-architecture` スキルを使って、このリポジトリの既存ツールや構成を調査し、必要なフォルダ境界ルール・静的解析設定・`AGENTS.md`・検証コマンドを作成してください。

### パターンB：新規プロジェクトを Clean Architecture で構築
> `agent-first-architecture` を使って、新規の TypeScript + React + Hono プロジェクト向けに Clean Architecture 構成のディレクトリ、Linter/依存境界/テスト品質ルール、`AGENTS.md`、E2E用 `verification/` 一式を生成してください。

### パターンC：利用ツールを明示して生成
> `agent-first-architecture` を使い、Python + FastAPI プロジェクト向けに Ruff + import-linter + Pytest を使ったガードレールと検証基盤を作成してください。

### 実行時の流れ（入力と出力）
1. **リポジトリ調査と Gate 確認**: プロンプトを実行すると、エージェントがマニフェスト（`package.json` や `pyproject.toml` 等）を調査し、`Discovery Summary (Step 1 Gate)`（選定モード、再利用ツール、追加提案とインストールコマンド、生成予定ファイル）を提示して承認を待ちます。
2. **承認と基盤生成**: モードやパッケージインストールの可否を承認すると、ディレクトリ境界・静的解析設定・`AGENTS.md`・`agents/rules/`・単一検証コマンドが生成されます。
3. **カナリア確認と検証**: 意図的な境界違反が Linter で検知されることを確認（カナリアチェック）したうえで、生成された単一検証コマンドが通る状態で完了します。E2E 用ハーネスを有効にした場合は以下で設定を確認できます。

```bash
node verification/verify-cli.mjs --help
```

---

## 5. 推奨開発ワークフロー（他スキルとの連携）

1. **基盤構築（初回のみ）:** 本スキル（`agent-first-architecture`）でリポジトリを調査し、`Step 1 Gate`（Discovery Summary）でモード・ツール選定・インストール実行可否をユーザー確認のうえ確定してから、境界・Linter・ルール群・改ざん対策（PR環境は `CODEOWNERS` + CI 差分チェック、ソロ環境はエージェントハーネスの write-`deny` ルール）・検証コマンドを整備し、意図的な違反が検知されるカナリア確認を行います。
2. **受入条件の確認（タスクごと・任意連携）:** 必要に応じて `spec-author` 等で `SPEC.md`（または Issue/PR の受入条件・境界ケース）を確定します。
3. **実装と自己検証:** エージェントが機能ディレクトリ内で実装・テスト作成し、単一検証コマンドを実行します（E2E 用に `verification/verify-cli.mjs` を使う場合はリポジトリルートから実行し、`--help` で `VERIFY_*_CMD` や `VERIFY_STEP_TIMEOUT_MS` を確認できます）。
4. **レビューとルール昇格:** `code-review-gate` 等で受入条件・境界値の網羅を含めてレビューし、同じ指摘が2回以上繰り返された場合は Linter ルールや `infrastructure/` / `core/` の安全ラッパーへ昇格させます（Three-Strike Rule）。
