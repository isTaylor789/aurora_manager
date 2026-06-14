from typing import Dict, List, Optional, Protocol

from src.entities.card import Card


class ICardRepository(Protocol):
    async def find_by_id(self, card_id: int) -> Card | None:
        ...

    async def list_by_data_source(
        self,
        *,
        data_source_id: int,
        page: int,
        page_size: int = 8,
    ) -> Dict[str, List[Card] | Dict[str, int]]:
        ...

    async def search(
        self,
        *,
        q: Optional[str] = None,
        difficulty: Optional[str] = None,
        question_type: Optional[str] = None,
        topic_id: Optional[int] = None,
        data_source_id: Optional[int] = None,
        page: int = 1,
        page_size: int = 8,
    ) -> Dict[str, List[Card] | Dict[str, int]]:
        ...
