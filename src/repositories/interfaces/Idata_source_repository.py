from typing import Dict, List, Optional, Protocol

from src.entities.data_source import DataSource


class IDataSourceRepository(Protocol):
    async def find_by_id(self, data_source_id: int) -> DataSource | None:
        ...

    async def find_by_id_with_topic(self, data_source_id: int) -> DataSource | None:
        ...

    async def find_by_id_and_user(
        self, data_source_id: int, user_id: int
    ) -> DataSource | None:
        ...

    async def list_by_user(
        self, *, user_id: int, page: int, page_size: int = 8
    ) -> Dict[str, List[DataSource] | Dict[str, int]]:
        ...

    async def update(self, data_source: DataSource, **kwargs) -> DataSource:
        ...

    async def delete(self, data_source_id: int) -> None:
        ...
