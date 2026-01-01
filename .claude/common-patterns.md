# Common Patterns

## 開発コマンド

```bash
# 仮想環境
python -m venv venv
source venv/bin/activate

# 依存関係インストール
pip install -r requirements.txt

# アプリ起動
python src/main.py

# テスト
pytest tests/ -v

# リント・フォーマット
ruff check src/
ruff format src/

# 型チェック
mypy src/

# ビルド
python setup.py py2app
```

## Git操作

```bash
# 機能ブランチ作成
git checkout -b feature/xxx

# コミット
git add .
git commit -m "feat: xxx"

# プッシュ
git push origin feature/xxx
```

## デバッグ

```bash
# ログ確認
tail -f logs/limitless-journal/app.log

# APIテスト
python -c "from src.clients.limitless import LimitlessClient; ..."
```
