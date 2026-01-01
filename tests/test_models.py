"""Tests for data models."""

from datetime import date, datetime

from src.models import ContentBlock, Journal, JournalSummary, Lifelog, TodoItem, Topic


def test_content_block_creation():
    """Test ContentBlock creation."""
    block = ContentBlock(
        type="blockquote",
        content="Hello, world!",
        speaker_name="John",
    )
    assert block.type == "blockquote"
    assert block.content == "Hello, world!"
    assert block.speaker_name == "John"
    assert block.start_time is None


def test_lifelog_creation():
    """Test Lifelog creation."""
    lifelog = Lifelog(
        id="abc123",
        title="Morning meeting",
        markdown="## Meeting notes\n\nDiscussed project.",
    )
    assert lifelog.id == "abc123"
    assert lifelog.title == "Morning meeting"
    assert len(lifelog.contents) == 0


def test_topic_creation():
    """Test Topic creation."""
    topic = Topic(
        name="Work",
        summary="Discussed work topics.",
        key_points=["Project deadline", "New features"],
    )
    assert topic.name == "Work"
    assert len(topic.key_points) == 2


def test_todo_item_creation():
    """Test TodoItem creation."""
    todo = TodoItem(
        title="Finish report",
        due_date=date(2024, 1, 20),
        priority="high",
        context="Said 'I need to finish the report by Friday'",
    )
    assert todo.title == "Finish report"
    assert todo.due_date == date(2024, 1, 20)
    assert todo.priority == "high"


def test_journal_summary_creation():
    """Test JournalSummary creation."""
    summary = JournalSummary(
        overview="A productive day.",
        topics=[Topic(name="Work", summary="Worked on project.", key_points=[])],
        highlights=["Important decision made"],
        mood="Focused",
    )
    assert summary.overview == "A productive day."
    assert len(summary.topics) == 1
    assert summary.mood == "Focused"


def test_journal_creation():
    """Test Journal creation."""
    journal = Journal(
        date=date(2024, 1, 15),
        summary=JournalSummary(
            overview="Good day.",
            topics=[],
            highlights=[],
        ),
        todos=[],
        raw_lifelogs=[],
    )
    assert journal.date == date(2024, 1, 15)
    assert journal.summary.overview == "Good day."
    assert isinstance(journal.created_at, datetime)
