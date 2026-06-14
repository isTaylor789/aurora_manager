from src.dto.study_session_dtos import (
    StartSessionDTO,
    StudySessionResponseDTO,
    UpdateSessionStatsDTO,
)
from src.repositories.interfaces.Istudy_session_repository import (
    IStudySessionRepository,
)
from src.services.interfaces.Istudy_session_service import IStudySessionService
from typing import Dict, List


class StudySessionService(IStudySessionService):
    def __init__(self, study_session_repository: IStudySessionRepository):
        self._repository = study_session_repository

    async def start_session(self, dto: StartSessionDTO) -> StudySessionResponseDTO:
        # Si el usuario envió explícitamente "PARTIAL", respetarlo.
        # Si no envió status o mandó cualquier otra cosa → STARTED.
        status = dto.status if dto.status == "PARTIAL" else "STARTED"

        session = await self._repository.create(
            user_id=dto.user_id,
            data_source_id=dto.data_source_id,
            status=status,
        )

        return StudySessionResponseDTO.model_validate(session)

    async def update_stats(
        self, session_id: int, dto: UpdateSessionStatsDTO
    ) -> StudySessionResponseDTO:
        session = await self._repository.find_by_id(session_id)

        if not session:
            raise ValueError(
                f"No existe una sesión de estudio con el ID '{session_id}'"
            )

        # Solo COMPLETED o ABANDONED disparan la actualización
        updated = await self._repository.update_stats(
            session,
            status=dto.status,
            stats=dto.stats.model_dump(),
        )

        return StudySessionResponseDTO.model_validate(updated)

    async def list_by_data_source(
        self, *, data_source_id: int, page: int = 1
    ) -> Dict[str, List[StudySessionResponseDTO] | Dict[str, int]]:
        """Lista sesiones de estudio paginadas por data_source."""
        result = await self._repository.list_by_data_source(
            data_source_id=data_source_id, page=page
        )

        sessions_dto = [
            StudySessionResponseDTO.model_validate(s) for s in result["registers"]
        ]

        return {
            "registers": sessions_dto,
            "metadata": result["metadata"],
        }

    async def get_by_id(self, session_id: int) -> StudySessionResponseDTO:
        """Obtiene una sesión de estudio por su ID."""
        session = await self._repository.find_by_id(session_id)

        if not session:
            raise ValueError(
                f"No existe una sesión de estudio con el ID '{session_id}'"
            )

        return StudySessionResponseDTO.model_validate(session)

    async def delete(self, session_id: int) -> str:
        """Elimina una sesión de estudio por su ID."""
        await self._repository.delete(session_id)
        return "Sesión de estudio eliminada correctamente"
