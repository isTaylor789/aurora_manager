from typing import Dict, List, Optional, Protocol

from src.dto.card_review_dtos import (
    CardReviewResponseDTO,
    CreateCardReviewDTO,
)


class ICardReviewService(Protocol):
    async def create_review(self, dto: CreateCardReviewDTO) -> CardReviewResponseDTO:
        ...

    async def list_by_session(
        self,
        *,
        session_id: int,
        grade: Optional[str] = None,
        result: Optional[str] = None,
        page: int = 1,
    ) -> Dict[str, List[CardReviewResponseDTO] | Dict[str, int]]:
        ...
