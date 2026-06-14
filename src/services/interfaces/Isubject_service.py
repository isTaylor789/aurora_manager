from typing import Dict, List, Optional, Protocol

from src.dto.subject_dtos import SubjectResponseDTO


class ISubjectService(Protocol):
    async def create(
        self, *, user_id: int, name: str, description: Optional[str] = None
    ) -> SubjectResponseDTO:
        ...

    async def get_by_id(self, subject_id: int) -> SubjectResponseDTO:
        ...

    async def list_paginated(
        self, *, user_id: int, page: int = 1, page_size: int = 8
    ) -> Dict[str, List[SubjectResponseDTO] | Dict[str, int]]:
        ...

    async def update(
        self,
        *,
        subject_id: int,
        user_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> SubjectResponseDTO:
        ...

    async def delete(self, *, subject_id: int, user_id: int) -> str:
        ...
