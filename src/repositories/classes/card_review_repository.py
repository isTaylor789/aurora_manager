from typing import Dict, List, Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.card_review import CardReview
from src.helpers.pagination_template import build_pagination_meta
from src.repositories.interfaces.Icard_review_repository import (
    ICardReviewRepository,
)


class CardReviewRepository(ICardReviewRepository):
    def __init__(self, session_factory):
        self._session_factory = session_factory

    async def create(
        self, *, session_id: int, card_id: int, user_id: int, grade: str, result: str
    ) -> CardReview:
        """Crea un nuevo registro de review (append-only, no se actualiza nunca)."""
        async with self._session_factory() as session:  # type AsyncSession
            review = CardReview(
                session_id=session_id,
                card_id=card_id,
                user_id=user_id,
                grade=grade,
                result=result,
            )
            session.add(review)
            await session.commit()
            await session.refresh(review)

            if not review.id:
                raise RuntimeError("CardReview creation failed at persistence layer")

            return review

    async def list_by_session(
        self,
        *,
        session_id: int,
        grade: Optional[str] = None,
        result: Optional[str] = None,
        page: int = 1,
        page_size: int = 8,
    ) -> Dict[str, List[CardReview] | Dict[str, int]]:
        """Lista reviews de una sesión con filtros opcionales por grade y/o result."""
        async with self._session_factory() as session:  # type AsyncSession
            # ── construir query base ──
            base_query = select(CardReview).where(
                CardReview.session_id == session_id
            )

            # ── aplicar filtros opcionales ──
            if grade:
                base_query = base_query.where(CardReview.grade == grade)
            if result:
                base_query = base_query.where(CardReview.result == result)

            # ── contar total con los mismos filtros ──
            count_stmt = select(func.count()).select_from(base_query.subquery())
            count_result = await session.execute(count_stmt)
            total_items = count_result.scalar()

            if total_items is None or total_items == 0:
                raise ValueError(
                    f"No se encontraron reviews para la sesión ID {session_id}"
                    + (f" con grade '{grade}'" if grade else "")
                    + (f" y result '{result}'" if result else "")
                )

            # ── metadata de paginación ──
            metadata = build_pagination_meta(
                page=page,
                page_size=page_size,
                total_items=total_items,
            )

            if page > metadata["total_pages"]:
                raise ValueError(
                    f"Page {page} exceeds total pages {metadata['total_pages']}"
                )

            # ── offset y consulta final ──
            offset = (page - 1) * page_size
            stmt = (
                base_query.order_by(CardReview.created_at.asc())
                .offset(offset)
                .limit(page_size)
            )
            result = await session.execute(stmt)
            items = list(result.scalars().all())

            if not items:
                raise ValueError(f"No card reviews found for page {page}")

            return {
                "registers": items,
                "metadata": metadata,
            }
