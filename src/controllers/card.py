from fastapi import APIRouter, Depends, status

from src.conf.container import container
from src.dto.card_dtos import (
    CardIdDTO,
    CardListByDataSourceDTO,
    CardSearchDTO,
)
from src.mappers.response_mappers import to_response_with_meta, to_success_response
from src.middlewares.validation_middleware import create_validation_dependency

router = APIRouter(
    prefix="/api/v1/cards",
    tags=["Cards"],
)


@router.get(
    "/search",
    status_code=status.HTTP_200_OK,
    summary="Search and filter cards",
    description=(
        "Search cards by text in question, difficulty, type, topic, or data source. "
        "All parameters are optional. Returns 8 cards per page."
    ),
)
async def search_cards(
    dto: CardSearchDTO = Depends(
        create_validation_dependency(CardSearchDTO, "query")
    ),
):
    result = await container.card_service.search(
        q=dto.q,
        difficulty=dto.difficulty,
        question_type=dto.question_type,
        topic_id=dto.topic_id,
        data_source_id=dto.data_source_id,
        page=dto.page,
    )

    return to_response_with_meta(
        data={"cards": result["registers"]},
        meta=result["metadata"],
        message="Cards retrieved successfully",
    )


@router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Get card detail",
    description="Returns a single card by its ID.",
)
async def get_card(
    dto: CardIdDTO = Depends(
        create_validation_dependency(CardIdDTO, "route")
    ),
):
    card = await container.card_service.get_by_id(
        card_id=dto.id,
    )

    return to_success_response(
        data=card,
        message="Card retrieved successfully",
    )


@router.get(
    "/list/data-source/{data_source_id}/page/{page}",
    status_code=status.HTTP_200_OK,
    summary="List paginated cards by data source",
    description="Returns 8 cards per page for a given data source.",
)
async def list_cards_by_data_source(
    dto: CardListByDataSourceDTO = Depends(
        create_validation_dependency(CardListByDataSourceDTO, "route")
    ),
):
    result = await container.card_service.list_by_data_source(
        data_source_id=dto.data_source_id,
        page=dto.page,
    )

    return to_response_with_meta(
        data={"cards": result["registers"]},
        meta=result["metadata"],
        message="Cards retrieved successfully",
    )
