"""macOS menu bar application for Limitless Journal."""

import logging
import subprocess
import threading
from datetime import date, timedelta

import rumps

from src.config import get_settings
from src.outputs.obsidian import JournalWriter
from src.outputs.reminders import RemindersSync
from src.services.journal import JournalService
from src.services.search import SearchService

logger = logging.getLogger(__name__)


def notify(title: str, message: str) -> None:
    """Send a macOS notification."""
    script = f'display notification "{message}" with title "{title}"'
    subprocess.run(["osascript", "-e", script], capture_output=True)


def show_input_dialog(title: str, message: str, default: str = "") -> str | None:
    """Show an input dialog and return the user's input."""
    script = f'''
    set dialogResult to display dialog "{message}" default answer "{default}" with title "{title}" buttons {{"キャンセル", "OK"}} default button "OK"
    if button returned of dialogResult is "OK" then
        return text returned of dialogResult
    else
        return ""
    end if
    '''
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    return None


def show_date_choice_dialog() -> str | None:
    """Show a dialog to choose date range type."""
    script = """
    set dialogResult to display dialog "検索する日付範囲を選択してください" with title "Limitless 検索" buttons {"キャンセル", "期間指定", "単日指定"} default button "単日指定"
    return button returned of dialogResult
    """
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        return result.stdout.strip()
    return None


def show_result_dialog(title: str, message: str) -> None:
    """Show a result dialog with the answer."""
    # Escape special characters for AppleScript
    message = message.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    script = f'display dialog "{message}" with title "{title}" buttons {{"OK"}} default button "OK"'
    subprocess.run(["osascript", "-e", script], capture_output=True)


def show_todo_edit_dialog(todos_text: str) -> str | None:
    """Show a dialog to edit TODOs before sending to Reminders.

    Args:
        todos_text: Newline-separated TODO items.

    Returns:
        Edited TODO text, or None if cancelled.
    """
    # Escape for AppleScript
    escaped = todos_text.replace("\\", "\\\\").replace('"', '\\"')
    script = f'''
    tell application "System Events"
        set frontApp to name of first application process whose frontmost is true
    end tell
    tell application frontApp
        activate
        set dialogResult to display dialog "リマインダーに送信するTODOを編集してください（1行1項目）:" default answer "{escaped}" with title "TODO確認" buttons {{"スキップ", "送信"}} default button "送信"
        if button returned of dialogResult is "送信" then
            return text returned of dialogResult
        else
            return ""
        end if
    end tell
    '''
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        text = result.stdout.strip()
        if text:
            return text
    return None


class LimitlessJournalApp(rumps.App):
    """Menu bar application for Limitless Journal."""

    def __init__(self):
        """Initialize the menu bar app."""
        super().__init__(
            "📝",
            title=None,
            quit_button=None,
        )

        self.settings = get_settings()
        self._is_processing = False
        self._last_run: date | None = None

        # Build menu
        self.menu = [
            rumps.MenuItem("今日のジャーナル生成", callback=self.generate_today),
            rumps.MenuItem("昨日のジャーナル生成", callback=self.generate_yesterday),
            None,
            rumps.MenuItem("🔍 会話を検索...", callback=self.search_conversations),
            None,
            rumps.MenuItem("出力フォルダを開く", callback=self.open_output_folder),
            None,
            self._create_status_item(),
            None,
            rumps.MenuItem("終了", callback=rumps.quit_application),
        ]

    def _create_status_item(self) -> rumps.MenuItem:
        """Create the status menu item."""
        status = f"最終実行: {self._last_run.isoformat()}" if self._last_run else "未実行"
        return rumps.MenuItem(status, callback=None)

    def _update_status(self) -> None:
        """Update the status menu item."""
        status = f"最終実行: {self._last_run.isoformat()}" if self._last_run else "未実行"
        for _key, item in self.menu.items():
            if isinstance(item, rumps.MenuItem) and item.title.startswith(("最終実行", "未実行")):
                item.title = status
                break

    def generate_today(self, _) -> None:
        """Generate journal for today."""
        self._generate_journal_in_thread(date.today())

    def generate_yesterday(self, _) -> None:
        """Generate journal for yesterday."""
        self._generate_journal_in_thread(date.today() - timedelta(days=1))

    def open_output_folder(self, _) -> None:
        """Open the output folder."""
        subprocess.run(["open", str(self.settings.journal_output_path)], capture_output=True)

    def search_conversations(self, _) -> None:
        """Search conversations with a question."""
        # Choose date range type
        choice = show_date_choice_dialog()
        if not choice or choice == "キャンセル":
            return

        today = date.today()
        start_date: date | None = None
        end_date: date | None = None

        if choice == "単日指定":
            date_str = show_input_dialog(
                "日付指定", "検索する日付を入力 (YYYY-MM-DD):", today.isoformat()
            )
            if not date_str:
                return
            try:
                start_date = date.fromisoformat(date_str)
                end_date = start_date
            except ValueError:
                notify(
                    "Limitless Journal", "日付形式が不正です。YYYY-MM-DD形式で入力してください。"
                )
                return

        elif choice == "期間指定":
            start_str = show_input_dialog(
                "開始日", "開始日を入力 (YYYY-MM-DD):", (today - timedelta(days=7)).isoformat()
            )
            if not start_str:
                return
            end_str = show_input_dialog("終了日", "終了日を入力 (YYYY-MM-DD):", today.isoformat())
            if not end_str:
                return
            try:
                start_date = date.fromisoformat(start_str)
                end_date = date.fromisoformat(end_str)
            except ValueError:
                notify(
                    "Limitless Journal", "日付形式が不正です。YYYY-MM-DD形式で入力してください。"
                )
                return

        # Get query
        query = show_input_dialog("Limitless 検索", "質問を入力してください:")
        if not query:
            return

        self._search_in_thread(query, start_date, end_date)

    def _generate_journal_in_thread(self, target_date: date) -> None:
        """Generate journal in a background thread."""
        if self._is_processing:
            notify("Limitless Journal", "処理中です。しばらくお待ちください。")
            return

        self._is_processing = True
        self.title = "⏳"

        thread = threading.Thread(
            target=self._run_generation,
            args=(target_date,),
            daemon=True,
        )
        thread.start()

    def _search_in_thread(self, query: str, start_date: date | None, end_date: date | None) -> None:
        """Search in a background thread."""
        if self._is_processing:
            notify("Limitless Journal", "処理中です。しばらくお待ちください。")
            return

        self._is_processing = True
        self.title = "🔍"

        thread = threading.Thread(
            target=self._run_search,
            args=(query, start_date, end_date),
            daemon=True,
        )
        thread.start()

    def _run_generation(self, target_date: date) -> None:
        """Run the journal generation."""
        try:
            settings = self.settings

            service = JournalService(
                limitless_api_key=settings.limitless_api_key.get_secret_value(),
                gemini_api_key=settings.gemini_api_key.get_secret_value(),
                gemini_model=settings.gemini_model,
                timezone=settings.timezone,
            )

            journal = service.generate_daily_journal(target_date)

            if not journal.raw_lifelogs:
                notify(
                    "Limitless Journal",
                    f"{target_date.isoformat()} の会話記録がありませんでした。",
                )
                return

            # Write to output folder
            writer = JournalWriter(output_path=settings.journal_output_path)
            file_path = writer.write_journal(journal)
            logger.info(f"Wrote journal to {file_path}")

            # Sync TODOs to Reminders (with user confirmation)
            added = 0
            if journal.todos:
                # Format TODOs for display
                todos_text = "\n".join(todo.title for todo in journal.todos)

                # Show edit dialog
                edited_text = show_todo_edit_dialog(todos_text)

                if edited_text:
                    # Parse edited text back to simple TODO titles
                    edited_titles = [
                        line.strip() for line in edited_text.split("\n") if line.strip()
                    ]

                    if edited_titles:
                        # Create TodoItems from edited titles
                        from src.models import TodoItem

                        edited_todos = [
                            TodoItem(title=title, priority="medium") for title in edited_titles
                        ]

                        reminders = RemindersSync(list_name=settings.reminders_list_name)
                        added = reminders.sync_todos_without_duplicates(edited_todos)
                        logger.info(f"Added {added} reminders")

            self._last_run = date.today()
            self._update_status()
            notify(
                "Limitless Journal",
                f"{target_date.isoformat()} のジャーナルを生成しました。TODO: {added}件",
            )

        except Exception as e:
            logger.exception(f"Failed to generate journal: {e}")
            notify("Limitless Journal", f"エラー: {e}")

        finally:
            self._is_processing = False
            self.title = "📝"

    def _run_search(self, query: str, start_date: date | None, end_date: date | None) -> None:
        """Run the search."""
        try:
            settings = self.settings

            service = SearchService(
                limitless_api_key=settings.limitless_api_key.get_secret_value(),
                gemini_api_key=settings.gemini_api_key.get_secret_value(),
                gemini_model=settings.gemini_model,
            )

            answer = service.search_and_answer(query, start_date=start_date, end_date=end_date)

            # Show result
            show_result_dialog("検索結果", answer)

        except Exception as e:
            logger.exception(f"Search failed: {e}")
            notify("Limitless Journal", f"検索エラー: {e}")

        finally:
            self._is_processing = False
            self.title = "📝"


def run_app() -> None:
    """Run the menu bar application."""
    app = LimitlessJournalApp()
    app.run()
