from typing import Dict, List

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.study_session import StudySession
from src.helpers.pagination_template import build_pagination_meta
from src.repositories.interfaces.Istudy_session_repository import (
    IStudySessionRepository,
)


class StudySessionRepository(IStudySessionRepository):
    def __init__(self, session_factory):
        self._session_factory = session_factory

    async def create(
        self, *, user_id: int, data_source_id: int, status: str
    ) -> StudySession:
        async with self._session_factory() as session:  # type AsyncSession
            study_session = StudySession(
                user_id=user_id,
                data_source_id=data_source_id,
                status=status,
            )
            session.add(study_session)
            await session.commit()
            await session.refresh(study_session)

            if not study_session.id:
                raise RuntimeError("StudySession creation failed at persistence layer")

            return study_session

    async def find_by_id(self, session_id: int) -> StudySession | None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(StudySession).where(StudySession.id == session_id)
            result = await session.execute(stmt)
            
            if not result:
                raise RecursionError("Consult not found")

            return result.scalar_one_or_none()

    async def update_stats(
        self, session: StudySession, *, status: str, stats: dict
    ) -> StudySession:
        async with self._session_factory() as session_db:  # type AsyncSession
            session_db.add(session)

            # PARTIAL → solo se guardan las stats, NO se toca el status
            if status != "PARTIAL":
                session.status = status

            session.stats = stats
            await session_db.commit()
            await session_db.refresh(session)

            if not session.id:
                raise RuntimeError(
                    "StudySession update failed at persistence layer"
                )

            return session

    async def list_by_data_source(
        self, *, data_source_id: int, page: int, page_size: int = 8
    ) -> Dict[str, List[StudySession] | Dict[str, int]]:
        async with self._session_factory() as session:  # type AsyncSession
            # ── contar total de sesiones para este data source ──
            count_stmt = (
                select(func.count())
                .select_from(StudySession)
                .where(StudySession.data_source_id == data_source_id)
            )
            count_result = await session.execute(count_stmt)
            total_items = count_result.scalar()

            if total_items is None:
                raise ValueError(
                    f"No records found for data source ID {data_source_id}"
                )

            if total_items == 0:
                raise ValueError(
                    f"Data source with ID {data_source_id} has no study sessions"
                )

            # ── construir metadata de paginación ──
            metadata = build_pagination_meta(
                page=page,
                page_size=page_size,
                total_items=total_items,
            )

            if page > metadata["total_pages"]:
                raise ValueError(
                    f"Page {page} exceeds total pages {metadata['total_pages']}"
                )

            # ── calcular offset y consultar ──
            offset = (page - 1) * page_size
            stmt = (
                select(StudySession)
                .where(StudySession.data_source_id == data_source_id)
                .order_by(StudySession.created_at.asc())
                .offset(offset)
                .limit(page_size)
            )
            result = await session.execute(stmt)
            items = list(result.scalars().all())

            if not items:
                raise ValueError(f"No study sessions found for page {page}")

            return {
                "registers": items,
                "metadata": metadata,
            }

    async def delete(self, session_id: int) -> None:
        async with self._session_factory() as session_db:  # type AsyncSession
            stmt = select(StudySession).where(StudySession.id == session_id)
            result = await session_db.execute(stmt)
            study_session = result.scalar_one_or_none()

            if not study_session:
                raise ValueError(
                    f"No existe una sesión de estudio con el ID '{session_id}'"
                )

            await session_db.delete(study_session)
            await session_db.commit()
