from typing import Dict, List, Optional

from sqlalchemy import select, func
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.data_source import DataSource
from src.helpers.pagination_template import build_pagination_meta
from src.repositories.interfaces.Idata_source_repository import IDataSourceRepository


class DataSourceRepository(IDataSourceRepository):
    def __init__(self, session_factory):
        self._session_factory = session_factory

    async def find_by_id(self, data_source_id: int) -> DataSource | None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(DataSource).where(DataSource.id == data_source_id)
            result = await session.execute(stmt)
            data_source = result.scalar_one_or_none()

            if data_source is None:
                raise ValueError(
                    f"No existe un documento fuente con el ID '{data_source_id}'"
                )

            return data_source

    async def find_by_id_with_topic(self, data_source_id: int) -> DataSource | None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = (
                select(DataSource)
                .options(
                    joinedload(DataSource.topic).joinedload(
                        DataSource.topic.property.mapper.class_.subject
                    )
                )
                .where(DataSource.id == data_source_id)
            )
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def find_by_id_and_user(
        self, data_source_id: int, user_id: int
    ) -> DataSource | None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(DataSource).where(
                DataSource.id == data_source_id, DataSource.user_id == user_id
            )
            result = await session.execute(stmt)
            data_source = result.scalar_one_or_none()

            if data_source is None:
                raise ValueError(
                    f"No existe un documento fuente con el ID '{data_source_id}' para el usuario con ID '{user_id}'"
                )
            return data_source

    async def list_by_user(
        self, *, user_id: int, page: int, page_size: int = 8
    ) -> Dict[str, List[DataSource] | Dict[str, int]]:
        async with self._session_factory() as session:  # type AsyncSession
            # ── contar total ──
            count_stmt = (
                select(func.count())
                .select_from(DataSource)
                .where(DataSource.user_id == user_id)
            )
            count_result = await session.execute(count_stmt)
            total_items = count_result.scalar()

            # Pattern result: validar que existen registros
            if total_items is None:
                raise ValueError(f"No records found for user with ID {user_id}")

            if total_items == 0:
                raise ValueError(f"User with ID {user_id} has no data sources")

            # ── construir metadata de paginación ──
            metadata = build_pagination_meta(
                page=page,
                page_size=page_size,
                total_items=total_items,
            )

            # Pattern result: validar que la página solicitada no excede el total
            if page > metadata["total_pages"]:
                raise ValueError(
                    f"Page {page} exceeds total pages {metadata['total_pages']}"
                )

            # ── calcular offset y consultar ──
            offset = (page - 1) * page_size
            stmt = (
                select(DataSource)
                .where(DataSource.user_id == user_id)
                .order_by(DataSource.created_at.asc())
                .offset(offset)
                .limit(page_size)
            )
            result = await session.execute(stmt)
            items = list(result.scalars().all())

            # Pattern result: validar que se obtuvieron registros
            if not items:
                raise ValueError(f"No data sources found for page {page}")

            return {
                "registers": items,
                "metadata": metadata,
            }

    async def update(self, data_source: DataSource, **kwargs) -> DataSource:
        async with self._session_factory() as session:  # type AsyncSession
            session.add(data_source)
            for key, value in kwargs.items():
                if hasattr(data_source, key):
                    setattr(data_source, key, value)
            await session.commit()
            await session.refresh(data_source)

            if not data_source.id:
                raise RuntimeError("DataSource update failed at persistence layer")

            return data_source

    async def delete(self, data_source_id: int) -> None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(DataSource).where(DataSource.id == data_source_id)
            result = await session.execute(stmt)
            data_source = result.scalar_one_or_none()

            if not data_source:
                raise ValueError(
                    f"No founded register with data source ID: '{data_source_id}'"
                )

            await session.delete(data_source)
            await session.commit()
