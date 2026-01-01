# Limitless Journal - 要件定義書

## 1. プロジェクト概要

### 1.1 目的
Limitless ペンダントで記録された日常会話ログを活用し、日々のジャーナルとTODOリストを自動生成するmacOSメニューバー常駐アプリを開発する。

### 1.2 背景
- Limitless ペンダントは日常会話を自動録音・テキスト化するウェアラブルデバイス
- 会話データを手動で整理するのは時間がかかる
- AI要約により効率的にジャーナル化したい
- 会話中のタスク・約束を自動検出してリマインダー化したい

### 1.3 ターゲットユーザー
- 個人利用（開発者本人）

---

## 2. 機能要件

### 2.1 コア機能

#### F1: Limitless API連携
- **F1.1**: APIキーによる認証
- **F1.2**: 会話ログの取得（音声テキスト、タイムスタンプ、話者識別）
- **F1.3**: 日付範囲指定での取得
- **F1.4**: エラーハンドリング（API制限、ネットワークエラー）

#### F2: AI要約・分析（Gemini API）
- **F2.1**: 日次ジャーナルの自動生成
  - 1日の会話を要約
  - 重要なトピックの抽出
  - 感情・気分の分析（オプション）
- **F2.2**: トピック別まとめ
  - 会話をトピックごとにグループ化
  - 各トピックの要約生成
- **F2.3**: TODO自動抽出
  - 「〜しなきゃ」「〜する予定」「約束した」などのパターン検出
  - 期限の推定（可能な場合）
  - 優先度の推定（オプション）

#### F3: Obsidian連携
- **F3.1**: 日次ジャーナルの自動出力
  - パス: `/Users/yoshiikatsuhiko/Library/Mobile Documents/iCloud~md~obsidian/Documents/`
  - ファイル形式: `YYYY-MM-DD.md`
  - フォルダ構成: `Journal/YYYY/MM/YYYY-MM-DD.md`
- **F3.2**: トピック別ノートの生成（オプション）
- **F3.3**: 既存ファイルへの追記/更新対応
- **F3.4**: Obsidianテンプレート対応

#### F4: Apple Reminders連携
- **F4.1**: 抽出したTODOをRemindersに自動追加
- **F4.2**: リスト指定（デフォルト: 「Limitless TODO」）
- **F4.3**: 期限設定（検出された場合）
- **F4.4**: AppleScript/osascript経由での連携

#### F5: macOSメニューバーアプリ
- **F5.1**: 常駐アプリとして動作
- **F5.2**: メニューバーアイコン表示
- **F5.3**: 手動実行トリガー
- **F5.4**: 設定画面（API キー、Vault パス、実行時刻など）
- **F5.5**: ステータス表示（最終実行時刻、エラー状態）

#### F6: スケジュール実行
- **F6.1**: 毎朝6時（JST）に自動実行
- **F6.2**: 前日分の会話ログを処理
- **F6.3**: launchd/cron による定期実行
- **F6.4**: 実行ログの記録

### 2.2 オプション機能（Phase 2以降）

- **O1**: 手動編集UI
- **O2**: 過去データの一括処理
- **O3**: 統計・分析ダッシュボード
- **O4**: 複数話者の識別・ラベリング
- **O5**: Notion連携

---

## 3. 非機能要件

### 3.1 パフォーマンス
- API呼び出しのタイムアウト: 30秒
- 1日分の処理時間: 2分以内
- メモリ使用量: 100MB以下（常駐時）

### 3.2 セキュリティ
- APIキーは環境変数または macOS Keychain で管理
- 会話データはローカルにのみ保存（Obsidian Vault）
- ログにはセンシティブ情報を含めない

### 3.3 信頼性
- ネットワークエラー時のリトライ（3回まで）
- 処理失敗時の通知（macOS通知センター）
- クラッシュ時の自動再起動

### 3.4 保守性
- vibelogger によるログ管理
- エラートレースの記録
- 設定ファイルによる動作カスタマイズ

---

## 4. 技術スタック

### 4.1 言語・フレームワーク
- **Python 3.11+**
- **rumps**: macOSメニューバーアプリ
- **httpx**: 非同期HTTPクライアント
- **google-generativeai**: Gemini API SDK
- **pydantic**: 設定・データモデル
- **schedule** または **APScheduler**: スケジュール管理

### 4.2 開発ツール
- **ruff**: リンター・フォーマッター
- **pytest**: テストフレームワーク
- **vibelogger**: ログ管理
- **python-dotenv**: 環境変数管理

### 4.3 ビルド・配布
- **py2app**: macOSアプリバンドル化
- **launchd**: 自動起動・定期実行

---

## 5. システム構成

```
┌─────────────────────────────────────────────────────────────┐
│                    macOS Menu Bar App                       │
│                      (rumps + Python)                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐    ┌──────────┐    ┌──────────────────────┐  │
│  │ Limitless│───▶│  Gemini  │───▶│  Output Handlers     │  │
│  │   API    │    │   API    │    │  ├─ Obsidian Writer  │  │
│  │  Client  │    │ (要約/抽出)│    │  └─ Reminders Sync  │  │
│  └──────────┘    └──────────┘    └──────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                    Scheduler                          │  │
│  │              (APScheduler + launchd)                  │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
         │                              │
         ▼                              ▼
┌─────────────────┐          ┌─────────────────────┐
│  Obsidian Vault │          │   Apple Reminders   │
│  (iCloud Sync)  │          │    (osascript)      │
└─────────────────┘          └─────────────────────┘
```

---

## 6. ディレクトリ構成

```
limitless-journal/
├── CLAUDE.md
├── .claude/
│   ├── context.md           # この要件定義書
│   ├── project-knowledge.md
│   ├── project-improvements.md
│   ├── common-patterns.md
│   ├── debug-log.md
│   └── debug/
├── .kiro/
│   ├── steering/
│   └── specs/
├── src/
│   ├── __init__.py
│   ├── main.py              # エントリーポイント
│   ├── app.py               # メニューバーアプリ
│   ├── config.py            # 設定管理
│   ├── clients/
│   │   ├── __init__.py
│   │   ├── limitless.py     # Limitless API クライアント
│   │   └── gemini.py        # Gemini API クライアント
│   ├── services/
│   │   ├── __init__.py
│   │   ├── journal.py       # ジャーナル生成
│   │   ├── todo_extractor.py # TODO抽出
│   │   └── scheduler.py     # スケジュール管理
│   ├── outputs/
│   │   ├── __init__.py
│   │   ├── obsidian.py      # Obsidian出力
│   │   └── reminders.py     # Apple Reminders連携
│   └── utils/
│       ├── __init__.py
│       └── logger.py        # vibelogger設定
├── tests/
│   ├── __init__.py
│   ├── test_limitless.py
│   ├── test_gemini.py
│   ├── test_journal.py
│   └── test_todo.py
├── logs/
│   └── limitless-journal/
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## 7. 設定項目

### 7.1 環境変数 (.env)

```env
# Limitless API
LIMITLESS_API_KEY=your_api_key_here
LIMITLESS_API_BASE_URL=https://api.limitless.ai/v1

# Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# Obsidian
OBSIDIAN_VAULT_PATH=/Users/yoshiikatsuhiko/Library/Mobile Documents/iCloud~md~obsidian/Documents
OBSIDIAN_JOURNAL_FOLDER=Journal

# Schedule
SCHEDULE_TIME=06:00
TIMEZONE=Asia/Tokyo

# Apple Reminders
REMINDERS_LIST_NAME=Limitless TODO
```

---

## 8. Obsidian出力フォーマット

### 8.1 日次ジャーナル

```markdown
---
date: 2024-01-15
created: 2024-01-16T06:00:00+09:00
source: limitless
tags:
  - journal
  - auto-generated
---

# 2024年1月15日のジャーナル

## 概要
今日は主に3つの話題について話しました...

## トピック

### 仕事関連
- プロジェクトXの進捗について議論
- 来週のミーティングの準備

### 個人
- 読書について
- 週末の予定

## 会話ハイライト
> 「明日までにレポートを仕上げなきゃ」
> 「来週の水曜日に歯医者の予約がある」

## 抽出されたTODO
- [ ] レポートを仕上げる (期限: 明日)
- [ ] 歯医者 (期限: 来週水曜日)

---
*このジャーナルは Limitless Journal により自動生成されました*
```

---

## 9. 開発フェーズ

### Phase 1: MVP（2週間目標）
- [ ] プロジェクトセットアップ
- [ ] Limitless API クライアント実装
- [ ] Gemini API 要約機能
- [ ] Obsidian出力
- [ ] 基本的なメニューバーアプリ
- [ ] 手動実行機能

### Phase 2: 自動化（1週間追加）
- [ ] スケジューラー実装
- [ ] Apple Reminders連携
- [ ] launchd設定
- [ ] エラー通知

### Phase 3: 改善（継続的）
- [ ] 設定UI
- [ ] 過去データ処理
- [ ] プロンプトチューニング

---

## 10. リスクと対策

| リスク | 影響度 | 対策 |
|--------|--------|------|
| Limitless API仕様変更 | 高 | APIレスポンスのバージョニング対応 |
| Gemini API制限超過 | 中 | レート制限の実装、キャッシュ活用 |
| Obsidian Vault同期競合 | 低 | ファイルロック、タイムスタンプ確認 |
| Apple Reminders API変更 | 中 | osascriptのフォールバック実装 |

---

## 11. 成功指標

- 毎朝6時に自動でジャーナルが生成される
- TODO抽出精度: 80%以上
- アプリの安定稼働: 99%以上（月間）
- 処理時間: 1日分を2分以内に完了
