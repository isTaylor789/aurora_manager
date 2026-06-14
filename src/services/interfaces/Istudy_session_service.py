from typing import Dict, List, Protocol

from src.dto.study_session_dtos import (
    StartSessionDTO,
    StudySessionResponseDTO,
    UpdateSessionStatsDTO,
)


class IStudySessionService(Protocol):
    async def start_session(self, dto: StartSessionDTO) -> StudySessionResponseDTO:
        ...

    async def update_stats(
        self, session_id: int, dto: UpdateSessionStatsDTO
    ) -> StudySessionResponseDTO:
        ...

    async def list_by_data_source(
        self, *, data_source_id: int, page: int = 1
    ) -> Dict[str, List[StudySessionResponseDTO] | Dict[str, int]]:
        ...

    async def get_by_id(self, session_id: int) -> StudySessionResponseDTO:
        ...

    async def delete(self, session_id: int) -> str:
        ...
