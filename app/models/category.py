"""
Category model.
"""

from dataclasses import dataclass


@dataclass(slots=True)
class Category:
    """
    Represents a remark category.
    """

    id: int
    name: str

    def __str__(self) -> str:
        return self.name
