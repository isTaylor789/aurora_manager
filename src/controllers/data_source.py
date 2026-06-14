from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse

from src.conf.container import container
from src.dto.data_source_dtos import (
    DataSourceResponseDTO,
    UpdateDataSourceNameDTO,
    RouteIdDTO,
    DeleteDTO,
    DeleteResponseDTO,
    ListDTO
)
from src.mappers.response_mappers import to_response_with_meta, to_success_response
from src.middlewares.validation_middleware import create_validation_dependency

router = APIRouter(
    prefix="/api/v1/data-sources",
    tags=["Data Sources"],
)


@router.get(
    "/list/user/{user_id}/page/{page}",
    status_code=status.HTTP_200_OK,
    summary="List paginated data sources",
    description="Returns 8 data sources per page. The `status` field is never exposed.",
)
async def list_data_sources(
    dto: ListDTO = Depends(
        create_validation_dependency(ListDTO, "route")
    ),
):
    result = await container.data_source_service.list_paginated(
        user_id=dto.user_id, page=dto.page
    )

    return to_response_with_meta(
        data={"data_sources": result["registers"]},
        meta=result["metadata"],
        message="Data sources retrieved successfully",
    )


@router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Get data source detail",
    description="Returns data source details. Supports optional populate of the associated Topic/Subject hierarchy.",
)
async def get_data_source(
    route: RouteIdDTO = Depends(
        create_validation_dependency(RouteIdDTO, "route")
    ),
):
    data_source = await container.data_source_service.get_by_id(
        data_source_id=route.id,
    )

    data_source = DataSourceResponseDTO.model_validate(data_source)

    return to_success_response(
        data=data_source,
        message="Data source retrieved successfully",
    )


@router.put(
    "/{id}/update-name",
    status_code=status.HTTP_200_OK,
    summary="Update data source file name",
    description="Only the `file_name` field can be updated. Any other field is ignored.",
)
async def update_data_source_name(
    route: RouteIdDTO = Depends(
        create_validation_dependency(RouteIdDTO, "route")
    ),
    body: UpdateDataSourceNameDTO = Depends(
        create_validation_dependency(UpdateDataSourceNameDTO, "body")
    ),
):
    updated = await container.data_source_service.update_name(
        data_source_id=route.id,
        user_id=body.user_id,
        file_name=body.file_name,
    )

    response = DataSourceResponseDTO.model_validate(updated)

    return to_success_response(
        data=response,
        message="Data source name updated successfully",
    )


@router.get(
    "/{id}/download",
    status_code=status.HTTP_200_OK,
    summary="Download PDF file from SeaweedFS",
    description="Streams the PDF file directly from storage without saving to disk.",
)
async def download_data_source(
    route: RouteIdDTO = Depends(
        create_validation_dependency(RouteIdDTO, "route")
    ),
):
    file_bytes, file_name = await container.data_source_service.download_file(
        data_source_id=route.id,
    )

    return StreamingResponse(
        iter([file_bytes]),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{file_name}"'
        },
    )


@router.delete(
    "/delete",
    status_code=status.HTTP_200_OK,
    summary="Delete a data source",
    description="Hard deletes the data source and all associated Anki cards via cascade.",
)
async def delete_data_source(
    dto: DeleteDTO = Depends(
        create_validation_dependency(DeleteDTO, "body")
    )
):
    message = await container.data_source_service.delete(
        data_source_id=dto.id, user_id=dto.user_id
    )

    response = DeleteResponseDTO(message=message)

    return to_success_response(
        data=response,
        message=message,
    )
