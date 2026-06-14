from typing import Dict, List, Optional

from src.dto.card_dtos import CardResponseDTO
from src.repositories.interfaces.Icard_repository import ICardRepository
from src.services.interfaces.Icard_service import ICardService


class CardService(ICardService):
    def __init__(self, card_repository: ICardRepository):
        self._card_repository = card_repository

    async def get_by_id(self, card_id: int) -> CardResponseDTO:
        card = await self._card_repository.find_by_id(card_id)

        if not card:
            raise ValueError("Card not found")

        return CardResponseDTO.model_validate(card)

    async def list_by_data_source(
        self,
        *,
        data_source_id: int,
        page: int = 1,
        page_size: int = 8,
    ) -> Dict[str, List[CardResponseDTO] | Dict[str, int]]:
        result = await self._card_repository.list_by_data_source(
            data_source_id=data_source_id,
            page=page,
            page_size=page_size,
        )

        cards_dto = [
            CardResponseDTO.model_validate(c) for c in result["registers"]
        ]

        return {
            "registers": cards_dto,
            "metadata": result["metadata"],
        }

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
    ) -> Dict[str, List[CardResponseDTO] | Dict[str, int]]:
        result = await self._card_repository.search(
            q=q,
            difficulty=difficulty,
            question_type=question_type,
            topic_id=topic_id,
            data_source_id=data_source_id,
            page=page,
            page_size=page_size,
        )

        cards_dto = [
            CardResponseDTO.model_validate(c) for c in result["registers"]
        ]

        return {
            "registers": cards_dto,
            "metadata": result["metadata"],
        }
