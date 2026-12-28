# speckit-constitution-sync

GitHub Spec Kit の `.specify/memory/constitution.md` とリポジトリの `AGENTS.md` の二重管理を防ぐための Agent Skill です。  
詳細な技術規約・アーキテクチャ境界・テスト要件を `AGENTS.md`（Single Source of Truth）に一元化し、`constitution.md` を薄い参照ポインタと最低限の運用原則だけで生成・監査します。

## 解決する課題

既存リポジトリへ Spec Kit を導入する際、`AGENTS.md` の規約を `/speckit-constitution` でそのまま複製すると、後からの規約変更で片方だけが陳腐化し、AI エージェントが矛盾したルールを参照する原因になります。

本スキルでは役割を以下のように分離します。

| ファイル | 役割 | 管理方針 |
| :--- | :--- | :--- |
| `AGENTS.md`（および参照ルール群） | 技術規約・境界ルール・検証コマンドの**唯一の正本** | 詳細ルールはここだけを更新する |
| `.specify/memory/constitution.md` | Spec Kit ワークフロー向けの**薄い参照ポインタ＋運用原則** | 上限 60 行（目安: 30〜50 行）に保ち、詳細規約を複製しない |
| `docs/`（例） | チーム合意済みの**仕様正本** | `.specify/` からの反映は人間承認ゲートを経る |

## 対象・非対象（棲み分け）

- **使う場面**:
  - 既存リポジトリに Spec Kit を導入し、`AGENTS.md` と重複しない `constitution.md` を新規作成したいとき（Mode A）
  - すでに運用中の `constitution.md` が肥大化・重複しており、ポインタ方式へスリム化したいとき（Mode B）
- **使わない場面**:
  - `AGENTS.md` 本体の新規作成・全面改訂（`agents-md-writer` 等の専用スキルを使用）
  - 機能仕様書（`SPEC.md` / `spec.md`）の作成（`/speckit-specify` 等を使用）

## 配置方法

ディレクトリごと利用環境のスキルディレクトリへ配置します。

```text
speckit-constitution-sync/
├── SKILL.md
└── README.md
```

- **リポジトリ単位（チーム共有推奨）**: `.agents/skills/speckit-constitution-sync/`
- **ユーザー単位（個人共通）**: `~/.agents/skills/speckit-constitution-sync/`

> **補足**: 厳格な string-to-string の `metadata` を要求する API へアップロードする場合は、`SKILL.md` フロントマターの `metadata.tags` をカンマ区切り文字列（例: `"spec-kit, constitution, agents-md, single-source-of-truth"`）へ変更してください。

## 使い方

コーディングエージェント（OpenAI Codex / Claude Code / Gemini CLI / GitHub Copilot 等）のチャット欄から依頼します。

### 1. Mode A: ポインタ方式の `constitution.md` を新規生成する

リポジトリに `AGENTS.md` がある状態で以下のように依頼します。

```text
AGENTS.md と docs/ を正本としているリポジトリに Spec Kit を導入した。
二重管理にならないように .specify/memory/constitution.md のドラフトを作ってほしい。
```

**期待される出力**:

1. 判定結果と参照マップ（検出した `<sot-file>`（デフォルト: `AGENTS.md`）・1 階層目のルールファイル・仕様正本ディレクトリ、未検出時は `Unset`）
2. 上限 60 行（目安: 30〜50 行）の `.specify/memory/constitution.md` ドラフト
3. 反映手順の案内

### 2. Mode B: 既存の `constitution.md` を監査・スリム化する

すでに `.specify/memory/constitution.md` に詳細な規約が書かれている場合は、以下のように依頼します。

```text
既存の .specify/memory/constitution.md と AGENTS.md の重複を監査して、
ポインタ方式にスリム化した改訂案を出してほしい。
```

**期待される出力**:

1. 判定結果と参照マップ
2. **重複・整合性監査レポート**（項目単位の 5 区分: `Duplicate` / `Unique Principle` / `Conflict (Needs Review)` / `Broken Link` / `Already Slim (No Action)`。全項目が `Already Slim (No Action)` の場合はファイル全体として `No Changes Needed (Already Slim)` とし、ドラフト出力を省略可能）
3. **`<sot-file>` への移設・確認提案**（コピペ用案および矛盾の確認事項）
4. スリム化後の `.specify/memory/constitution.md` ドラフト
5. 次のアクション（① `<sot-file>` 側への移設・矛盾解消 → ② 確認後に `constitution.md` を上書き、の順序を明記）

### 3. Spec Kit ワークフローへの反映手順

本スキルは安全のため**デフォルトでファイルを書き換えません（Read-Only）**。チャット出力を確認したあと、以下のいずれかで反映します。

- **直接保存する場合（推奨・主手順）**:
  移設・矛盾解消を先に済ませたうえで、チャットで「内容に問題ないので `.specify/memory/constitution.md` に保存して」と明示的に指示するか、手動でコピー＆ペーストして保存します。
- **Spec Kit のコマンド経由で反映する場合（任意）**:
  生成されたドラフトを `/speckit-constitution`（エージェントにより `/speckit.constitution`）へ渡す際は、テンプレート展開による再肥大化を防ぐため「ポインタ構造と上限 60 行を維持し、詳細規約を展開せずメタデータ更新のみ行う」よう明示して実行します。

## 安全設計・ガードレール

- **Read-Only デフォルト**: 明示的な保存指示がない限り、ワークスペース内のファイルを作成・上書きしません。
- **正本（`<sot-file>`）の不変性**: `<sot-file>`（デフォルト: `AGENTS.md`）本体は編集せず、不足や移設・矛盾解消の候補がある場合は提案として報告するだけに留めます。
- **既存ファイル保護**: 既存の `constitution.md` を上書きする指示を受けた場合も、事前に `git status` を確認し、未コミットの変更があれば警告したうえで上書き承認を求めます（非 git 環境や貼り付け実行時は手動バックアップ後の上書き確認へフォールバックします）。
- **環境変更・内部状態参照の禁止**: `specify-cli` 等の未導入ツールを自動インストールせず、認証情報・キャッシュ・履歴・個人設定を格納するエージェント固有の内部状態ディレクトリも参照しません。
- **機密情報・パスの扱い**: リポジトリ内パスは `/` 区切りの相対パスへ変換し、リポジトリ外のローカル絶対パス・API キー・トークン・個人情報は `<REDACTED>` に置換します（LLM 入力時点の送信は防げないため、`gitleaks` 等のシークレットスキャナ併用を前提とします）。
- **探索範囲の制限と例外**: `<sot-file>` とそこから直接リンクされた 1 階層目のルールファイルまでを参照上限とし、`..` パストラバーサルやリポジトリ外へ解決されるシンボリックリンクは拒否します。2 階層目以降のリンクは記録のみで追跡せず、外部 URL・バイナリ・ディレクトリ・長大ファイル（`> 100 KiB` または `> 1,000 行`）の中身も追跡しません。

## トラブルシューティング

| 症状 | 原因 | 対処 |
| :--- | :--- | :--- |
| `<sot-file>` が見つからず処理が止まる | リポジトリに `AGENTS.md` が未作成・空・雛形のみ、または別名ファイルで規約を管理している | 先に `<sot-file>` を作成・整備するか、正本となる規約ファイルのパスをチャットで指定する |
| 既存 `constitution.md` の独自ルールが消えそう | 過去に `constitution.md` 側へ直接ルールを追記していた | Mode B の「重複・整合性監査レポート」と「移設・確認提案」を確認し、先に `<sot-file>` へ移設・矛盾解消してから `constitution.md` を上書きする |
| `/speckit-constitution` で再肥大化・未認識が起きる | コマンドのテンプレート展開による複製、または接頭辞（`-` / `.`）の環境差異 | 直接保存を基本とし、コマンド経由時は「ポインタ構造と上限 60 行を維持しメタデータ更新のみ」と明示し、環境に合わせて `/speckit.constitution` 等へ読み替える |

## 関連ドキュメント

- スキル本体・詳細な実行フロー・制約: [SKILL.md](SKILL.md)
