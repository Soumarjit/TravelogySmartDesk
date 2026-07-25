"""
Search result model.
"""

from dataclasses import dataclass

from app.models.remark import Remark


@dataclass(slots=True)
class SearchResult:
    """
    Search result with ranking information.
    """

    remark: Remark

    score: int

    matched_field: str
