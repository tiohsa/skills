# Agent-First Architecture Skill (`agent-first-architecture`)

AIコーディングエージェントが安全に実装・検証できるリポジトリ基盤（**ディレクトリ境界・静的解析ガードレール・条件付き `ast-grep` ルール＆ルールテスト・テスト品質Lint・分割LLMルール・単一検証コマンド**）を、新規・既存プロジェクトの双方に構築するための Agent Skill です。

---

## 1. 特徴

1. **既存環境・導入済みツールの最優先活用（Discovery-First）**
   * `package.json` / `Gemfile` / `pyproject.toml` / `Cargo.toml` / `*.csproj` などを最初にスキャンし、既に導入されている Linter・型チェッカー・テストランナー・タスクランナーを再利用します。
   * 依存境界チェック、テスト品質Lint、既存 Linter の AST ギャップ補完（`ast-grep`）、E2E ランナーが未導入の場合のみ、最小構成の標準ツールを提案します（明示的な承認なしにパッケージをインストールしません。JS/TS では CI 再現性のため `@ast-grep/cli` の `devDependencies` 固定を優先提案します）。
2. **新規（Greenfield Standard / Lite）と既存（Brownfield）の両対応**
   * **新規プロジェクト（Standard）:** 複数の境界コンテキストやアダプタを持つ案件向けに、4層 Clean Architecture（`infrastructure -> adapters -> application -> domain`、`->` は依存可能方向）と依存方向ガードレールを構築します。
   * **新規プロジェクト（Lite）:** 単一コンテキスト・CLI・シンプルなCRUD向けに、`entry-points -> features/<feature-id> -> core` による機能分割と `*/internal/*` 遮断ルールを構築します。
   * **既存プロジェクト（Brownfield）:** フレームワーク標準構成（Rails `app/`、Next.js `src/app/` 等）を維持したまま、ベースライン固定（Ratchet Mode）で新規機能から段階的に境界を強制します。
3. **テストアンチパターン対策の適正分離（静的Lint / `ast-grep` ＋ レビュー）と抑制禁止**
   * 標準 Linter で検出可能な項目（`*/internal/*` への直接インポート禁止、空アサーション禁止、アサーション数/テスト長の上限等）を静的Lintでブロック/警告します。
   * Biome・Oxlint・Clippy・標準 Roslyn や多言語モノレポなど既存 Linter に単一ファイル AST チェックのギャップがある場合は、カスタムプラグイン自作や重い Linter の二重導入を避け、条件付きで `ast-grep` の宣言的 YAML ルールと単体テスト（`sgconfig.yml` + `rules/*.yml` + `rule-tests/*.yml`）を提案して決定論的に強制します（型チェック・依存グラフ解析は専用ツールを維持します）。
   * ファイル単位の抑制ディレクティブ（`eslint-disable`、`@ts-ignore`、`# noqa` 等）を全面禁止し、外部SDK連携や生成ファイルに限り正当化コメント付きのルール単位インライン抑制を許容します。
   * 意味的な妥当性や境界値・異常系の網羅（ハッピーパス偏重の防止）は、`SPEC.md`（任意）または Issue/PR の受入条件とのトレーサビリティ＋コードレビューで担保します。
4. **不要な定型ファイルの削減とネイティブ機能優先**
   * 並列DBテスト分離はフレームワーク標準のトランザクションロールバックやワーカー分離を優先し、`assets/templates/test-support.ts.tmpl` は非トランザクション環境向けのフォールバックとします。
   * 検証コマンドは既存のタスクランナー（`npm run verify` / `make verify` 等）を既定とし、`verification/feature-map.json` と `verify-cli.mjs` は E2E/ブラウザ検証を行う場合の条件付きオプションとします。

---

## 2. ディレクトリ構成

- **[SKILL.md](SKILL.md)**: スキル本体（v2.7.0）。Step 1 Gate を含む5ステップの手順、前提条件、Non-Goals、制限事項を定義しています。
- **[references/blueprints-and-toolchains.md](references/blueprints-and-toolchains.md)**: Standard / Lite / Brownfield のディレクトリ設計図、エコシステム別のツール・Lint・`ast-grep` 対応表およびルール記述ガイド、テンプレート一覧をまとめています。
- **テンプレート群（`assets/templates/`）**:
  - [AGENTS.md.tmpl](assets/templates/AGENTS.md.tmpl): リポジトリ入口テンプレート（100行未満・ルール索引・検証コマンド・三振ルール）
  - [rule-template.md](assets/templates/rule-template.md): スキル側ルール作成雛形（必要時のみ参照）
  - [testing-rules.md](assets/templates/testing-rules.md): テストアンチパターン防止ルール雛形（`agents/rules/testing-anti-patterns.md` 用）
  - [database-rules.md](assets/templates/database-rules.md): DBマイグレーション・ロック安全・制約境界ルール雛形（DB利用時）
  - [logging-and-secrets-rules.md](assets/templates/logging-and-secrets-rules.md): 構造化ログ・シークレット保護ルール雛形
  - [sgconfig.yml](assets/templates/sgconfig.yml): 条件付き（`ast-grep` 有効時）プロジェクト設定雛形（`ruleDirs` + `testConfigs`）
  - [ast-grep-rule.yml.tmpl](assets/templates/ast-grep-rule.yml.tmpl): スキル側 `ast-grep` ルール作成雛形（ギャップ補完・三振ルール昇格用）
  - [ast-grep-rule-test.yml.tmpl](assets/templates/ast-grep-rule-test.yml.tmpl): スキル側 `ast-grep test` 単体テスト作成雛形（`rule-tests/` 用）
  - `e2e-rules/`・`e2e-rule-tests/`: 条件付き（E2E + `ast-grep` 有効時）ブラウザ E2E 向け `ast-grep` ルールと単体テスト（`no-wait-for-timeout` / `no-xpath-selector` / `no-hollow-assertion`）
  - [check-test-guardrails.mjs](assets/templates/check-test-guardrails.mjs): 依存ゼロの書き込み前フック / pre-commit フォールバック検査スクリプト（`waitForTimeout` / XPath / `toBeDefined()` / 引数なし `toThrow()` をブロック）
  - [test-support.ts.tmpl](assets/templates/test-support.ts.tmpl): 並列テスト分離フォールバック雛形（`tests/support/` 用）
  - [feature-map.json](assets/templates/feature-map.json): 条件付き（E2E用）機能・セレクタ・性能予算台帳雛形
  - [verify-cli.mjs](assets/templates/verify-cli.mjs): 条件付き（E2E用）JSONレポート出力ランナー雛形（`--help` / タイムアウト対応）

```text
skills/agent-first-architecture/
├── SKILL.md                                # スキル本体（v2.7.0）
├── README.md                               # 本ドキュメント
├── references/
│   └── blueprints-and-toolchains.md        # 設計図・ツールチェーン対応表・ルール記述ガイド
└── assets/
    └── templates/                          # オンデマンド展開用テンプレート群
        ├── AGENTS.md.tmpl                  # リポジトリ入口テンプレート（<100行）
        ├── rule-template.md                # スキル側ルール作成雛形
        ├── testing-rules.md                # テストアンチパターン防止ルール雛形
        ├── database-rules.md               # DBマイグレーション・制約境界ルール雛形
        ├── logging-and-secrets-rules.md    # 構造化ログ・シークレット保護ルール雛形
        ├── sgconfig.yml                    # 条件付き（ast-grep用）プロジェクト設定雛形
        ├── ast-grep-rule.yml.tmpl          # スキル側 ast-grep ルール作成雛形
        ├── ast-grep-rule-test.yml.tmpl     # スキル側 ast-grep ルールテスト作成雛形
        ├── e2e-rules/                      # 条件付き（E2E + ast-grep用）ブラウザ E2E ルール雛形
        ├── e2e-rule-tests/                 # 条件付き（E2E + ast-grep用）ルール単体テスト雛形
        ├── check-test-guardrails.mjs       # 書き込み前フック / pre-commit フォールバック検査
        ├── test-support.ts.tmpl            # 並列テスト分離フォールバック雛形
        ├── feature-map.json                # 条件付き（E2E用）機能・性能予算台帳雛形
        └── verify-cli.mjs                  # 条件付き（E2E用）JSONレポート出力ランナー雛形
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
> `agent-first-architecture` を使い、TypeScript + Biome + Vitest プロジェクト向けに `dependency-cruiser` と `ast-grep` を組み合わせたガードレールと検証基盤を作成してください。

### 実行時の流れ（入力と出力）
1. **リポジトリ調査と Gate 確認**: プロンプトを実行すると、エージェントがマニフェスト（`package.json` や `pyproject.toml` 等）を調査し、`Discovery Summary (Step 1 Gate)`（選定モード、再利用ツール、不足ギャップに対する追加提案とインストールコマンド、生成予定ファイル）を提示して承認を待ちます。
2. **承認と基盤生成**: モードやパッケージインストールの可否を承認すると、ディレクトリ境界・静的解析設定（必要に応じ `sgconfig.yml` / `rules/` / `rule-tests/`）・`AGENTS.md`・`agents/rules/`・単一検証コマンドが生成されます。
3. **カナリア確認と検証**: `ast-grep test` の通過と意図的な境界違反（および `ast-grep` 有効時はルール違反）の検知を確認（カナリアチェック）したうえで、生成された単一検証コマンドが通る状態で完了します。E2E 用ハーネスを有効にした場合は以下で設定を確認できます。

```bash
node verification/verify-cli.mjs --help
```

---

## 5. 推奨開発ワークフロー（他スキルとの連携）

1. **基盤構築（初回のみ）:** 本スキル（`agent-first-architecture`）でリポジトリを調査し、`Step 1 Gate`（Discovery Summary）でモード・ツール選定・インストール実行可否をユーザー確認のうえ確定してから、境界・Linter（必要に応じ `ast-grep` の `rules/` + `rule-tests/`）・ルール群・改ざん対策（PR環境は `CODEOWNERS` + CI 差分チェック、ソロ環境はエージェントハーネスの write-`deny` ルール）・検証コマンドを整備し、意図的な違反が検知されるカナリア確認を行います。
2. **受入条件の確認（タスクごと・任意連携）:** 必要に応じて `spec-author` 等で `SPEC.md`（または Issue/PR の受入条件・境界ケース）を確定します。
3. **実装と自己検証:** エージェントが機能ディレクトリ内で実装・テスト作成し、単一検証コマンド（`ast-grep` 有効時は `ast-grep test && ast-grep scan` を含む）を実行します（日常の構文ベース探索・一括置換には `ast-grep run` や公式の `ast-grep/agent-skill` を併用できます。E2E 用に `verification/verify-cli.mjs` を使う場合はリポジトリルートから実行し、`--help` で `VERIFY_*_CMD` や `VERIFY_STEP_TIMEOUT_MS` を確認できます）。
4. **レビューとルール昇格:** `code-review-gate` 等で受入条件・境界値の網羅を含めてレビューし、同じ指摘が3回以上繰り返された場合は Linter ルール、`ast-grep` ルール（`rules/*.yml` + `rule-tests/*.yml`）、または `infrastructure/` / `core/` の安全ラッパーへ昇格させます（Three-Strike Rule）。
