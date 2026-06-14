from typing import Dict, List, Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.subject import Subject
from src.helpers.pagination_template import build_pagination_meta
from src.repositories.interfaces.Isubject_repository import ISubjectRepository


class SubjectRepository(ISubjectRepository):
    def __init__(self, session_factory):
        self._session_factory = session_factory

    async def create(
        self, *, user_id: int, name: str, description: Optional[str] = None
    ) -> Subject:
        async with self._session_factory() as session:  # type AsyncSession
            subject = Subject(user_id=user_id, name=name, description=description)
            session.add(subject)
            await session.commit()
            await session.refresh(subject)

            if not subject.id:
                raise RuntimeError("Subject was not persisted")

            return subject

    async def find_by_id(self, subject_id: int) -> Subject | None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(Subject).where(Subject.id == subject_id)
            result = await session.execute(stmt)
            
            if not result:
                raise RuntimeError("Subject was not founded")
            
            return result.scalar_one_or_none()

    async def find_by_id_and_user(self, subject_id: int, user_id: int) -> Subject | None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(Subject).where(
                Subject.id == subject_id, Subject.user_id == user_id
            )
            result = await session.execute(stmt)

            if not result:
                raise RuntimeError("Subject was not founded")
            
            return result.scalar_one_or_none()

    async def list_by_user(
        self, *, user_id: int, page: int, page_size: int = 8
    ) -> Dict[str, List[Subject] | Dict[str, int]]:
        async with self._session_factory() as session:  # type AsyncSession
            # ── contar total ──
            count_stmt = select(func.count()).select_from(Subject).where(Subject.user_id == user_id)
            count_result = await session.execute(count_stmt)
            total_items = count_result.scalar()

            # Pattern result: validar que existen registros
            if total_items is None:
                raise ValueError(f"No records found for user with ID {user_id}")

            if total_items == 0:
                raise ValueError(f"User with ID {user_id} has no subjects")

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
                select(Subject)
                .where(Subject.user_id == user_id)
                .order_by(Subject.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
            result = await session.execute(stmt)
            items = list(result.scalars().all())

            # Pattern result: validar que se obtuvieron registros
            if not items:
                raise ValueError(f"No subjects found for page {page}")

            return {
                "registers": items,
                "metadata": metadata,
            }

    async def update(self, subject: Subject, **kwargs) -> Subject:
        async with self._session_factory() as session:
            # Usamos merge para acoplar la entidad de forma segura a la nueva sesión asíncrona
            local_subject = await session.merge(subject)
            
            for key, value in kwargs.items():
                if hasattr(local_subject, key):
                    setattr(local_subject, key, value)
                    
            await session.commit()
            await session.refresh(local_subject)
            return local_subject

    async def delete(self, subject_id: int) -> None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(Subject).where(Subject.id == subject_id)
            result = await session.execute(stmt)
            subject = result.scalar_one_or_none()

            if not subject:
                raise ValueError(f"No existe una materia con el ID '{subject_id}'")

            await session.delete(subject)
            await session.commit()
