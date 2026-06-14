from typing import Dict, List, Optional, Protocol

from src.dto.topic_dtos import (
    TopicDetailResponseDTO,
    TopicResponseDTO,
)


class ITopicService(Protocol):
    async def create(
        self, *, subject_id: int, name: str
    ) -> TopicResponseDTO:
        ...

    async def get_by_id(
        self, topic_id: int
    ) -> TopicDetailResponseDTO:
        ...

    async def list_paginated(
        self,
        *,
        page: int = 1,
        page_size: int = 8,
        subject_id: Optional[int] = None,
    ) -> Dict[str, List[TopicResponseDTO] | Dict[str, int]]:
        ...

    async def update(
        self, *, topic_id: int,  name: str
    ) -> TopicResponseDTO:
        ...

    async def delete(self, *, topic_id: int) -> str:
        ...
