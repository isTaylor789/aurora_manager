from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


# ─────────────────────────────── INPUT DTOs ────────────────────────────────

class CardIdDTO(BaseModel):
    id: int = Field(..., gt=0, description="ID de la carta")


class CardListByDataSourceDTO(BaseModel):
    data_source_id: int = Field(..., gt=0, description="ID del documento fuente")
    page: int = Field(default=1, ge=1, description="Número de página (default: 1)")


class CardSearchDTO(BaseModel):
    q: Optional[str] = Field(None, min_length=1, description="Texto de búsqueda en la pregunta")
    difficulty: Optional[str] = Field(
        None, pattern="^(Easy|Medium|Hard)$", description="Filtrar por dificultad: Easy, Medium, Hard"
    )
    question_type: Optional[str] = Field(
        None, pattern="^(Multiple|Boolean)$", description="Filtrar por tipo: Multiple, Boolean"
    )
    topic_id: Optional[int] = Field(None, gt=0, description="Filtrar por ID de tema")
    data_source_id: Optional[int] = Field(None, gt=0, description="Filtrar por ID de documento fuente")
    page: int = Field(default=1, ge=1, description="Número de página (default: 1)")


# ────────────────────────────── OUTPUT DTOs ────────────────────────────────

class CardResponseDTO(BaseModel):
    id: int
    topic_id: int
    data_source_id: int
    question: str
    difficulty: str
    question_type: str
    data: dict
    created_at: datetime

    model_config = {"from_attributes": True}
