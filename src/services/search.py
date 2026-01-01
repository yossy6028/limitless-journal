"""Search service for querying Limitless conversation logs."""

import asyncio
import logging
from datetime import date, timedelta

from google import genai
from google.genai import types

from src.clients.limitless import LimitlessClient
from src.models import Lifelog

logger = logging.getLogger(__name__)

SEARCH_PROMPT = """あなたは会話ログ検索アシスタントです。
以下の会話ログを分析し、ユーザーの質問に答えてください。

## 会話ログ（{date_range}）
{lifelogs_content}

## ユーザーの質問
{query}

## 指示
- 会話ログの中から質問に関連する情報を見つけて回答してください
- 該当する会話がない場合は「該当する会話が見つかりませんでした」と回答してください
- 回答は簡潔に、日本語で行ってください
- 情報のソースとなった会話の日時やトピックがあれば言及してください
"""


class SearchService:
    """Service for searching and answering questions from Limitless logs."""

    def __init__(
        self,
        limitless_api_key: str,
        gemini_api_key: str,
        gemini_model: str = "gemini-3-flash-preview",
    ):
        """Initialize the search service.

        Args:
            limitless_api_key: API key for Limitless.
            gemini_api_key: API key for Gemini.
            gemini_model: Gemini model to use.
        """
        self.limitless_api_key = limitless_api_key
        self.gemini_api_key = gemini_api_key
        self.gemini_model = gemini_model

    def search_and_answer(
        self,
        query: str,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> str:
        """Search conversation logs and answer the query.

        Args:
            query: The user's question.
            start_date: Start date for search range. Defaults to 7 days ago.
            end_date: End date for search range. Defaults to today.

        Returns:
            The answer based on conversation logs.
        """
        # Default to last 7 days if no dates specified
        if end_date is None:
            end_date = date.today()
        if start_date is None:
            start_date = end_date - timedelta(days=7)

        logger.info(f"Searching for: {query} ({start_date} to {end_date})")

        # Fetch lifelogs for date range
        lifelogs = asyncio.run(self._fetch_lifelogs_range(start_date, end_date))

        if not lifelogs:
            return f"{start_date} から {end_date} の会話記録がありませんでした。"

        logger.info(f"Found {len(lifelogs)} lifelogs")

        # Format lifelogs for prompt
        lifelogs_content = self._format_lifelogs(lifelogs)

        # Create date range string
        if start_date == end_date:
            date_range = start_date.isoformat()
        else:
            date_range = f"{start_date} から {end_date}"

        # Generate answer using Gemini
        answer = self._generate_answer(query, lifelogs_content, date_range)

        return answer

    async def _fetch_lifelogs_range(self, start_date: date, end_date: date) -> list[Lifelog]:
        """Fetch lifelogs for a date range."""
        all_lifelogs: list[Lifelog] = []

        async with LimitlessClient(api_key=self.limitless_api_key) as client:
            current_date = start_date
            while current_date <= end_date:
                try:
                    lifelogs = await client.get_lifelogs_by_date(
                        target_date=current_date,
                        timezone="Asia/Tokyo",
                    )
                    all_lifelogs.extend(lifelogs)
                except Exception as e:
                    logger.warning(f"Failed to fetch lifelogs for {current_date}: {e}")
                current_date += timedelta(days=1)

        return all_lifelogs

    def _format_lifelogs(self, lifelogs: list[Lifelog]) -> str:
        """Format lifelogs into a string for the prompt."""
        parts: list[str] = []

        for lifelog in lifelogs:
            date_str = (
                lifelog.start_time.strftime("%Y-%m-%d %H:%M") if lifelog.start_time else "不明"
            )
            parts.append(f"### {lifelog.title or '無題'} ({date_str})")

            if lifelog.markdown:
                parts.append(lifelog.markdown)
            elif lifelog.contents:
                for content in lifelog.contents:
                    speaker = f"[{content.speaker_name}] " if content.speaker_name else ""
                    parts.append(f"{speaker}{content.content}")

            parts.append("")

        return "\n".join(parts)

    def _generate_answer(self, query: str, lifelogs_content: str, date_range: str) -> str:
        """Generate an answer using Gemini."""
        prompt = SEARCH_PROMPT.format(
            date_range=date_range,
            lifelogs_content=lifelogs_content,
            query=query,
        )

        logger.info(f"Sending search request to Gemini ({self.gemini_model})")

        try:
            client = genai.Client(api_key=self.gemini_api_key)
            response = client.models.generate_content(
                model=self.gemini_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.5,
                ),
            )

            answer = response.text.strip()
            logger.info("Successfully generated answer")
            return answer

        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return f"検索中にエラーが発生しました: {e}"
