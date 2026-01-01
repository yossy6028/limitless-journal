"""Tests for journal output."""

import tempfile
from datetime import date
from pathlib import Path

from src.models import Journal, JournalSummary, TodoItem, Topic
from src.outputs.obsidian import JournalWriter, ObsidianWriter


def test_journal_writer_write_journal():
    """Test writing a journal to output folder."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir)
        writer = JournalWriter(output_path=output_path)

        journal = Journal(
            date=date(2024, 1, 15),
            summary=JournalSummary(
                overview="A productive day with meetings and coding.",
                topics=[
                    Topic(
                        name="Work",
                        summary="Worked on the new feature.",
                        key_points=["Implemented API", "Fixed bugs"],
                    )
                ],
                highlights=["Completed the milestone"],
                mood="Focused",
            ),
            todos=[
                TodoItem(
                    title="Review PR",
                    due_date=date(2024, 1, 16),
                    priority="high",
                    context="Need to review the PR by tomorrow",
                )
            ],
            raw_lifelogs=[],
        )

        file_path = writer.write_journal(journal)

        assert file_path.exists()
        assert file_path.name == "2024-01-15.md"

        content = file_path.read_text()

        # Check frontmatter
        assert "date: 2024-01-15" in content
        assert "source: limitless" in content

        # Check content
        assert "2024年01月15日" in content
        assert "A productive day" in content
        assert "Work" in content
        assert "Implemented API" in content
        assert "Review PR" in content


def test_journal_writer_creates_output_folder():
    """Test that the output folder is created if it doesn't exist."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "new_folder"
        writer = JournalWriter(output_path=output_path)

        journal = Journal(
            date=date(2024, 12, 25),
            summary=JournalSummary(overview="Christmas day.", topics=[], highlights=[]),
            todos=[],
            raw_lifelogs=[],
        )

        file_path = writer.write_journal(journal)

        # Check folder and file exist
        assert output_path.exists()
        assert file_path.exists()
        assert file_path.parent == output_path


def test_journal_writer_journal_exists():
    """Test checking if a journal exists."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir)
        writer = JournalWriter(output_path=output_path)

        target_date = date(2024, 1, 15)

        assert not writer.journal_exists(target_date)

        journal = Journal(
            date=target_date,
            summary=JournalSummary(overview="Test.", topics=[], highlights=[]),
            todos=[],
            raw_lifelogs=[],
        )
        writer.write_journal(journal)

        assert writer.journal_exists(target_date)


def test_obsidian_writer_alias():
    """Test that ObsidianWriter is an alias for JournalWriter."""
    assert ObsidianWriter is JournalWriter
