# Claude Runtime Package

このフォルダは、Claude Code + Cowork に実際に読ませるための運用パッケージです。

## このパッケージの役割

- 3点照合の実行ルールを Claude に読み込ませる
- 入力・出力・ログ・レビュー待ちの保存先を固定する
- freee MCP / kintone MCP の project-scoped 設定を持つ
- 別環境にフォルダごとコピーしても同じ構造で使えるようにする

## 初期セットアップ

1. このフォルダ全体を別環境へコピーする
2. `.env.example` を `.env` にコピーする
3. 必要に応じて Node.js / npm をインストールする
4. freee MCP と kintone MCP の前提を満たす
5. `workspace/input/` に証憑・エクスポートを配置する
6. Claude Code または Cowork をこのフォルダで起動する

## MCP の前提

### freee MCP
- 公式のクイックスタートでは `npx freee-mcp configure` で認証情報を設定し、Claude 設定に `"command": "npx", "args": ["freee-mcp"]` を追加する流れが案内されています。
- この runtime では `scripts/freee_mcp.sh` が `npx freee-mcp` を呼び出し、状態を `workspace/.state/freee-mcp/` に閉じ込めます。

### kintone MCP
- 公式ドキュメントでは `npm install -g @kintone/mcp-server` と `kintone-mcp-server --base-url ... --username ... --password ...` の利用方法が案内されています。
- この runtime では `scripts/kintone_mcp.sh` が `.env` から必要な値を読み込み、`kintone-mcp-server` もしくは `npx -y @kintone/mcp-server` を起動します。

## 重要な制約

- `.env` は版管理しない
- `workspace/input/` は元データ置場であり、Claude に編集させない
- `workspace/output/` と `workspace/logs/` のみを Claude の書込み先とする
- freee / kintone への更新系操作は、**明示承認なしで行わない**

## ディレクトリ

```text
claude-runtime/
├─ CLAUDE.md
├─ .claude/settings.json
├─ .mcp.json
├─ .env.example
├─ config/
├─ prompts/
├─ schemas/
├─ templates/
├─ scripts/
└─ workspace/
   ├─ input/
   ├─ output/
   ├─ logs/
   └─ .state/
```
