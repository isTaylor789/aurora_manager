from typing import Any, Dict, Optional

from src.entities.user import User


def update_user_data(
    *,
    existing_user: User,
    name: Optional[str] = None,
    surname: Optional[str] = None,
    nickname: Optional[str] = None,
) -> Dict[str, Any]:
    """Construye un dict con solo los campos que cambiaron respecto al usuario existente."""
    updated_data: Dict[str, Any] = {}

    if name is not None and name != existing_user.name:
        updated_data["name"] = name
    if surname is not None and surname != existing_user.surname:
        updated_data["surname"] = surname
    if nickname is not None and nickname != existing_user.nickname:
        updated_data["nickname"] = nickname

    return updated_data
