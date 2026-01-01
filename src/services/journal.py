"""Journal generation service."""

import asyncio
import logging
from datetime import date

from src.clients.gemini import GeminiClient
from src.clients.limitless import LimitlessClient
from src.models import Journal, JournalSummary

logger = logging.getLogger(__name__)


class JournalService:
    """Service for generating daily journals from Limitless data."""

    def __init__(
        self,
        limitless_api_key: str,
        gemini_api_key: str,
        gemini_model: str = "gemini-3-flash-preview",
        timezone: str = "Asia/Tokyo",
    ):
        """Initialize the journal service."""
        self.limitless_api_key = limitless_api_key
        self.gemini_api_key = gemini_api_key
        self.gemini_model = gemini_model
        self.timezone = timezone

    def generate_daily_journal(self, target_date: date) -> Journal:
        """Generate a complete journal for a specific date (synchronous)."""
        logger.info(f"Generating journal for {target_date}")

        # Fetch lifelogs using async client in a new event loop
        lifelogs = asyncio.run(self._fetch_lifelogs(target_date))

        if not lifelogs:
            logger.info(f"No lifelogs found for {target_date}")
            return Journal(
                date=target_date,
                summary=JournalSummary(
                    overview="この日の会話記録はありませんでした。",
                    topics=[],
                    highlights=[],
                    mood=None,
                ),
                todos=[],
                raw_lifelogs=[],
            )

        logger.info(f"Found {len(lifelogs)} lifelogs for {target_date}")

        # Generate summary using Gemini (synchronous)
        gemini = GeminiClient(
            api_key=self.gemini_api_key,
            model=self.gemini_model,
        )

        summary = gemini.summarize_day(lifelogs)
        logger.info(f"Generated summary with {len(summary.topics)} topics")

        # Extract TODOs using Gemini (synchronous)
        todos = gemini.extract_todos(lifelogs, reference_date=target_date)
        logger.info(f"Extracted {len(todos)} TODOs")

        journal = Journal(
            date=target_date,
            summary=summary,
            todos=todos,
            raw_lifelogs=lifelogs,
        )

        logger.info(f"Successfully generated journal for {target_date}")
        return journal

    async def _fetch_lifelogs(self, target_date: date):
        """Fetch lifelogs asynchronously."""
        async with LimitlessClient(api_key=self.limitless_api_key) as client:
            return await client.get_lifelogs_by_date(
                target_date=target_date,
                timezone=self.timezone,
            )
