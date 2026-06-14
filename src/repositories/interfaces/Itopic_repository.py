from typing import Dict, List, Optional, Protocol

from src.entities.topic import Topic


class ITopicRepository(Protocol):
    async def create(self, *, subject_id: int, name: str) -> Topic:
        ...

    async def find_by_id(self, topic_id: int) -> Topic | None:
        ...

    async def find_by_id_with_subject(self, topic_id: int) -> Topic | None:
        ...

    async def list_by_filters(
        self,
        *,
        page: int,
        page_size: int = 8,
        subject_id: Optional[int] = None,
    ) -> Dict[str, List[Topic] | Dict[str, int]]:
        ...

    async def update(self, topic: Topic, **kwargs) -> Topic:
        ...

    async def delete(self, topic_id: int) -> None:
        ...
