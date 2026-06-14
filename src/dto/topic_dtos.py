from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from src.dto.subject_dtos import SubjectResponseDTO


# ─────────────────────────────── INPUT DTOs ────────────────────────────────

class CreateTopicDTO(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Nombre del tema")
    subject_id: int = Field(..., gt=0, description="ID de la materia a la que pertenece")


class UpdateTopicDTO(BaseModel):
    id: int = Field(..., gt=0, description="ID del tema a actualizar")
    name: str = Field(None, min_length=1, max_length=100, description="Nuevo nombre del tema")

class TopicIdDTO(BaseModel):
    id: int = Field(..., gt=0, description="ID del tema")


class TopicListRouteDTO(BaseModel):
    subject: int = Field(..., gt=0, description="ID de la materia a la que pertenecen los temas")
    page: int = Field(default=1, ge=1, description="Número de página (default: 1)")


# ────────────────────────────── OUTPUT DTOs ────────────────────────────────

class TopicResponseDTO(BaseModel):
    id: int
    subject_id: int
    name: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TopicDetailResponseDTO(BaseModel):
    id: int
    subject_id: int
    name: str
    created_at: datetime
    updated_at: datetime
    subject: Optional[SubjectResponseDTO] = None

    model_config = {"from_attributes": True}


class PaginatedTopicsDTO(BaseModel):
    items: List[TopicResponseDTO]
    page: int
    page_size: int
    total_items: int
    total_pages: int

class DeleteResponseDTO(BaseModel):
    message: str