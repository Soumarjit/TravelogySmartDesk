"""
Remark model.
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class Remark:
    """
    Represents a knowledge remark/template.
    """

    id: int

    category_id: int

    title: str

    content: str

    keywords: list[str] = field(default_factory=list)

    favourite: bool = False

    pinned: bool = False

    def __str__(self) -> str:
        return self.title
