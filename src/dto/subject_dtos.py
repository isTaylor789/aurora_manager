from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


# ─────────────────────────────── INPUT DTOs ────────────────────────────────

class CreateSubjectDTO(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Nombre de la materia")
    description: Optional[str] = Field(None, description="Descripción opcional de la materia")
    user_id: int = Field(..., gt=0, description="ID del usuario propietario")


class UpdateSubjectDTO(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Nuevo nombre de la materia")
    description: Optional[str] = Field(None, description="Nueva descripción de la materia")
    user_id: int = Field(..., gt=0, description="ID del usuario propietario")


class RouteIdDTO(BaseModel):
    id: int = Field(..., gt=0, description="ID del recurso")


class PaginationRouteDTO(BaseModel):
    page: int = Field(default=1, ge=1, description="Número de página (default: 1)")
    user_id: int = Field(..., gt=0, description="ID del usuario propietario")

class DeleteDTO(BaseModel):
    id: int = Field(..., gt=0, description="ID del recurso no fue enviada")
    user_id: int = Field(..., gt=0, description="ID del usuario propietario")


# ────────────────────────────── OUTPUT DTOs ────────────────────────────────

class SubjectResponseDTO(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PaginatedSubjectsDTO(BaseModel):
    items: List[SubjectResponseDTO]
    page: int
    page_size: int
    total_items: int
    total_pages: int


class StandardDeleteResponseDTO(BaseModel):
    message: str = Field(..., description="Mensaje de confirmación")
