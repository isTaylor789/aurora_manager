from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.entities.user import User
from src.repositories.interfaces.Iuser_repository import IUserRepository


class UserRepository(IUserRepository):
    def __init__(self, session_factory):
        self._session_factory = session_factory

    # Guardar usuario
    async def create(
        self,
        *,
        name: str,
        surname: str,
        nickname: str,
        email: str,
        password_hash: str,
    ) -> User:
        async with self._session_factory() as session: #type AsyncSession
            user = User(
                name=name,
                surname=surname,
                nickname=nickname,
                email=email,
                password_hash=password_hash,
            )

            session.add(user)
            await session.commit()
            await session.refresh(user)

            if not user.id:
                raise RuntimeError("User was not persisted")

            return user
        
    # Verificar nickname unico
    async def validate_unique_nickname(self, nickname: str) -> None:
        async with self._session_factory() as session: #type AsyncSession
            stmt = select(User).where(User.nickname == nickname)
            result = await session.execute(stmt)
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                raise ValueError(f"El nickname '{nickname}' ya está en uso")

    # verificar email unico
    async def validate_unique_email(self, email: str) -> None:
        async with self._session_factory() as session: #type AsyncSession
            stmt = select(User).where(User.email == email)
            result = await session.execute(stmt)
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                raise ValueError(f"El email '{email}' ya está registrado")
    
    # Buscar al usuario solicitado por su id
    async def profile(self, identify: int) -> User:
        async with self._session_factory() as session: #type AsyncSession
            stmt = select(User).where(User.id == identify)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
        
            if not user:
                raise ValueError(f"El usuario de id: '{identify}' no está registrado")

            return user
    
    # Buscar usuario por email
    async def find_by_email(self, email: str) -> User:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(User).where(User.email == email)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                raise ValueError(f"No existe un usuario con el email '{email}'")
            
            return user
    
    # Buscar usuario por ID
    async def find_by_id(self, user_id: int) -> User:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(User).where(User.id == user_id)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                raise ValueError(f"No existe un usuario con el ID '{user_id}'")
            
            return user

    # Actualizar datos del usuario
    async def update_user(self, user_id: int, updated_data: dict) -> User:
        async with self._session_factory() as session:  # type AsyncSession
            # Buscar usuario por ID
            stmt = select(User).where(User.id == user_id)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                raise ValueError(f"No existe un usuario con el id '{user_id}'")
            
            # Actualizar campos
            for key, value in updated_data.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            
            await session.commit()
            await session.refresh(user)
            
            # Pattern result: verificar que se guardó correctamente
            if not user.id:
                raise RuntimeError("User update failed at persistence layer")
            
            return user

    # Eliminar usuario por ID
    async def delete_user(self, user_id: int) -> None:
        async with self._session_factory() as session:  # type AsyncSession
            stmt = select(User).where(User.id == user_id)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()

            if not user:
                raise ValueError(f"No existe un usuario con el ID '{user_id}'")

            await session.delete(user)
            await session.commit()