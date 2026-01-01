# Limitless Journal

Limitless ペンダントの会話ログから日々のジャーナルとTODOリストを自動生成するmacOSアプリ

## 機能

- **日次ジャーナル生成**: Limitless APIから会話ログを取得し、Gemini AIで要約
- **トピック抽出**: 会話をトピックごとに分類・要約
- **TODO自動検出**: 「〜しなきゃ」などの発言からタスクを自動抽出
- **Obsidian連携**: ジャーナルをMarkdownファイルとして出力
- **Apple Reminders連携**: 抽出したTODOをリマインダーに自動追加
- **定期実行**: 毎朝6時に前日分を自動生成

## 必要条件

- macOS 12+
- Python 3.11+
- [Limitless Pendant](https://www.limitless.ai/) & API Key
- [Gemini API Key](https://ai.google.dev/)
- Obsidian (オプション)

## セットアップ

### 1. リポジトリをクローン

```bash
cd ~/Desktop/02_開発\ \(Development\)/limitless-journal
```

### 2. セットアップスクリプトを実行

```bash
./scripts/setup.sh
```

### 3. APIキーを設定

`.env` ファイルを編集:

```env
LIMITLESS_API_KEY=your_limitless_api_key
GEMINI_API_KEY=your_gemini_api_key
```

### 4. アプリを起動

```bash
source venv/bin/activate
python src/main.py
```

メニューバーに 📝 アイコンが表示されます。

## 使い方

### メニューバーから

- **今日のジャーナル生成**: 今日の会話ログからジャーナルを生成
- **昨日のジャーナル生成**: 昨日の会話ログからジャーナルを生成
- **Obsidian Vaultを開く**: Obsidian Vaultをファインダーで開く

### 定期実行の設定

毎朝6時に自動実行するには:

```bash
./scripts/install-launchd.sh
```

## 出力フォーマット

ジャーナルは以下の形式で `Journal/YYYY/MM/YYYY-MM-DD.md` に出力されます:

```markdown
---
date: 2024-01-15
created: 2024-01-16T06:00:00
source: limitless
tags:
  - journal
  - auto-generated
---

# 2024年01月15日（月）のジャーナル

## 概要
今日は...

## トピック

### 仕事関連
- プロジェクトの進捗について議論

## ハイライト
> 印象的な発言

## 抽出されたTODO
- [ ] タスク1 (期限: 2024-01-20)
- [ ] タスク2
```

## 設定

`.env` ファイルで以下を設定できます:

| 変数 | 説明 | デフォルト |
|------|------|------------|
| `LIMITLESS_API_KEY` | Limitless API Key | (必須) |
| `GEMINI_API_KEY` | Gemini API Key | (必須) |
| `GEMINI_MODEL` | Gemini モデル | `gemini-2.5-flash` |
| `OBSIDIAN_VAULT_PATH` | Obsidian Vault パス | iCloud Obsidian |
| `OBSIDIAN_JOURNAL_FOLDER` | ジャーナルフォルダ名 | `Journal` |
| `SCHEDULE_TIME` | 定期実行時刻 | `06:00` |
| `TIMEZONE` | タイムゾーン | `Asia/Tokyo` |
| `REMINDERS_LIST_NAME` | Remindersリスト名 | `Limitless TODO` |

## 開発

```bash
# 仮想環境を有効化
source venv/bin/activate

# テスト実行
pytest tests/ -v

# リント
ruff check src/
ruff format src/

# 型チェック
mypy src/
```

## トラブルシューティング

### Apple Remindersに追加できない

システム環境設定 → セキュリティとプライバシー → プライバシー → オートメーション で、ターミナル（またはアプリ）がリマインダーへのアクセスを許可されているか確認してください。

### ログの確認

```bash
tail -f logs/limitless-journal/app.log
```

## ライセンス

MIT
