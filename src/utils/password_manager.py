from datetime import datetime, timedelta
from typing import Dict, Any
import os
import bcrypt
import jwt
from dotenv import load_dotenv
from jwt import PyJWTError

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "default_dev_key_change_in_prod")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")


def hash_password(password: str) -> str:
    """Hashea una contraseña usando bcrypt."""
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica una contraseña contra su hash bcrypt."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


def validate_password(password: str) -> None:
    """Valida reglas de dominio para la contraseña."""
    if len(password) < 8:
        raise ValueError("Password must have at least 8 characters")
    if password.isdigit() or password.isalpha():
        raise ValueError("Password must contain letters and numbers")


def create_token(user_data: Dict[str, Any], expiration_days: int = 10) -> str:
    """
    Crea un JWT con los datos del usuario y una expiración de 10 días.

    Args:
        user_data: Diccionario con datos del usuario (sin password)
        expiration_days: Días de validez del token

    Returns:
        Token JWT codificado
    """
    payload = {
        **user_data,
        "exp": datetime.utcnow() + timedelta(days=expiration_days),
        "iat": datetime.utcnow(),
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def verify_token(token: str) -> Dict[str, Any]:
    """
    Verifica y decodifica un JWT.

    Args:
        token: Token JWT a verificar

    Returns:
        Datos del payload decodificado

    Raises:
        ValueError: Si el token expiró o es inválido
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except PyJWTError as e:
        raise ValueError(f"Error de token: {str(e)}")