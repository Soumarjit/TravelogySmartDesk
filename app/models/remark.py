"""
Travelogy SmartDesk
Remark Model
"""

# remark.py file
from dataclasses import dataclass


@dataclass(slots=True)
class Remark:
    """
    Represents a knowledge base remark.
    """

    id: int | None = None

    category_id: int | None = None

    category_name: str = ""

    title: str = ""

    content: str = ""

    keywords: str = ""

    usage_count: int = 0

    created_at: str | None = None

    updated_at: str | None = None

    @property
    def keyword_list(self) -> list[str]:
        """
        Returns keywords as a list.
        """

        if not self.keywords:
            return []

        return [
            keyword.strip() for keyword in self.keywords.split(",") if keyword.strip()
        ]

    def increment_usage(self):
        """
        Increase usage counter.
        """

        self.usage_count += 1

    def to_dict(self) -> dict:
        """
        Convert Remark object to dictionary.
        """

        return {
            "id": self.id,
            "category_id": self.category_id,
            "category_name": self.category_name,
            "title": self.title,
            "content": self.content,
            "keywords": self.keywords,
            "usage_count": self.usage_count,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_row(cls, row):
        """
        Create Remark object from SQLite row.

        Supports both:

        8-column queries
        9-column queries (includes category_name)
        """

        if row is None:
            return None

        # Query without category name
        if len(row) == 8:
            return cls(
                id=row[0],
                category_id=row[1],
                title=row[2],
                content=row[3],
                keywords=row[4] or "",
                usage_count=row[5],
                created_at=row[6],
                updated_at=row[7],
            )

        # Query with category name
        if len(row) == 9:
            return cls(
                id=row[0],
                category_id=row[1],
                category_name=row[2] or "",
                title=row[3],
                content=row[4],
                keywords=row[5] or "",
                usage_count=row[6],
                created_at=row[7],
                updated_at=row[8],
            )

        raise ValueError(f"Unexpected Remark row length: {len(row)}")
