"""Journal output writer."""

import logging
from pathlib import Path

from src.models import Journal

logger = logging.getLogger(__name__)

WEEKDAY_NAMES = ["月", "火", "水", "木", "金", "土", "日"]


class JournalWriter:
    """Writer for outputting journals to markdown files."""

    def __init__(self, output_path: Path):
        """Initialize the journal writer.

        Args:
            output_path: Path to the output directory.
        """
        self.output_path = Path(output_path)

    def write_journal(self, journal: Journal) -> Path:
        """Write a journal to a markdown file.

        Args:
            journal: The journal to write.

        Returns:
            The path to the created file.
        """
        # Ensure output directory exists
        self.output_path.mkdir(parents=True, exist_ok=True)

        # Create file with YYYY-MM-DD.md format
        file_path = self.output_path / f"{journal.date.isoformat()}.md"
        content = self._render_markdown(journal)

        file_path.write_text(content, encoding="utf-8")
        logger.info(f"Wrote journal to {file_path}")

        return file_path

    def _render_markdown(self, journal: Journal) -> str:
        """Render a journal as markdown."""
        parts: list[str] = []

        # Frontmatter
        weekday = WEEKDAY_NAMES[journal.date.weekday()]
        parts.append("---")
        parts.append(f"date: {journal.date.isoformat()}")
        parts.append(f"created: {journal.created_at.isoformat()}")
        parts.append("source: limitless")
        parts.append("tags:")
        parts.append("  - journal")
        parts.append("  - auto-generated")
        parts.append("---")
        parts.append("")

        # Title
        date_str = journal.date.strftime("%Y年%m月%d日")
        parts.append(f"# {date_str}（{weekday}）のジャーナル")
        parts.append("")

        # Overview
        parts.append("## 概要")
        parts.append("")
        parts.append(journal.summary.overview)
        parts.append("")

        # Topics
        if journal.summary.topics:
            parts.append("## トピック")
            parts.append("")

            for topic in journal.summary.topics:
                parts.append(f"### {topic.name}")
                parts.append("")
                parts.append(topic.summary)
                parts.append("")

                if topic.key_points:
                    for point in topic.key_points:
                        parts.append(f"- {point}")
                    parts.append("")

        # Highlights
        if journal.summary.highlights:
            parts.append("## ハイライト")
            parts.append("")
            for highlight in journal.summary.highlights:
                parts.append(f"> {highlight}")
                parts.append("")

        # Mood
        if journal.summary.mood:
            parts.append("## 今日の雰囲気")
            parts.append("")
            parts.append(journal.summary.mood)
            parts.append("")

        # TODOs
        if journal.todos:
            parts.append("## 抽出されたTODO")
            parts.append("")

            for todo in journal.todos:
                due_str = f" (期限: {todo.due_date.isoformat()})" if todo.due_date else ""
                priority_emoji = (
                    " ⚡" if todo.priority == "high" else (" 📋" if todo.priority == "low" else "")
                )
                parts.append(f"- [ ] {todo.title}{due_str}{priority_emoji}")

                if todo.context:
                    parts.append(f"  - 文脈: _{todo.context}_")

            parts.append("")

        # Footer
        parts.append("---")
        parts.append("*このジャーナルは Limitless Journal により自動生成されました*")

        return "\n".join(parts)

    def get_journal_path(self, target_date) -> Path:
        """Get the expected path for a journal file."""
        return self.output_path / f"{target_date.isoformat()}.md"

    def journal_exists(self, target_date) -> bool:
        """Check if a journal file already exists."""
        return self.get_journal_path(target_date).exists()


# Alias for backward compatibility
ObsidianWriter = JournalWriter
