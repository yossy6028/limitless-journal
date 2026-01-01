# Limitless Journal - 技術設計書

## 1. アーキテクチャ概要

```
┌─────────────────────────────────────────────────────────────────┐
│                     Limitless Journal App                       │
│                  (macOS Menu Bar Application)                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐   ┌─────────────┐   ┌─────────────────────┐   │
│  │  Scheduler  │──▶│   Pipeline  │──▶│  Output Handlers    │   │
│  │  (launchd)  │   │  Processor  │   │                     │   │
│  └─────────────┘   └──────┬──────┘   │  ├─ ObsidianWriter  │   │
│                           │          │  └─ RemindersSync   │   │
│  ┌─────────────┐          │          └─────────────────────┘   │
│  │  Menu Bar   │──────────┤                                    │
│  │    (rumps)  │          │                                    │
│  └─────────────┘          ▼                                    │
│                    ┌──────────────┐                            │
│                    │   Services   │                            │
│                    │              │                            │
│                    │ ┌──────────┐ │                            │
│                    │ │Limitless │ │                            │
│                    │ │ Client   │ │                            │
│                    │ └──────────┘ │                            │
│                    │ ┌──────────┐ │                            │
│                    │ │  Gemini  │ │                            │
│                    │ │ Client   │ │                            │
│                    │ └──────────┘ │                            │
│                    └──────────────┘                            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                │                              │
                ▼                              ▼
     ┌───────────────────┐          ┌───────────────────┐
     │   Obsidian Vault  │          │  Apple Reminders  │
     │   (iCloud Sync)   │          │   (osascript)     │
     └───────────────────┘          └───────────────────┘
```

## 2. コンポーネント設計

### 2.1 Limitless Client (`src/clients/limitless.py`)

```python
@dataclass
class Lifelog:
    id: str
    title: str
    markdown: str
    contents: list[ContentBlock]
    start_time: datetime
    end_time: datetime

@dataclass
class ContentBlock:
    type: str  # "heading1", "heading2", "blockquote", etc.
    content: str
    start_time: datetime
    end_time: datetime
    speaker_name: str | None
    speaker_identifier: str | None

class LimitlessClient:
    def __init__(self, api_key: str):
        self.base_url = "https://api.limitless.ai"
        self.api_key = api_key

    async def get_lifelogs_by_date(
        self,
        date: date,
        timezone: str = "Asia/Tokyo"
    ) -> list[Lifelog]:
        """指定日の全lifelogを取得"""

    async def get_lifelog(self, lifelog_id: str) -> Lifelog:
        """特定のlifelogを取得"""
```

### 2.2 Gemini Client (`src/clients/gemini.py`)

```python
class GeminiClient:
    def __init__(self, api_key: str, model: str = "gemini-2.5-flash"):
        self.model = genai.GenerativeModel(model)

    async def summarize_day(self, lifelogs: list[Lifelog]) -> JournalSummary:
        """1日の会話を要約"""

    async def extract_topics(self, lifelogs: list[Lifelog]) -> list[Topic]:
        """トピックを抽出してグループ化"""

    async def extract_todos(self, lifelogs: list[Lifelog]) -> list[TodoItem]:
        """TODO項目を抽出"""

@dataclass
class JournalSummary:
    overview: str
    topics: list[Topic]
    highlights: list[str]
    mood: str | None

@dataclass
class Topic:
    name: str
    summary: str
    key_points: list[str]

@dataclass
class TodoItem:
    title: str
    due_date: date | None
    priority: str  # "high", "medium", "low"
    context: str  # 抽出元の会話コンテキスト
```

### 2.3 Journal Service (`src/services/journal.py`)

```python
class JournalService:
    def __init__(
        self,
        limitless: LimitlessClient,
        gemini: GeminiClient
    ):
        self.limitless = limitless
        self.gemini = gemini

    async def generate_daily_journal(self, target_date: date) -> Journal:
        """日次ジャーナルを生成"""
        lifelogs = await self.limitless.get_lifelogs_by_date(target_date)
        summary = await self.gemini.summarize_day(lifelogs)
        topics = await self.gemini.extract_topics(lifelogs)
        todos = await self.gemini.extract_todos(lifelogs)

        return Journal(
            date=target_date,
            summary=summary,
            topics=topics,
            todos=todos,
            raw_lifelogs=lifelogs
        )
```

### 2.4 Obsidian Writer (`src/outputs/obsidian.py`)

```python
class ObsidianWriter:
    def __init__(self, vault_path: Path, journal_folder: str = "Journal"):
        self.vault_path = vault_path
        self.journal_folder = journal_folder

    def write_journal(self, journal: Journal) -> Path:
        """ジャーナルをMarkdownファイルとして出力"""
        folder = self.vault_path / self.journal_folder / str(journal.date.year) / f"{journal.date.month:02d}"
        folder.mkdir(parents=True, exist_ok=True)

        file_path = folder / f"{journal.date.isoformat()}.md"
        content = self._render_markdown(journal)
        file_path.write_text(content)

        return file_path

    def _render_markdown(self, journal: Journal) -> str:
        """JournalオブジェクトをMarkdown文字列に変換"""
```

### 2.5 Reminders Sync (`src/outputs/reminders.py`)

```python
class RemindersSync:
    def __init__(self, list_name: str = "Limitless TODO"):
        self.list_name = list_name

    def add_todo(self, todo: TodoItem) -> bool:
        """Apple RemindersにTODOを追加"""
        script = f'''
        tell application "Reminders"
            set targetList to list "{self.list_name}"
            make new reminder at targetList with properties {{name:"{todo.title}"}}
        end tell
        '''
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True
        )
        return result.returncode == 0

    def sync_todos(self, todos: list[TodoItem]) -> int:
        """複数のTODOを同期、追加した数を返す"""
```

### 2.6 Menu Bar App (`src/app.py`)

```python
class LimitlessJournalApp(rumps.App):
    def __init__(self):
        super().__init__("📝", quit_button=None)
        self.menu = [
            "今日のジャーナル生成",
            "昨日のジャーナル生成",
            None,  # separator
            "設定",
            None,
            rumps.MenuItem("終了", callback=rumps.quit_application)
        ]

    @rumps.clicked("今日のジャーナル生成")
    def generate_today(self, _):
        self._generate_journal(date.today())

    @rumps.clicked("昨日のジャーナル生成")
    def generate_yesterday(self, _):
        self._generate_journal(date.today() - timedelta(days=1))
```

## 3. データフロー

### 3.1 日次ジャーナル生成フロー

```
1. Scheduler/ユーザートリガー
   │
   ▼
2. LimitlessClient.get_lifelogs_by_date(yesterday)
   │  → API: GET /v1/lifelogs?date=YYYY-MM-DD&timezone=Asia/Tokyo
   │
   ▼
3. GeminiClient.summarize_day(lifelogs)
   │  → Gemini API: 要約生成
   │
   ▼
4. GeminiClient.extract_topics(lifelogs)
   │  → Gemini API: トピック抽出
   │
   ▼
5. GeminiClient.extract_todos(lifelogs)
   │  → Gemini API: TODO抽出
   │
   ▼
6. ObsidianWriter.write_journal(journal)
   │  → ファイル出力: Journal/YYYY/MM/YYYY-MM-DD.md
   │
   ▼
7. RemindersSync.sync_todos(todos)
   │  → osascript: Apple Remindersに追加
   │
   ▼
8. 完了通知（macOS通知センター）
```

## 4. Gemini プロンプト設計

### 4.1 日次要約プロンプト

```
あなたは日記作成アシスタントです。
以下の会話ログから、1日のジャーナルを作成してください。

## 会話ログ
{lifelogs_content}

## 出力形式
以下のJSON形式で出力してください：
{
  "overview": "1日の概要（2-3文）",
  "topics": [
    {"name": "トピック名", "summary": "要約", "key_points": ["ポイント1", "ポイント2"]}
  ],
  "highlights": ["印象的な発言や出来事"],
  "mood": "全体的な雰囲気（オプション）"
}
```

### 4.2 TODO抽出プロンプト

```
以下の会話ログから、タスク・予定・約束を抽出してください。

## 検出パターン
- 「〜しなきゃ」「〜する必要がある」
- 「〜の予定」「〜に行く」
- 「約束した」「頼まれた」
- 期限の言及（明日、来週、〇日まで）

## 会話ログ
{lifelogs_content}

## 出力形式
{
  "todos": [
    {
      "title": "タスク名",
      "due_date": "YYYY-MM-DD または null",
      "priority": "high/medium/low",
      "context": "抽出元の会話文"
    }
  ]
}
```

## 5. 設定管理

### 5.1 Config Model (`src/config.py`)

```python
class Config(BaseSettings):
    # Limitless API
    limitless_api_key: SecretStr

    # Gemini API
    gemini_api_key: SecretStr
    gemini_model: str = "gemini-2.5-flash"

    # Obsidian
    obsidian_vault_path: Path
    obsidian_journal_folder: str = "Journal"

    # Schedule
    schedule_time: str = "06:00"
    timezone: str = "Asia/Tokyo"

    # Reminders
    reminders_list_name: str = "Limitless TODO"

    class Config:
        env_file = ".env"
```

## 6. スケジュール設定

### 6.1 launchd plist (`com.limitless-journal.plist`)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "...">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.limitless-journal</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/venv/bin/python</string>
        <string>/path/to/src/scheduled_job.py</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>6</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>/path/to/logs/launchd.log</string>
    <key>StandardErrorPath</key>
    <string>/path/to/logs/launchd.error.log</string>
</dict>
</plist>
```

## 7. エラーハンドリング

### 7.1 リトライ戦略

```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=60),
    retry=retry_if_exception_type((httpx.HTTPError, TimeoutError))
)
async def api_call_with_retry(self, ...):
    ...
```

### 7.2 通知

```python
def notify(title: str, message: str):
    """macOS通知センターに通知を送信"""
    subprocess.run([
        "osascript", "-e",
        f'display notification "{message}" with title "{title}"'
    ])
```

## 8. テスト戦略

### 8.1 ユニットテスト

- API クライアントのモック
- Gemini レスポンスのモック
- ファイル出力の検証

### 8.2 統合テスト

- 実際のAPI呼び出し（テスト用APIキー）
- End-to-end ジャーナル生成

## 9. 依存関係 (`requirements.txt`)

```
# Core
httpx>=0.27.0
pydantic>=2.0
pydantic-settings>=2.0
python-dotenv>=1.0

# Gemini
google-generativeai>=0.8.0

# macOS App
rumps>=0.4.0
py2app>=0.28

# Scheduling
apscheduler>=3.10

# Logging
vibelogger>=0.1.0

# Dev
pytest>=8.0
pytest-asyncio>=0.23
ruff>=0.5.0
mypy>=1.10

# Retry
tenacity>=8.0
```
