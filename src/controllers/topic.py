from fastapi import APIRouter, Depends, status

from src.conf.container import container
from src.dto.topic_dtos import (
    CreateTopicDTO,
    TopicIdDTO,
    TopicListRouteDTO,
    UpdateTopicDTO,
    DeleteResponseDTO,
)
from src.mappers.response_mappers import (
    to_created_response,
    to_response_with_meta,
    to_success_response,
)
from src.middlewares.validation_middleware import create_validation_dependency

router = APIRouter(
    prefix="/api/v1/topics",
    tags=["Topics"],
)


@router.post(
    "/create",
    status_code=status.HTTP_201_CREATED,
    summary="Create a new topic",
    description="Creates a topic inside a subject. Validates the subject belongs to the user.",
)
async def create_topic(
    dto: CreateTopicDTO = Depends(
        create_validation_dependency(CreateTopicDTO, "body")
    ),
):
    topic = await container.topic_service.create(
        subject_id=dto.subject_id,
        name=dto.name,
    )

    return to_created_response(
        data=topic,
        message="Topic created successfully",
    )


@router.get(
    "/list/subject/{subject}/page/{page}",
    status_code=status.HTTP_200_OK,
    summary="List paginated topics by subject",
    description="Returns 8 topics per page for a given subject. Params are path-based.",
)
async def list_topics(
    dto: TopicListRouteDTO = Depends(
        create_validation_dependency(TopicListRouteDTO, "route")
    ),
):
    result = await container.topic_service.list_paginated(
        page=dto.page,
        subject_id=dto.subject,
    )

    return to_response_with_meta(
        data={"topics": result["registers"]},
        meta=result["metadata"],
        message="Topics retrieved successfully",
    )


@router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Get topic detail",
    description="Returns topic details",
)
async def get_topic(
    dto: TopicIdDTO = Depends(
        create_validation_dependency(TopicIdDTO, "route")
    ),
):
    topic = await container.topic_service.get_by_id(
        topic_id=dto.id,
    )

    return to_success_response(
        data=topic,
        message="Topic retrieved successfully",
    )


@router.put(
    "/update",
    status_code=status.HTTP_200_OK,
    summary="Update a topic",
    description="Updates topic fields after verifying ownership.",
)
async def update_topic(
    body: UpdateTopicDTO = Depends(
        create_validation_dependency(UpdateTopicDTO, "body")
    ),
):
    updated = await container.topic_service.update(
        topic_id=body.id,
        name=body.name,
    )

    return to_success_response(
        data=updated,
        message="Topic updated successfully",
    )


@router.delete(
    "/{id}/delete",
    status_code=status.HTTP_200_OK,
    summary="Delete a topic",
    description="Deletes a topic after verifying the user owns the parent subject.",
)
async def delete_topic(
    dto: TopicIdDTO = Depends(
        create_validation_dependency(TopicIdDTO, "route")
    ),
):
    message = await container.topic_service.delete(
        topic_id=dto.id
    )

    response = DeleteResponseDTO(message=message)

    return to_success_response(
        data=response,
        message=message,
    )
