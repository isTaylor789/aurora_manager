from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ─────────────────────────────── INPUT DTOs ────────────────────────────────

class StartSessionDTO(BaseModel):
    user_id: int = Field(..., gt=0, description="ID del usuario")
    data_source_id: int = Field(..., gt=0, description="ID del mazo a estudiar")
    status: Optional[str] = Field(
        None,
        pattern="^(PARTIAL)$",
        description="Si se envía 'PARTIAL', la sesión arranca en modo parcial. Si no se envía, se crea como STARTED.",
    )


class SessionStatsDTO(BaseModel):
    correctas: int = Field(..., ge=0, description="Respuestas correctas")
    incorrectas: int = Field(..., ge=0, description="Respuestas incorrectas")
    total_vistas: int = Field(..., ge=0, description="Total de tarjetas vistas")


class UpdateSessionStatsDTO(BaseModel):
    status: str = Field(
        ...,
        pattern="^(PARTIAL|COMPLETED|ABANDONED)$",
        description="Estado de finalización. Sólo COMPLETED y ABANDONED modifican la sesión.",
    )
    stats: SessionStatsDTO = Field(
        ..., description="Estadísticas acumuladas de la sesión"
    )


class ListByDataSourceDTO(BaseModel):
    data_source_id: int = Field(..., gt=0, description="ID del mazo del que listar sesiones")
    page: int = Field(default=1, ge=1, description="Número de página (default: 1)")


class RouteSessionIdDTO(BaseModel):
    id: int = Field(..., gt=0, description="El ID de la sesión no fue enviado")


# ────────────────────────────── OUTPUT DTOs ────────────────────────────────

class StudySessionResponseDTO(BaseModel):
    id: int
    user_id: int
    data_source_id: int
    status: str
    stats: dict
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
