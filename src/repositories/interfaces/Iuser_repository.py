from typing import Dict, Any, Protocol

from src.entities.user import User


class IUserRepository(Protocol):
    async def create(
        self,
        *,
        name: str,
        surname: str,
        nickname: str,
        email: str,
        password_hash: str,
    ) -> User:
        ...

    async def profile(self, identify: int) -> User:
        ...

    async def find_by_id(self, user_id: int) -> User:
        ...

    async def find_by_email(self, email: str) -> User:
        ...

    async def validate_unique_nickname(self, nickname: str) -> None:
        ...

    async def validate_unique_email(self, email: str) -> None:
        ...

    async def update_user(self, user_id: int, updated_data: Dict[str, Any]) -> User:
        ...

    async def delete_user(self, user_id: int) -> None:
        ...