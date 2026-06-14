from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from src.dto.subject_dtos import SubjectResponseDTO
from src.dto.topic_dtos import TopicResponseDTO


# ─────────────────────────────── INPUT DTOs ────────────────────────────────

class DataSourceFiltersDTO(BaseModel):
    page: int = Field(default=1, ge=1, description="Número de página (default: 1)")
    include_topic: Optional[bool] = Field(
        default=False,
        description="Incluir datos del topic asociado y su subject padre",
    )


class UpdateDataSourceNameDTO(BaseModel):
    file_name: str = Field(
        ..., min_length=1, max_length=255, description="Nuevo nombre del archivo"
    )
    user_id: int = Field(..., gt=0, description="NO se encontro el ID del usuario propietario del recurso")


class RouteIdDTO(BaseModel):
    id: int = Field(..., gt=0, description="El ID no fue enviado")


class DeleteDTO(BaseModel):
    user_id: int = Field(..., gt=0, description="NO se encontro el ID del usuario propietario del recurso")
    id: int = Field(..., gt=0, description="El ID de data source no fue enviado")


class ListDTO(BaseModel):
    user_id: int = Field(..., gt=0, description="NO se encontro el ID del usuario propietario del recurso")
    page: int = Field(default=1, ge=1, description="Número de página (default: 1)")

# ────────────────────────────── OUTPUT DTOs ────────────────────────────────

class DataSourceResponseDTO(BaseModel):
    """DTO de salida sin exponer el campo `status`."""

    id: int
    file_name: str
    file_path: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TopicRefResponseDTO(BaseModel):
    id: int
    name: str
    subject: Optional[SubjectResponseDTO] = None

    model_config = {"from_attributes": True}


class PaginatedDataSourcesDTO(BaseModel):
    items: List[DataSourceResponseDTO]
    page: int
    page_size: int
    total_items: int
    total_pages: int

class DeleteResponseDTO(BaseModel):
    message: str