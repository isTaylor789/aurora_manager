from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ─────────────────────────────── INPUT DTOs ────────────────────────────────

class CreateCardReviewDTO(BaseModel):
    session_id: int = Field(..., gt=0, description="ID de la sesión de estudio")
    card_id: int = Field(..., gt=0, description="ID de la tarjeta respondida")
    user_id: int = Field(..., gt=0, description="ID del usuario")
    grade: str = Field(
        ..., pattern="^(Easy|Medium|Hard)$", description="Dificultad reportada"
    )
    result: str = Field(
        ..., pattern="^(CORRECT|INCORRECT)$", description="Si acertó o falló"
    )


class CardReviewFilterDTO(BaseModel):
    session_id: int = Field(..., gt=0, description="ID de la sesión")
    grade: Optional[str] = Field(
        None, pattern="^(Easy|Medium|Hard)$", description="Filtrar por grade"
    )
    result: Optional[str] = Field(
        None, pattern="^(CORRECT|INCORRECT)$", description="Filtrar por resultado"
    )
    page: int = Field(default=1, ge=1, description="Número de página (default: 1)")


# ────────────────────────────── OUTPUT DTOs ────────────────────────────────

class CardReviewResponseDTO(BaseModel):
    id: int
    session_id: int
    card_id: int
    user_id: int
    grade: str
    result: str
    created_at: datetime

    model_config = {"from_attributes": True}
