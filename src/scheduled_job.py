"""Scheduled job for daily journal generation."""

import asyncio
import logging
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.clients.gemini import GeminiClient
from src.clients.limitless import LimitlessClient
from src.config import get_settings
from src.outputs.obsidian import ObsidianWriter
from src.outputs.reminders import RemindersSync
from src.services.journal import JournalService


def setup_logging() -> None:
    """Set up logging for the scheduled job."""
    settings = get_settings()

    log_dir = Path(settings.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / "scheduled.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def notify(title: str, message: str) -> None:
    """Send a macOS notification."""
    script = f'display notification "{message}" with title "{title}"'
    subprocess.run(["osascript", "-e", script], capture_output=True)


async def run_daily_job() -> None:
    """Run the daily journal generation job."""
    logger = logging.getLogger(__name__)
    settings = get_settings()

    # Generate journal for yesterday
    target_date = date.today() - timedelta(days=1)
    logger.info(f"Starting scheduled job for {target_date}")

    try:
        async with LimitlessClient(
            api_key=settings.limitless_api_key.get_secret_value()
        ) as limitless:
            gemini = GeminiClient(
                api_key=settings.gemini_api_key.get_secret_value(),
                model=settings.gemini_model,
            )

            service = JournalService(
                limitless_client=limitless,
                gemini_client=gemini,
                timezone=settings.timezone,
            )

            journal = await service.generate_daily_journal(target_date)

            if not journal.raw_lifelogs:
                logger.info(f"No lifelogs found for {target_date}")
                notify(
                    "Limitless Journal",
                    f"{target_date.isoformat()} の会話記録がありませんでした。",
                )
                return

            # Write to Obsidian
            writer = ObsidianWriter(
                vault_path=settings.obsidian_vault_path,
                journal_folder=settings.obsidian_journal_folder,
            )
            file_path = writer.write_journal(journal)
            logger.info(f"Wrote journal to {file_path}")

            # Sync TODOs to Reminders
            added = 0
            if journal.todos:
                reminders = RemindersSync(list_name=settings.reminders_list_name)
                added = reminders.sync_todos_without_duplicates(journal.todos)
                logger.info(f"Added {added} reminders")

            notify(
                "Limitless Journal",
                f"{target_date.isoformat()} のジャーナルを生成しました。TODO: {added}件",
            )

            logger.info(f"Scheduled job completed successfully for {target_date}")

    except Exception as e:
        logger.exception(f"Scheduled job failed: {e}")
        notify("Limitless Journal", f"エラー: {e}")
        raise


def main() -> None:
    """Main entry point for the scheduled job."""
    setup_logging()
    asyncio.run(run_daily_job())


if __name__ == "__main__":
    main()
