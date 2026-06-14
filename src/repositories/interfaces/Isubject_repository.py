from typing import Dict, List, Optional, Protocol

from src.entities.subject import Subject


class ISubjectRepository(Protocol):
    async def create(self, *, user_id: int, name: str, description: Optional[str] = None) -> Subject:
        ...

    async def find_by_id(self, subject_id: int) -> Subject | None:
        ...

    async def find_by_id_and_user(self, subject_id: int, user_id: int) -> Subject | None:
        ...

    async def list_by_user(
        self, *, user_id: int, page: int, page_size: int = 8
    ) -> Dict[str, List[Subject] | Dict[str, int]]:
        ...

    async def update(self, subject: Subject, **kwargs) -> Subject:
        ...

    async def delete(self, subject_id: int) -> None:
        ...
