# Project Knowledge

## API連携

### Limitless API

- **Base URL**: `https://api.limitless.ai`
- **ドキュメント**: https://www.limitless.ai/developers
- **認証方式**: `X-API-Key` ヘッダー
- **レート制限**: 180リクエスト/分

#### 主要エンドポイント

| Method | Path | 用途 |
|--------|------|------|
| GET | `/v1/lifelogs` | 日付指定・検索でlifelog取得 |
| GET | `/v1/lifelogs/{id}` | 特定lifelog取得 |
| GET | `/v1/download-audio` | 音声ダウンロード（Ogg Opus） |

#### GET /v1/lifelogs パラメータ

| パラメータ | 説明 |
|-----------|------|
| `date` | YYYY-MM-DD形式 |
| `start`/`end` | ISO-8601形式の日時範囲 |
| `timezone` | IANAタイムゾーン（デフォルト: UTC） |
| `search` | ハイブリッド検索（キーワード+セマンティック） |
| `limit` | 最大10件（デフォルト: 3） |
| `cursor` | ページネーション用 |
| `direction` | asc/desc（デフォルト: desc） |
| `includeMarkdown` | Markdown形式で取得 |
| `includeHeadings` | 見出し情報を含める |
| `includeContents` | 内容を含める |

### Gemini API

- **使用モデル**: `gemini-2.5-flash`
- **ドキュメント**: https://ai.google.dev/gemini-api/docs/models
- **SDK**: `google-generativeai`
- **プロンプトテンプレート**: `src/prompts/` に管理

## macOSメニューバーアプリ

### rumps ライブラリ

- シンプルなメニューバーアプリ作成に最適
- コールバックベースのイベント処理
- py2appでバンドル化可能

### Apple Reminders連携

- osascript（AppleScript）経由で操作
- EventKitは直接使用しない（Python連携が複雑）

#### AppleScript例

```applescript
tell application "Reminders"
    set targetList to list "Limitless TODO"
    make new reminder at targetList with properties {name:"タスク名", due date:date "2024-01-20"}
end tell
```

## Obsidian連携

### ファイル命名規則

- 日次ジャーナル: `Journal/YYYY/MM/YYYY-MM-DD.md`
- frontmatterにメタデータを含める

### 同期考慮事項

- iCloud同期のタイミングを考慮
- ファイル書き込み後に短い待機時間を設ける

## 既存関連プロジェクト（参考）

- **Obsidian-Limitless**: Obsidianプラグイン（Pendantトランスクリプト同期）
- **limitless-mcp-server**: MCPサーバー実装
- **limitless-actions**: Node/TypeScript取り込みツール

これらは参考として、独自実装を行う。
