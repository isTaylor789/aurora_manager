from typing import Dict, List

from fastapi import APIRouter, Depends, status

from src.conf.container import container
from src.dto.study_session_dtos import (
    ListByDataSourceDTO,
    RouteSessionIdDTO,
    StartSessionDTO,
    StudySessionResponseDTO,
    UpdateSessionStatsDTO,
)
from src.mappers.response_mappers import (
    to_created_response,
    to_response_with_meta,
    to_success_response,
)
from src.middlewares.validation_middleware import create_validation_dependency

router = APIRouter(
    prefix="/api/v1/study-sessions",
    tags=["Study Sessions"],
)


@router.post(
    "/start",
    status_code=status.HTTP_201_CREATED,
    summary="Start a new study session",
    description="Creates a study session for a given user and data source. "
    "If `status` is sent as `PARTIAL`, the session starts in partial mode. "
    "Otherwise defaults to `STARTED`.",
)
async def start_session(
    body: StartSessionDTO = Depends(
        create_validation_dependency(StartSessionDTO, "body")
    ),
):
    """Crea una nueva sesión de estudio. Si no se envía status, arranca como STARTED."""
    session = await container.study_session_service.start_session(dto=body)

    return to_created_response(
        data=session,
        message="Sesión de estudio iniciada correctamente",
    )


@router.get(
    "/source/{data_source_id}/page/{page}",
    status_code=status.HTTP_200_OK,
    summary="List study sessions by data source",
    description="Returns 8 study sessions per page for a given data source.",
)
async def list_study_sessions(
    dto: ListByDataSourceDTO = Depends(
        create_validation_dependency(ListByDataSourceDTO, "route")
    ),
):
    """Lista paginada de sesiones de estudio asociadas a un data source."""
    result = await container.study_session_service.list_by_data_source(
        data_source_id=dto.data_source_id,
        page=dto.page,
    )

    return to_response_with_meta(
        data={"study_sessions": result["registers"]},
        meta=result["metadata"],
        message="Sesiones de estudio obtenidas correctamente",
    )


@router.put(
    "/{id}/stats",
    status_code=status.HTTP_200_OK,
    summary="Update session stats and final status",
    description="Updates the session stats and status. "
    "Only `COMPLETED` and `ABANDONED` trigger the update. "
    "If `PARTIAL` is sent, the session is returned unchanged.",
)
async def update_session_stats(
    route: RouteSessionIdDTO = Depends(
        create_validation_dependency(RouteSessionIdDTO, "route")
    ),
    body: UpdateSessionStatsDTO = Depends(
        create_validation_dependency(UpdateSessionStatsDTO, "body")
    ),
):
    """
    Actualiza estadísticas y estado final de una sesión.
    - PARTIAL → no modifica nada, devuelve la sesión tal cual.
    - COMPLETED / ABANDONED → persiste status + stats.
    """
    session = await container.study_session_service.update_stats(
        session_id=route.id,
        dto=body,
    )

    return to_success_response(
        data=session,
        message="Estadísticas de la sesión actualizadas correctamente",
    )


@router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Get study session by ID",
    description="Returns the details of a study session.",
)
async def get_study_session(
    route: RouteSessionIdDTO = Depends(
        create_validation_dependency(RouteSessionIdDTO, "route")
    ),
):
    """Obtiene los detalles de una sesión de estudio por su ID."""
    session = await container.study_session_service.get_by_id(
        session_id=route.id,
    )

    return to_success_response(
        data=session,
        message="Sesión de estudio obtenida correctamente",
    )


@router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a study session",
    description="Hard deletes a study session by its ID.",
)
async def delete_study_session(
    route: RouteSessionIdDTO = Depends(
        create_validation_dependency(RouteSessionIdDTO, "route")
    ),
):
    """Elimina físicamente una sesión de estudio por su ID."""
    message = await container.study_session_service.delete(
        session_id=route.id,
    )

    return to_success_response(
        data={"message": message},
        message=message,
    )
