"""Limitless API client for fetching lifelogs."""

import logging
from datetime import date, datetime

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from src.models import ContentBlock, Lifelog

logger = logging.getLogger(__name__)

BASE_URL = "https://api.limitless.ai"


class LimitlessClient:
    """Client for interacting with the Limitless API."""

    def __init__(self, api_key: str, timeout: float = 30.0):
        """Initialize the Limitless client.

        Args:
            api_key: The API key for authentication.
            timeout: Request timeout in seconds.
        """
        self.api_key = api_key
        self.timeout = timeout
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "LimitlessClient":
        """Async context manager entry."""
        self._client = httpx.AsyncClient(
            base_url=BASE_URL,
            headers={"X-API-Key": self.api_key},
            timeout=self.timeout,
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        if self._client:
            await self._client.aclose()
            self._client = None

    @property
    def client(self) -> httpx.AsyncClient:
        """Get the HTTP client, raising if not initialized."""
        if self._client is None:
            raise RuntimeError("Client not initialized. Use 'async with' context manager.")
        return self._client

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
    )
    async def get_lifelogs_by_date(
        self,
        target_date: date,
        timezone: str = "Asia/Tokyo",
        include_markdown: bool = True,
        include_contents: bool = True,
    ) -> list[Lifelog]:
        """Fetch all lifelogs for a specific date.

        Args:
            target_date: The date to fetch lifelogs for.
            timezone: IANA timezone specifier.
            include_markdown: Whether to include markdown content.
            include_contents: Whether to include detailed content blocks.

        Returns:
            List of Lifelog objects for the specified date.
        """
        lifelogs: list[Lifelog] = []
        cursor: str | None = None

        while True:
            params: dict = {
                "date": target_date.isoformat(),
                "timezone": timezone,
                "includeMarkdown": str(include_markdown).lower(),
                "includeContents": str(include_contents).lower(),
                "limit": 10,
                "direction": "asc",
            }
            if cursor:
                params["cursor"] = cursor

            logger.debug(f"Fetching lifelogs with params: {params}")

            response = await self.client.get("/v1/lifelogs", params=params)
            response.raise_for_status()

            data = response.json()
            items = data.get("data", {}).get("lifelogs", [])

            for item in items:
                lifelog = self._parse_lifelog(item)
                lifelogs.append(lifelog)

            # Check for pagination
            cursor = data.get("data", {}).get("nextCursor")
            if not cursor:
                break

        logger.info(f"Fetched {len(lifelogs)} lifelogs for {target_date}")
        return lifelogs

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
    )
    async def get_lifelog(self, lifelog_id: str) -> Lifelog:
        """Fetch a specific lifelog by ID.

        Args:
            lifelog_id: The ID of the lifelog to fetch.

        Returns:
            The Lifelog object.
        """
        response = await self.client.get(
            f"/v1/lifelogs/{lifelog_id}",
            params={"includeMarkdown": "true", "includeContents": "true"},
        )
        response.raise_for_status()

        data = response.json()
        return self._parse_lifelog(data.get("data", {}).get("lifelog", {}))

    def _parse_lifelog(self, data: dict) -> Lifelog:
        """Parse a lifelog from API response data.

        Args:
            data: The raw lifelog data from the API.

        Returns:
            A Lifelog object.
        """
        contents: list[ContentBlock] = []

        for content_data in data.get("contents", []):
            content = ContentBlock(
                type=content_data.get("type", ""),
                content=content_data.get("content", ""),
                start_time=self._parse_datetime(content_data.get("startTime")),
                end_time=self._parse_datetime(content_data.get("endTime")),
                speaker_name=content_data.get("speakerName"),
                speaker_identifier=content_data.get("speakerIdentifier"),
            )
            contents.append(content)

        return Lifelog(
            id=data.get("id", ""),
            title=data.get("title", ""),
            markdown=data.get("markdown", ""),
            contents=contents,
            start_time=self._parse_datetime(data.get("startTime")),
            end_time=self._parse_datetime(data.get("endTime")),
        )

    def _parse_datetime(self, value: str | None) -> datetime | None:
        """Parse an ISO datetime string.

        Args:
            value: The datetime string to parse.

        Returns:
            A datetime object or None if parsing fails.
        """
        if not value:
            return None
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            return None
