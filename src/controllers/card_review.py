from fastapi import APIRouter, Depends, status

from src.conf.container import container
from src.dto.card_review_dtos import (
    CardReviewResponseDTO,
    CreateCardReviewDTO,
    CardReviewFilterDTO,
)
from src.dto.study_session_dtos import RouteSessionIdDTO
from src.mappers.response_mappers import (
    to_created_response,
    to_response_with_meta,
    to_success_response,
)
from src.middlewares.validation_middleware import create_validation_dependency

router = APIRouter(
    prefix="/api/v1/card-reviews",
    tags=["Card Reviews"],
)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Create a card review",
    description="Registers a student's response to a card. Append-only — never updated nor deleted.",
)
async def create_card_review(
    body: CreateCardReviewDTO = Depends(
        create_validation_dependency(CreateCardReviewDTO, "body")
    ),
):
    """Registra la respuesta de un usuario a una tarjeta durante una sesión."""
    review = await container.card_review_service.create_review(dto=body)

    return to_created_response(
        data=review,
        message="Respuesta registrada correctamente",
    )


@router.get(
    "/session/{session_id}/filter",
    status_code=status.HTTP_200_OK,
    summary="List card reviews by session with filters",
    description="Returns paginated card reviews for a session. "
    "Optional filters: `grade` (Again/Hard/Good/Easy) and/or `result` (CORRECT/INCORRECT).",
)
async def list_card_reviews(
    route: RouteSessionIdDTO = Depends(
        create_validation_dependency(RouteSessionIdDTO, "route")
    ),
    query: CardReviewFilterDTO = Depends(
        create_validation_dependency(CardReviewFilterDTO, "query")
    ),
):
    """
    Lista paginada de reviews de una sesión.
    - `grade`: filtrar por Again/Hard/Good/Easy (opcional)
    - `result`: filtrar por CORRECT/INCORRECT (opcional)
    - `page`: número de página (default: 1)
    """
    result = await container.card_review_service.list_by_session(
        session_id=route.id,
        grade=query.grade,
        result=query.result,
        page=query.page,
    )

    return to_response_with_meta(
        data={"card_reviews": result["registers"]},
        meta=result["metadata"],
        message="Reviews obtenidas correctamente",
    )
