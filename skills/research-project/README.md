# Research Project スキル

未知のリポジトリやコードベースを調査し、新規参画者や開発者がプロジェクトの目的・構造・主要挙動を把握できるドキュメントを `docs/` 配下に作成・更新するためのスキルです。

## 概要

このディレクトリには、AIコーディングエージェント向けの `research-project` スキル定義と出力テンプレートが含まれています。

- **[SKILL.md](SKILL.md)**: スキルの目的、前提条件、セキュリティ・探索ガードレール（`Scope & Guardrails`）、6段階の調査・執筆ワークフロー、Mermaid 図仕様、Pass/Fail 検証ゲート、制約事項、トラブルシューティングを定義しています（英語）。
- **[references/project-understanding-template.md](references/project-understanding-template.md)**: `docs/` に出力するプロジェクト理解ドキュメントの標準テンプレートです（英語）。

## 主な適用場面

- 新規参画者向けのオンボーディング資料やリポジトリ調査ドキュメントを作成するとき
- 未知のコードベースの技術スタック、ディレクトリ構成、エントリーポイント、主要フローを体系的に整理するとき
- 既存の `docs/project-understanding.md` を手動追記（`Manual Notes`）を保持したまま最新化、または日付付きスナップショット（`docs/project-understanding-YYYY-MM-DD.md`）として新規記録するとき

## 使い方

### プロンプト例

- **新規オンボーディング資料の作成**:
  - 「リポジトリを調査して `docs/project-understanding.md` にまとめて」
  - 「新規参画者向けに、このプロジェクトの構成やアーキテクチャをMarkdown化して」
  - `"Investigate this repository and summarize its architecture for new developers"`
- **モノレポで特定パッケージを対象にする場合**:
  - 「`packages/api` を対象に調査して `docs/` にまとめて」
- **既存ドキュメントの更新・スナップショット作成**:
  - 「既存の `docs/project-understanding.md` を最新状態に更新して」
  - 「新しい調査スナップショットを `docs/project-understanding-YYYY-MM-DD.md` として作成して」

### 利用の流れと入出力

1. **入力**: 調査対象のリポジトリ（モノレポの場合は対象パッケージ・アプリ名）、および新規作成・既存更新・日付付きスナップショットの別を伝えます。
2. **調査と執筆**: エージェントが探索除外ルール・探索上限に従い、`README*`、ビルド設定、エントリーポイント、主要フロー（上位 3〜5 系統）を調査し、[references/project-understanding-template.md](references/project-understanding-template.md)（欠損時は Investigation Metadata テーブル + 標準 12 見出しのフォールバック構成）に沿って `docs/` 配下にドキュメントを作成します。
3. **出力・確認**: デフォルトでは `docs/project-understanding.md`（スナップショット指定時や上書きを避ける場合は `docs/project-understanding-YYYY-MM-DD.md`、同日衝突時は `-2` または `-HHMM` 接尾辞付き）が出力され、生成パス・Pass/Fail 検証ゲートの結果・未解決の疑問点が報告されます。

## ワークフロー概要

1. **プロジェクトルートの特定**: `.git`、`docs/`、ビルド設定等から対象ルートを確定します（モノレポでは指定されたパッケージを優先）。
2. **リポジトリマップの作成**: 探索除外対象（`.git/`、`node_modules/`、`vendor/`、`dist/`、`build/`、ロックファイル、生成コード、バイナリ、ホーム配下、エージェント内部状態・ベンダー設定ディレクトリ）を避け、`git ls-files` や構造検索で骨格を把握します。`docs/` の読み込みはインデックス/`README` と関連設計資料 3〜5 件までに絞り、調査メタデータ（調査日・対象ルート・コミットハッシュ・対象範囲）を取得します。
3. **主要挙動の深掘り**: 主要フロー上位 3〜5 系統について、ドメイン目的、初期化・リクエストフロー、データ永続化、認証、外部連携、エラー処理、テスト戦略をファイル根拠に基づいて追跡します。
4. **Markdown ドキュメント執筆**: [references/project-understanding-template.md](references/project-understanding-template.md) をベースに、`path` + シンボル名（行番号は任意）を根拠として記述します。図出力は Mermaid 標準（最大 3 図・各 15 ノード以内・`subgraph` 2 階層以内、`flowchart`/`stateDiagram-v2` のみ二重引用符、`sequenceDiagram` は非引用）に従い、既存 `docs/project-understanding.md` 更新時は事前に `git status` を確認したうえで `Manual Notes (Preserved on Refresh)` 等の手動追記セクションを保持します。
5. **成果物の検証（Pass/Fail ゲート）**: `docs/` 配下への出力、メタデータ記載、プレースホルダー残存 0 件（意図的な `[Inference]` は保持）、テンプレート案内コメント削除、シークレット非混入、DRY 相対リンク、未実行コマンドの `(unverified)` 表記、事実/推測の分離、手動追記の保持、Mermaid 図基準を二値判定で確認します。
6. **結果報告**: 生成パス、検証ゲート結果、未解決の疑問点を簡潔に報告します。

## 前提・制約事項

- **前提条件**: 対象リポジトリの読み取り権限と、`{project_root}/docs/` ディレクトリへの書き込み（未存在時は作成）権限が必要です（任意でシンボル/コールグラフ検索やテキスト検索ツールを活用）。
- **セキュリティ・探索ガードレール**: `.env`・`.env.*`（実値を含まない `.env.example` 等を除く）・秘密鍵・証明書・認証情報の実値は読み取り・出力を禁止し、環境変数はキー名のみを記載します。誤って遭遇したシークレット・認証情報・PII は `<REDACTED>` に置換します。除外対象は `.git/`、`node_modules/`、`vendor/`、`dist/`、`build/`、ロックファイル、生成コード、バイナリ、ホーム配下およびエージェント内部状態・ベンダー設定ディレクトリです。`README.md` や `AGENTS.md` に正確な手順がある場合は複製せず相対リンクで参照します。未導入ツールの自動インストールは行いません。
- **ガイド専用・スコープ限定**: 明示的に指示されない限りアプリケーションコードやテストスイート全体は実行せず、未実行コマンドには `(unverified)` を付与します。
- **対象外**: CI での SVG/PNG 自動レンダリング構築、PlantUML / D2 / 画像生成の標準化、実装計画書（planning docs）、変更履歴（changelogs）、実装判断ログ（decision logs）の作成には使用しません。
