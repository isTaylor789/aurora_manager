from typing import Optional, Protocol

from src.dto.user_dtos import LoginResponseDTO, UserResponseDTO
from src.entities.user import User


class IUserService(Protocol):
    async def create_user(
        self,
        *,
        name: str,
        surname: str,
        nickname: str,
        email: str,
        password: str,
    ) -> UserResponseDTO:
        ...
    
    async def profile(self, identify: int) -> UserResponseDTO:
        ...
    
    async def login(self, email: str, password: str) -> LoginResponseDTO:
        ...
    
    async def update_user(
        self,
        *,
        email: str,
        password: str,
        name: Optional[str] = None,
        surname: Optional[str] = None,
        nickname: Optional[str] = None,
    ) -> UserResponseDTO:
        ...

    async def delete_user(self, *, user_id: int, password: str) -> str:
        ...