from sqlalchemy import ForeignKey, Integer, String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.conf.db import Base
from src.entities.enums.study_sessions import CardReviewGrade, CardReviewResult


class CardReview(Base):
    __tablename__ = "card_reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("study_sessions.id", ondelete="CASCADE"), nullable=False
    )
    card_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("cards.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    grade: Mapped[str] = mapped_column(
        String(10), nullable=False, default=CardReviewGrade.GOOD.value
    )
    result: Mapped[str] = mapped_column(
        String(10), nullable=False, default=CardReviewResult.CORRECT.value
    )

    created_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relaciones
    session = relationship("StudySession", back_populates="reviews")
    card = relationship("Card", backref="reviews")
    user = relationship("User", backref="reviews")
