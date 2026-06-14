from typing import Dict, List, Tuple

from src.dto.data_source_dtos import (
    DataSourceResponseDTO,
)
from src.entities.data_source import DataSource
from src.providers.interfaces.IseaweedFS import ISeaweedFS
from src.repositories.interfaces.IQdrantRepository import IQdrantRepository
from src.repositories.interfaces.Idata_source_repository import IDataSourceRepository
from src.services.interfaces.Idata_source_service import IDataSourceService


class DataSourceService(IDataSourceService):
    def __init__(
        self,
        data_source_repository: IDataSourceRepository,
        seaweed_fs: ISeaweedFS,
        qdrant_repository: IQdrantRepository,
    ):
        self._data_source_repository = data_source_repository
        self._seaweed_fs = seaweed_fs
        self._qdrant_repository = qdrant_repository

    async def get_by_id(
        self,
        data_source_id: int,
    ) -> DataSourceResponseDTO:
        data_source = await self._data_source_repository.find_by_id(
            data_source_id,
        )

        if not data_source:
            raise ValueError("Data source not found")

        dto = DataSourceResponseDTO.model_validate(data_source)

        return dto

    async def list_paginated(
        self,
        *,
        user_id: int,
        page: int = 1,
        page_size: int = 8,
    ) -> Dict[str, List[DataSourceResponseDTO] | Dict[str, int]]:
        # La paginación y metadata se resuelven 100% en el repository
        result = await self._data_source_repository.list_by_user(
            user_id=user_id, page=page, page_size=page_size
        )

        # El service solo orquesta: convierte entidades a DTOs
        data_sources_dto = [
            DataSourceResponseDTO.model_validate(ds) for ds in result["registers"]
        ]

        return {
            "registers": data_sources_dto,
            "metadata": result["metadata"],
        }

    async def update_name(
        self,
        *,
        data_source_id: int,
        user_id: int,
        file_name: str,
    ) -> DataSourceResponseDTO:
        data_source = await self._data_source_repository.find_by_id_and_user(
            data_source_id, user_id
        )

        if not data_source:
            raise ValueError("Data source not found")

        updated = await self._data_source_repository.update(
            data_source, file_name=file_name
        )

        return DataSourceResponseDTO.model_validate(updated)

    async def delete(self, *, data_source_id: int, user_id: int) -> str:
        data_source = await self._data_source_repository.find_by_id_and_user(
            data_source_id, user_id
        )

        if not data_source:
            raise ValueError("Data source not found")

        # Mejorar el return para asegurarnos de que si se elimino el elemento
        await self._data_source_repository.delete(data_source_id)

        # Limpiar vectores en Qdrant asociados a este data source
        self._qdrant_repository.delete_by_data_source(data_source_id=data_source_id)

        return "Documento fuente eliminado correctamente"

    async def download_file(self, *, data_source_id: int) -> Tuple[bytes, str]:
        data_source = await self._data_source_repository.find_by_id(data_source_id)

        if not data_source:
            raise ValueError("Data source not found")

        file_bytes = self._seaweed_fs.get_file(file_path=data_source.file_path)

        return file_bytes, data_source.file_name
