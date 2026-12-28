# WSL Container Local E2E スキル

Windows 環境の PowerShell から `wslc.exe`（WSL Containers）を利用して、ローカル開発用コンテナおよび再現性の高い E2E テスト環境を構築・実行・デバッグするための手順とスクリプトを設計するスキルです。

## 概要

このディレクトリには、AI エージェント向けの `wslc-local-e2e` スキル定義と、PowerShell ライフサイクルパターンおよび `wslc` の制約・最適化リファレンスが含まれています。

- **[SKILL.md](SKILL.md)**: ガードレール（Read-Only デフォルト・破壊的操作の事前確認・機密マスキング）、3 ステップのワークフロー、モード分岐（Mode A / B / C）、出力テンプレート、トラブルシューティング表を定義しています（英語）。
- **[references/e2e-powershell-patterns.md](references/e2e-powershell-patterns.md)**: 単一コンテナ E2E テンプレート、Compose なしの複数サービスオーケストレーション、HTTP/TCP ヘルスチェック待機、失敗時の 4 段階診断手順、安全なリソース回収コマンドをまとめています（英語）。
- **[references/wslc-constraints-and-tips.md](references/wslc-constraints-and-tips.md)**: Docker CLI との差異、代替基盤を選ぶべき境界、`settings.yaml` によるリソース設定、ネットワーク（`host.wslc.internal`）・ファイル I/O の注意点をまとめています（英語）。

## 主な適用場面

- **使う場面**:
  - WSL 2.9.3 以降の PowerShell 環境で `wslc.exe` を使い、ローカル E2E テストや開発用コンテナを起動・検証したいとき
  - `wslc compose` 非対応環境で、DB・キャッシュとアプリを PowerShell から順番に起動し、終了後に確実に後片付けしたいとき
  - `wslc` コンテナの起動失敗・接続拒否・リソース不足を切り分けたいとき
- **使わない場面**:
  - Docker Compose ファイルをそのまま運用する構成や Podman 環境
  - Testcontainers など Docker Engine API ソケットへの直接接続が必須のテスト
  - C# / C++ の WSL Container API（`Microsoft.WSL.Containers`）の実装

## 使い方

### プロンプト例

対象構成（単一 / 複数サービス）、使用ポート、`Containerfile` / `Dockerfile`（既定以外のファイル名は `-f` 指定）の有無、テスト実行コマンドを添えて依頼します。

- 「`Containerfile` からローカル API（ポート 8000）をビルドして、`wslc-local-e2e` を使って PowerShell から `npm run test:e2e` を回し、終了後に確実にコンテナを停止するスクリプトを作ってください。」
- 「Redis とアプリを `wslc.exe` で順番に起動して E2E テストを実行し、失敗時にログを出して逆順停止する PowerShell スクリプトを設計してください。」
- `"Use wslc-local-e2e to diagnose why my wslc container exits immediately after launch."`

### モード分岐

1. **Mode A（単一コンテナのビルド・起動・テスト）**: `wslc version` 確認、ビルド、`--rm` と一意な `--name` を付けた起動、ヘルスチェック待機、`try / finally` での停止、`$LASTEXITCODE` チェックを含むスクリプトを提示します。
2. **Mode B（複数サービス連携の E2E テスト）**: `wslc compose` 未実装を前提とし、依存順の起動・ポート/HTTP 待機・失敗時ログダンプ・逆順停止の PowerShell オーケストレーションを提示します。
3. **Mode C（失敗・環境トラブルの切り分け）**: `wslc container list --all` -> `logs` -> `inspect` -> `exec` の固定順で診断手順を提示します（最大 3 サイクル）。

## ガードレールと前提条件・制限事項

- **前提条件**: Windows 上の WSL 2.9.3 以降で `wslc.exe` が利用可能であること（`wsl --version` / `wslc version` で確認）。
- **Read-Only デフォルト**: 明示的な指示がない限り、PowerShell スクリプトや `Containerfile` / `Dockerfile` はチャット上に提示するのみで、ワークスペースのファイルを無断で作成・上書きしません。
- **サイレント環境変更の禁止**: `wsl --update` やツールインストールを自動実行しません。
- **破壊的操作の事前確認**: `wslc container prune`、`wslc image prune`、`wslc container stop`（共有・長期稼働コンテナに対する停止）、`wslc system session terminate` などの影響が大きい操作は、影響範囲を明示してユーザーの事前確認を求めます。
- **機密情報のマスキング**: シークレットは環境変数経由で注入し、出力やログでは `<REDACTED>` にマスクします。
- **制限事項**: `wslc` のネイティブ CLI 操作に特化しており、Compose 互換実行や Docker Engine API ソケット依存のワークフローは対象外です。
