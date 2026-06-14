from fastapi import APIRouter, Depends, status

from src.conf.container import container
from src.dto.subject_dtos import (
    CreateSubjectDTO,
    PaginationRouteDTO,
    RouteIdDTO,
    StandardDeleteResponseDTO,
    UpdateSubjectDTO,
    DeleteDTO,
)
from src.mappers.response_mappers import (
    to_created_response,
    to_response_with_meta,
    to_success_response,
)
from src.middlewares.validation_middleware import create_validation_dependency

router = APIRouter(
    prefix="/api/v1/subjects",
    tags=["Subjects"],
)


@router.post(
    "/create",
    status_code=status.HTTP_201_CREATED,
    summary="Create a new subject",
    description="Creates a subject linked to the authenticated user",
)
async def create_subject(
    dto: CreateSubjectDTO = Depends(
        create_validation_dependency(CreateSubjectDTO, "body")
    ),
):
    subject = await container.subject_service.create(
        user_id=dto.user_id,
        name=dto.name,
        description=dto.description,
    )

    return to_created_response(
        data=subject,
        message="Subject created successfully",
    )


@router.get(
    "/list/user/{user_id}/page/{page}",
    status_code=status.HTTP_200_OK,
    summary="List paginated subjects",
    description="Returns 8 subjects per page with pagination metadata",
)
async def list_subjects(
    dto: PaginationRouteDTO = Depends(
        create_validation_dependency(PaginationRouteDTO, "route")
    ),
):
    result = await container.subject_service.list_paginated(
        user_id=dto.user_id, page=dto.page
    )

    return to_response_with_meta(
        data={"subjects": result["registers"]},
        meta=result["metadata"],
        message="Subjects retrieved successfully",
    )


@router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Get subject detail",
    description="Returns subject details if it belongs to the authenticated user",
)
async def get_subject(
    dto: RouteIdDTO = Depends(
        create_validation_dependency(RouteIdDTO, "route")
    ),
):
    subject = await container.subject_service.get_by_id(subject_id=dto.id)

    return to_success_response(
        data=subject,
        message="Subject retrieved successfully",
    )


@router.put(
    "/{id}/update",
    status_code=status.HTTP_200_OK,
    summary="Update a subject",
    description="Updates subject fields. Empty name is rejected by DTO validation.",
)
async def update_subject(
    id_dto: RouteIdDTO = Depends(
        create_validation_dependency(RouteIdDTO, "route")
    ),
    body: UpdateSubjectDTO = Depends(
        create_validation_dependency(UpdateSubjectDTO, "body")
    ),
):
    updated = await container.subject_service.update(
        subject_id=id_dto.id,
        user_id=body.user_id,
        name=body.name,
        description=body.description,
    )

    return to_success_response(
        data=updated,
        message="Subject updated successfully",
    )


@router.delete(
    "/delete",
    status_code=status.HTTP_200_OK,
    summary="Delete a subject",
    description="Deletes a subject and all its associated topics (cascade)",
)
async def delete_subject(
    dto: DeleteDTO = Depends(
        create_validation_dependency(DeleteDTO, "body")
    )
):
    message = await container.subject_service.delete(
        subject_id=dto.id, user_id=dto.user_id
    )

    response = StandardDeleteResponseDTO(message=message)

    return to_success_response(
        data=response,
        message=message,
    )
