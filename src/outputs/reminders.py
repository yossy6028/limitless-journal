"""Apple Reminders integration using osascript."""

import logging
import subprocess

from src.models import TodoItem

logger = logging.getLogger(__name__)


class RemindersSync:
    """Sync TODO items to Apple Reminders."""

    def __init__(self, list_name: str = "Limitless TODO"):
        """Initialize the Reminders sync.

        Args:
            list_name: The name of the Reminders list to use.
        """
        self.list_name = list_name
        self._ensure_list_exists()

    def _run_applescript(self, script: str) -> tuple[bool, str]:
        """Run an AppleScript and return the result.

        Args:
            script: The AppleScript code to run.

        Returns:
            Tuple of (success, output/error message).
        """
        try:
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode == 0:
                return True, result.stdout.strip()
            else:
                return False, result.stderr.strip()
        except subprocess.TimeoutExpired:
            return False, "Script timed out"
        except Exception as e:
            return False, str(e)

    def _ensure_list_exists(self) -> bool:
        """Ensure the target Reminders list exists, creating it if necessary.

        Returns:
            True if the list exists or was created successfully.
        """
        # Check if list exists
        check_script = f'''
        tell application "Reminders"
            try
                set targetList to list "{self.list_name}"
                return true
            on error
                return false
            end try
        end tell
        '''

        success, output = self._run_applescript(check_script)

        if success and output == "true":
            logger.debug(f"Reminders list '{self.list_name}' exists")
            return True

        # Create the list
        create_script = f'''
        tell application "Reminders"
            make new list with properties {{name:"{self.list_name}"}}
        end tell
        '''

        success, error = self._run_applescript(create_script)

        if success:
            logger.info(f"Created Reminders list '{self.list_name}'")
            return True
        else:
            logger.error(f"Failed to create Reminders list: {error}")
            return False

    def add_todo(self, todo: TodoItem) -> bool:
        """Add a single TODO to Apple Reminders.

        Args:
            todo: The TODO item to add.

        Returns:
            True if the reminder was added successfully.
        """
        # Escape special characters for AppleScript
        title = todo.title.replace('"', '\\"').replace("\\", "\\\\")

        # Build the properties
        properties = f'name:"{title}"'

        # Add due date if present
        if todo.due_date:
            # AppleScript date format
            date_str = todo.due_date.strftime("%Y-%m-%d")
            properties += f', due date:date "{date_str}"'

        # Add priority (AppleScript uses 0-9, where 0 is no priority, 1-4 is high, 5 is medium, 6-9 is low)
        priority_map = {"high": 1, "medium": 5, "low": 9}
        priority = priority_map.get(todo.priority, 5)
        properties += f", priority:{priority}"

        script = f'''
        tell application "Reminders"
            set targetList to list "{self.list_name}"
            make new reminder at targetList with properties {{{properties}}}
        end tell
        '''

        success, error = self._run_applescript(script)

        if success:
            logger.info(f"Added reminder: {todo.title}")
            return True
        else:
            logger.error(f"Failed to add reminder '{todo.title}': {error}")
            return False

    def sync_todos(self, todos: list[TodoItem]) -> int:
        """Sync multiple TODOs to Apple Reminders.

        Args:
            todos: List of TODO items to sync.

        Returns:
            The number of reminders successfully added.
        """
        if not todos:
            logger.info("No TODOs to sync")
            return 0

        added = 0
        for todo in todos:
            if self.add_todo(todo):
                added += 1

        logger.info(f"Synced {added}/{len(todos)} TODOs to Reminders")
        return added

    def get_existing_reminders(self) -> list[str]:
        """Get the names of existing reminders in the list.

        Returns:
            List of reminder names.
        """
        script = f'''
        tell application "Reminders"
            set targetList to list "{self.list_name}"
            set reminderNames to {{}}
            repeat with r in (reminders of targetList whose completed is false)
                set end of reminderNames to name of r
            end repeat
            return reminderNames
        end tell
        '''

        success, output = self._run_applescript(script)

        if success and output:
            # Parse AppleScript list output
            # Output format: "item1, item2, item3"
            names = [name.strip() for name in output.split(", ")]
            return names

        return []

    def sync_todos_without_duplicates(self, todos: list[TodoItem]) -> int:
        """Sync TODOs to Reminders, skipping duplicates.

        Args:
            todos: List of TODO items to sync.

        Returns:
            The number of new reminders added.
        """
        existing = set(self.get_existing_reminders())

        new_todos = [todo for todo in todos if todo.title not in existing]

        if len(new_todos) < len(todos):
            skipped = len(todos) - len(new_todos)
            logger.info(f"Skipping {skipped} duplicate TODOs")

        return self.sync_todos(new_todos)
