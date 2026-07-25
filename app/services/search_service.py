"""
Search service.
"""

from app.repositories import RemarkRepository


class SearchService:
    """
    Handles searching remarks.
    """

    def __init__(self):

        self.repository = RemarkRepository()

    def search(self, text: str):

        text = text.lower().strip()

        remarks = self.repository.get_all()

        if not text:
            return remarks

        results = []

        for remark in remarks:

            if text in remark.title.lower() or text in remark.content.lower():
                results.append(remark)

        return results
