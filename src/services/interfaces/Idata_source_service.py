from typing import Dict, List, Optional, Protocol

from src.dto.data_source_dtos import (
    DataSourceResponseDTO,
)


from typing import Dict, List, Optional, Protocol, Tuple

from src.dto.data_source_dtos import (
    DataSourceResponseDTO,
)


class IDataSourceService(Protocol):
    async def get_by_id(
        self,
        data_source_id: int,
    ) -> DataSourceResponseDTO:
        ...

    async def list_paginated(
        self,
        *,
        user_id: int,
        page: int = 1,
        page_size: int = 8,
    ) -> Dict[str, List[DataSourceResponseDTO] | Dict[str, int]]:
        ...

    async def update_name(
        self,
        *,
        data_source_id: int,
        user_id: int,
        file_name: str,
    ) -> DataSourceResponseDTO:
        ...

    async def delete(self, *, data_source_id: int, user_id: int) -> str:
        ...

    async def download_file(self, *, data_source_id: int) -> Tuple[bytes, str]:
        ...
