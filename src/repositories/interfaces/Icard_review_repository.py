from typing import Dict, List, Optional, Protocol

from src.entities.card_review import CardReview


class ICardReviewRepository(Protocol):
    async def create(
        self, *, session_id: int, card_id: int, user_id: int, grade: str, result: str
    ) -> CardReview:
        ...

    async def list_by_session(
        self,
        *,
        session_id: int,
        grade: Optional[str] = None,
        result: Optional[str] = None,
        page: int = 1,
        page_size: int = 8,
    ) -> Dict[str, List[CardReview] | Dict[str, int]]:
        ...
