"""Gemini API client for AI summarization and extraction."""

import json
import logging
from datetime import date, timedelta

from google import genai
from google.genai import types

from src.models import JournalSummary, Lifelog, TodoItem, Topic
from src.prompts import DAILY_SUMMARY_PROMPT, TODO_EXTRACTION_PROMPT

logger = logging.getLogger(__name__)


class GeminiClient:
    """Client for interacting with the Gemini API."""

    def __init__(self, api_key: str, model: str = "gemini-3-flash-preview"):
        """Initialize the Gemini client.

        Args:
            api_key: The API key for authentication.
            model: The Gemini model to use.
        """
        self.client = genai.Client(api_key=api_key)
        self.model_name = model

    def _format_lifelogs_for_prompt(self, lifelogs: list[Lifelog]) -> str:
        """Format lifelogs into a string for the prompt."""
        parts: list[str] = []

        for lifelog in lifelogs:
            time_str = lifelog.start_time.strftime("%H:%M") if lifelog.start_time else "不明"
            parts.append(f"### {lifelog.title or '無題'} ({time_str})")

            if lifelog.markdown:
                parts.append(lifelog.markdown)
            elif lifelog.contents:
                for content in lifelog.contents:
                    speaker = f"[{content.speaker_name}] " if content.speaker_name else ""
                    parts.append(f"{speaker}{content.content}")

            parts.append("")

        return "\n".join(parts)

    def summarize_day(self, lifelogs: list[Lifelog]) -> JournalSummary:
        """Summarize a day's conversations (synchronous)."""
        if not lifelogs:
            return JournalSummary(
                overview="この日の会話記録はありませんでした。",
                topics=[],
                highlights=[],
                mood=None,
            )

        lifelogs_content = self._format_lifelogs_for_prompt(lifelogs)
        prompt = DAILY_SUMMARY_PROMPT.format(lifelogs_content=lifelogs_content)

        logger.info(f"Sending summary request to Gemini ({self.model_name})")

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.7,
                ),
            )

            data = json.loads(response.text)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response: {e}")
            return JournalSummary(
                overview="要約の生成に失敗しました。",
                topics=[],
                highlights=[],
                mood=None,
            )
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return JournalSummary(
                overview=f"APIエラー: {e}",
                topics=[],
                highlights=[],
                mood=None,
            )

        topics = [
            Topic(
                name=t.get("name", ""),
                summary=t.get("summary", ""),
                key_points=t.get("key_points", []),
            )
            for t in data.get("topics", [])
        ]

        return JournalSummary(
            overview=data.get("overview", ""),
            topics=topics,
            highlights=data.get("highlights", []),
            mood=data.get("mood"),
        )

    def extract_todos(
        self, lifelogs: list[Lifelog], reference_date: date | None = None
    ) -> list[TodoItem]:
        """Extract TODO items from conversations (synchronous)."""
        if not lifelogs:
            return []

        lifelogs_content = self._format_lifelogs_for_prompt(lifelogs)
        prompt = TODO_EXTRACTION_PROMPT.format(lifelogs_content=lifelogs_content)

        logger.info(f"Sending TODO extraction request to Gemini ({self.model_name})")

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.3,
                ),
            )

            data = json.loads(response.text)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response: {e}")
            return []
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return []

        todos: list[TodoItem] = []

        for item in data.get("todos", []):
            due_date_val = None
            if item.get("due_date"):
                try:
                    due_date_val = date.fromisoformat(item["due_date"])
                except (ValueError, TypeError):
                    due_date_val = self._parse_relative_date(
                        item["due_date"], reference_date or date.today()
                    )

            todo = TodoItem(
                title=item.get("title", ""),
                due_date=due_date_val,
                priority=item.get("priority", "medium"),
                context=item.get("context", ""),
            )
            todos.append(todo)

        logger.info(f"Extracted {len(todos)} TODO items")
        return todos

    def _parse_relative_date(self, date_str: str, reference: date) -> date | None:
        """Parse relative date expressions."""
        date_str = date_str.lower().strip()

        if "明日" in date_str:
            return reference + timedelta(days=1)
        elif "明後日" in date_str:
            return reference + timedelta(days=2)
        elif "来週" in date_str:
            return reference + timedelta(weeks=1)
        elif "今週" in date_str:
            days_until_sunday = 6 - reference.weekday()
            return reference + timedelta(days=days_until_sunday)
        elif "今月" in date_str:
            if reference.month == 12:
                return date(reference.year + 1, 1, 1) - timedelta(days=1)
            else:
                return date(reference.year, reference.month + 1, 1) - timedelta(days=1)

        return None
