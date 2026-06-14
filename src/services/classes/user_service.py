from typing import Optional

from src.dto.user_dtos import LoginResponseDTO, UserResponseDTO
from src.entities.user import User
from src.repositories.interfaces.Iuser_repository import IUserRepository
from src.services.interfaces.Iuser_service import IUserService
from src.utils.password_manager import (
    create_token,
    hash_password,
    validate_password,
    verify_password,
)
from src.utils.update_data_user import update_user_data


class UserService:
    def __init__(self, user_repository: IUserService):
        self._user_repository = user_repository

    #  Crear nuevo usuario
    async def create_user(
        self,
        *,
        name: str,
        surname: str,
        nickname: str,
        email: str,
        password: str,
    ) -> UserResponseDTO:
        
        # Validacion de nickname unico
        await self._user_repository.validate_unique_nickname(nickname)

        # Validacion de email unico
        await self._user_repository.validate_unique_email(email)

        # 1️⃣ Validaciones de dominio (password)
        validate_password(password)

        # 2️⃣ Hashing
        password_hash = hash_password(password)

        # 3️⃣ Persistencia
        user = await self._user_repository.create(
            name=name,
            surname=surname,
            nickname=nickname,
            email=email,
            password_hash=password_hash,
        )

        # 4️⃣ Pattern result (post-condición)
        if not isinstance(user, User):
            raise RuntimeError("User creation failed at persistence layer")

        return user
    
    # Obtener perfil de un usuario existente
    async def profile(self, identify: int) -> UserResponseDTO:
        user = await self._user_repository.profile(identify)
    
        if not isinstance(user, User):
            raise RuntimeError("User retrieval failed at persistence layer")
    
        return user
    
    # Login de usuario
    async def login(self, email: str, password: str) -> LoginResponseDTO:
        # 1️⃣ Buscar usuario por email
        user = await self._user_repository.find_by_email(email)
        
        if not isinstance(user, User):
            raise RuntimeError("User retrieval failed at persistence layer")
        
        # 2️⃣ Verificar contraseña
        if not verify_password(password, user.password_hash):
            raise ValueError("Contraseña incorrecta")
        
        # 3️⃣ Crear token JWT (sin password)
        token_data = {
            "id": user.id,
            "email": user.email,
            "nickname": user.nickname,
        }
        token = create_token(token_data, expiration_days=10)
        
        # 4️⃣ Construir respuesta con token
        login_response = LoginResponseDTO(
            id=user.id,
            token=token,
            name=user.name,
            surname=user.surname,
            nickname=user.nickname,
            email=user.email,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )
        
        return login_response
    
    # Actualizar datos del usuario
    async def update_user(
        self,
        *,
        email: str,
        password: str,
        name: Optional[str] = None,
        surname: Optional[str] = None,
        nickname: Optional[str] = None,
    ) -> UserResponseDTO:
        # 1️⃣ Buscar usuario por email (verifica que existe)
        user = await self._user_repository.find_by_email(email)
        
        if not isinstance(user, User):
            raise RuntimeError("User retrieval failed at persistence layer")
        
        # 2️⃣ Verificar contraseña
        if not verify_password(password, user.password_hash):
            raise ValueError("Contraseña incorrecta")
        
        # 3️⃣ Si se envió nickname, validar que no esté en uso por otro usuario
        if nickname is not None and nickname != user.nickname:
            await self._user_repository.validate_unique_nickname(nickname)
        
        # 4️⃣ Construir objeto con datos actualizados usando helper
        updated_data = update_user_data(
            existing_user=user,
            name=name,
            surname=surname,
            nickname=nickname,
        )
        
        # 5️⃣ Persistencia: actualizar en base de datos
        updated_user = await self._user_repository.update_user(
            user_id=user.id,
            updated_data=updated_data,
        )
        
        # 6️⃣ Pattern result (post-condición)
        if not isinstance(updated_user, User):
            raise RuntimeError("User update failed - sistema de base de datos no disponible")
        
        return updated_user

    # Eliminar usuario
    async def delete_user(self, *, user_id: int, password: str) -> str:
        # 1️⃣ Buscar usuario por ID
        user = await self._user_repository.find_by_id(user_id)

        if not isinstance(user, User):
            raise RuntimeError("User retrieval failed at persistence layer")

        # 2️⃣ Verificar contraseña
        if not verify_password(password, user.password_hash):
            raise ValueError("Contraseña incorrecta")

        # 3️⃣ Eliminar usuario
        await self._user_repository.delete_user(user_id)

        return "Usuario eliminado correctamente"
