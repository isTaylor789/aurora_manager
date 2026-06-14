from typing import Dict, List, Optional

from src.dto.card_review_dtos import (
    CardReviewResponseDTO,
    CreateCardReviewDTO,
)
from src.repositories.interfaces.Icard_review_repository import (
    ICardReviewRepository,
)
from src.services.interfaces.Icard_review_service import ICardReviewService


class CardReviewService(ICardReviewService):
    def __init__(self, card_review_repository: ICardReviewRepository):
        self._repository = card_review_repository

    async def create_review(self, dto: CreateCardReviewDTO) -> CardReviewResponseDTO:
        """
        Crea un nuevo registro de respuesta a tarjeta.
        Es append-only — una vez creado no se modifica ni elimina.
        """
        review = await self._repository.create(
            session_id=dto.session_id,
            card_id=dto.card_id,
            user_id=dto.user_id,
            grade=dto.grade,
            result=dto.result,
        )

        return CardReviewResponseDTO.model_validate(review)

    async def list_by_session(
        self,
        *,
        session_id: int,
        grade: Optional[str] = None,
        result: Optional[str] = None,
        page: int = 1,
    ) -> Dict[str, List[CardReviewResponseDTO] | Dict[str, int]]:
        """Lista reviews de una sesión, con filtros opcionales por grade y/o result."""
        result_data = await self._repository.list_by_session(
            session_id=session_id,
            grade=grade,
            result=result,
            page=page,
        )

        reviews_dto = [
            CardReviewResponseDTO.model_validate(r)
            for r in result_data["registers"]
        ]

        return {
            "registers": reviews_dto,
            "metadata": result_data["metadata"],
        }
