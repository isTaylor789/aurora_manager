from typing import Dict, List, Protocol

from src.entities.study_session import StudySession


class IStudySessionRepository(Protocol):
    async def create(
        self, *, user_id: int, data_source_id: int, status: str
    ) -> StudySession:
        ...

    async def find_by_id(self, session_id: int) -> StudySession | None:
        ...

    async def list_by_data_source(
        self, *, data_source_id: int, page: int, page_size: int = 8
    ) -> Dict[str, List[StudySession] | Dict[str, int]]:
        ...

    async def update_stats(
        self, session: StudySession, *, status: str, stats: dict
    ) -> StudySession:
        ...

    async def delete(self, session_id: int) -> None:
        ...
