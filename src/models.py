"""Data models for Limitless Journal."""

from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass
class ContentBlock:
    """A block of content within a lifelog."""

    type: str  # "heading1", "heading2", "blockquote", etc.
    content: str
    start_time: datetime | None = None
    end_time: datetime | None = None
    speaker_name: str | None = None
    speaker_identifier: str | None = None


@dataclass
class Lifelog:
    """A single lifelog entry from Limitless."""

    id: str
    title: str
    markdown: str
    contents: list[ContentBlock] = field(default_factory=list)
    start_time: datetime | None = None
    end_time: datetime | None = None


@dataclass
class Topic:
    """A topic extracted from conversations."""

    name: str
    summary: str
    key_points: list[str] = field(default_factory=list)


@dataclass
class TodoItem:
    """A TODO item extracted from conversations."""

    title: str
    due_date: date | None = None
    priority: str = "medium"  # "high", "medium", "low"
    context: str = ""  # Original conversation context


@dataclass
class JournalSummary:
    """Summary of a day's conversations."""

    overview: str
    topics: list[Topic] = field(default_factory=list)
    highlights: list[str] = field(default_factory=list)
    mood: str | None = None


@dataclass
class Journal:
    """A complete daily journal."""

    date: date
    summary: JournalSummary
    todos: list[TodoItem] = field(default_factory=list)
    raw_lifelogs: list[Lifelog] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
