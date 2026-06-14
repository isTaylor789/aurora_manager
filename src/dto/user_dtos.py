from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# ─────────────────────────────── INPUT DTOs ────────────────────────────────

class CreateUserDTO(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Nombre del usuario")
    surname: str = Field(..., min_length=1, max_length=100, description="Apellido del usuario")
    nickname: str = Field(..., min_length=3, max_length=50, description="Nickname único del usuario")
    email: EmailStr = Field(..., description="Correo electrónico válido")
    password: str = Field(..., min_length=8, max_length=128, description="Contraseña (mín. 8 caracteres, letras y números)")


class ProfileUserDTO(BaseModel):
    identify: int = Field(..., gt=0, description="ID numérico del usuario a consultar")


class LoginDTO(BaseModel):
    email: EmailStr = Field(..., description="Correo electrónico registrado")
    password: str = Field(..., min_length=1, description="Contraseña del usuario")


class UpdateUserDTO(BaseModel):
    email: EmailStr = Field(..., description="Correo del usuario a actualizar")
    password: str = Field(..., min_length=1, description="Contraseña actual para verificar identidad")
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Nuevo nombre (opcional)")
    surname: Optional[str] = Field(None, min_length=1, max_length=100, description="Nuevo apellido (opcional)")
    nickname: Optional[str] = Field(None, min_length=3, max_length=50, description="Nuevo nickname (opcional)")


class DeleteUserDTO(BaseModel):
    user_id: int = Field(..., gt=0, description="ID del usuario a eliminar")
    password: str = Field(..., min_length=1, description="Contraseña actual para confirmar la eliminación")


# ────────────────────────────── OUTPUT DTOs ────────────────────────────────

class UserResponseDTO(BaseModel):
    id: int
    name: str
    surname: str
    nickname: str
    email: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LoginResponseDTO(BaseModel):
    id: int
    token: str
    name: str
    surname: str
    nickname: str
    email: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DeleteResponseDTO(BaseModel):
    message: str = Field(..., description="Mensaje de confirmación de la operación")
