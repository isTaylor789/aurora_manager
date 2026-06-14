from typing import Dict, List, Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.card import Card
from src.helpers.pagination_template import build_pagination_meta
from src.repositories.interfaces.Icard_repository import ICardRepository

# Mapeo para búsqueda sin acentos vía translate() de PostgreSQL
_ACCENTED = "áéíóúüñÁÉÍÓÚÜÑàèìòùÀÈÌÒÙâêîôûÂÊÎÔÛäëïöüÄËÏÖÜ"
_UNACCENTED = "aeiouunAEIOUUNaeiouAEIOUaeiouAEIOUaeiouAEIOU"


def _unaccent(column):
    """Envuelve una columna con translate() de PostgreSQL para quitar acentos."""
    return func.translate(column, _ACCENTED, _UNACCENTED)


class CardRepository(ICardRepository):
    def __init__(self, session_factory):
        self._session_factory = session_factory

    async def find_by_id(self, card_id: int) -> Card | None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(Card).where(Card.id == card_id)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def list_by_data_source(
        self,
        *,
        data_source_id: int,
        page: int,
        page_size: int = 8,
    ) -> Dict[str, List[Card] | Dict[str, int]]:
        async with self._session_factory() as session:  # type AsyncSession
            # ── contar total ──
            count_stmt = (
                select(func.count())
                .select_from(Card)
                .where(Card.data_source_id == data_source_id)
            )
            count_result = await session.execute(count_stmt)
            total_items = count_result.scalar()

            if total_items is None or total_items == 0:
                return {"registers": [], "metadata": {}}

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
                select(Card)
                .where(Card.data_source_id == data_source_id)
                .order_by(Card.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
            result = await session.execute(stmt)
            items = list(result.scalars().all())

            if not items:
                raise ValueError(f"No cards found for page {page}")

            return {
                "registers": items,
                "metadata": metadata,
            }

    async def search(
        self,
        *,
        q: Optional[str] = None,
        difficulty: Optional[str] = None,
        question_type: Optional[str] = None,
        topic_id: Optional[int] = None,
        data_source_id: Optional[int] = None,
        page: int = 1,
        page_size: int = 8,
    ) -> Dict[str, List[Card] | Dict[str, int]]:
        async with self._session_factory() as session:  # type AsyncSession
            # ── construir WHERE dinámico ──
            filters = []

            if difficulty is not None:
                filters.append(Card.difficulty == difficulty)
            if question_type is not None:
                filters.append(Card.question_type == question_type)
            if topic_id is not None:
                filters.append(Card.topic_id == topic_id)
            if data_source_id is not None:
                filters.append(Card.data_source_id == data_source_id)
            if q is not None:
                q_normalized = q.translate(
                    str.maketrans(_ACCENTED, _UNACCENTED)
                )
                filters.append(
                    _unaccent(Card.question).ilike(f"%{q_normalized}%")
                )

            # ── contar total ──
            count_stmt = select(func.count()).select_from(Card)
            if filters:
                count_stmt = count_stmt.where(*filters)
            count_result = await session.execute(count_stmt)
            total_items = count_result.scalar()

            if total_items is None or total_items == 0:
                return {"registers": [], "metadata": {}}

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
                select(Card)
                .order_by(Card.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
            if filters:
                stmt = stmt.where(*filters)
            result = await session.execute(stmt)
            items = list(result.scalars().all())

            if not items:
                raise ValueError(f"No cards found for page {page}")

            return {
                "registers": items,
                "metadata": metadata,
            }
