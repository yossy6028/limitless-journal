# Limitless Journal

Limitless ペンダントの会話ログから日々のジャーナルとTODOリストを自動生成するmacOSアプリ

## Project Context

### Paths
- Steering: `.kiro/steering/`
- Specs: `.kiro/specs/`
- Commands: `.claude/commands/`
- Logs: `./logs/limitless-journal/`

## 知見管理システム

### `.claude/context.md`
- プロジェクトの背景、目的、制約条件
- 技術スタック選定理由
- 要件定義書

### `.claude/project-knowledge.md`
- 実装パターンや設計決定の知見
- API連携のノウハウ

### `.claude/project-improvements.md`
- 過去の試行錯誤の記録
- 改善プロセスと結果

### `.claude/common-patterns.md`
- 頻繁に使用するコマンドパターン

### `.claude/debug-log.md`
- 重要なデバッグ記録

## Development Rules

1. **Python 3.11+** を使用
2. **vibelogger** でログ管理
3. **ruff** でリント・フォーマット
4. テスト実行後にタスク完了報告
5. APIキーは環境変数で管理（.envファイル）

## Commands

```bash
# 開発環境セットアップ
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# アプリ起動
python src/main.py

# テスト実行
pytest tests/

# リント
ruff check src/
ruff format src/
```
