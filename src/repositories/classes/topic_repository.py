from typing import Dict, List, Optional

from sqlalchemy import select, func
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.topic import Topic
from src.helpers.pagination_template import build_pagination_meta
from src.repositories.interfaces.Itopic_repository import ITopicRepository


class TopicRepository(ITopicRepository):
    def __init__(self, session_factory):
        self._session_factory = session_factory

    async def create(self, *, subject_id: int, name: str) -> Topic:
        async with self._session_factory() as session:  # type AsyncSession
            topic = Topic(subject_id=subject_id, name=name)
            session.add(topic)
            await session.commit()
            await session.refresh(topic)

            if not topic:
                raise RuntimeError("Topic was not persisted")

            return topic

    async def find_by_id(self, topic_id: int) -> Topic | None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(Topic).where(Topic.id == topic_id)
            result = await session.execute(stmt)

            if not result:
                raise RuntimeError("Error executing query to find topic by ID")
            
            return result.scalar_one_or_none()

    async def find_by_id_with_subject(self, topic_id: int) -> Topic | None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = (
                select(Topic)
                .options(joinedload(Topic.subject))
                .where(Topic.id == topic_id)
            )
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def list_by_filters(
        self,
        *,
        page: int,
        page_size: int = 8,
        subject_id: Optional[int] = None,
    ) -> Dict[str, List[Topic] | Dict[str, int]]:
        async with self._session_factory() as session:  # type AsyncSession
            # ── construir query base ──
            base_query = select(Topic)

            if subject_id is not None:
                base_query = base_query.where(Topic.subject_id == subject_id)

            # ── contar total ──
            count_stmt = select(func.count()).select_from(base_query.subquery())
            count_result = await session.execute(count_stmt)
            total_items = count_result.scalar()

            # Pattern result: validar que existen registros
            if total_items is None or total_items == 0:
                return {"registers": [], "metadata": {}}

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
            stmt = base_query.order_by(Topic.created_at.desc()).offset(offset).limit(page_size)
            result = await session.execute(stmt)
            items = list(result.scalars().all())

            # Pattern result: validar que se obtuvieron registros
            if not items:
                raise ValueError(f"No topics found for page {page}")

            return {
                "registers": items,
                "metadata": metadata,
            }

    async def update(self, topic: Topic, **kwargs) -> Topic:
        async with self._session_factory() as session:  # type AsyncSession
            session.add(topic)
            for key, value in kwargs.items():
                if hasattr(topic, key):
                    setattr(topic, key, value)
            await session.commit()
            await session.refresh(topic)

            if not topic:
                raise RuntimeError("Topic update failed at persistence layer")

            return topic

    async def delete(self, topic_id: int) -> None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(Topic).where(Topic.id == topic_id)
            result = await session.execute(stmt)
            topic = result.scalar_one_or_none()

            if not topic:
                raise ValueError(f"No existe un tema con el ID '{topic_id}'")

            await session.delete(topic)
            await session.commit()
