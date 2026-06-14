from typing import Dict, List, Optional

from src.dto.subject_dtos import SubjectResponseDTO
from src.entities.subject import Subject
from src.repositories.interfaces.Isubject_repository import ISubjectRepository
from src.services.interfaces.Isubject_service import ISubjectService


class SubjectService(ISubjectService):
    def __init__(self, subject_repository: ISubjectRepository):
        self._subject_repository = subject_repository

    async def create(
        self, *, user_id: int, name: str, description: Optional[str] = None
    ) -> SubjectResponseDTO:
        subject = await self._subject_repository.create(
            user_id=user_id, name=name, description=description
        )

        if not isinstance(subject, Subject):
            raise RuntimeError("Subject creation failed at persistence layer")

        return SubjectResponseDTO.model_validate(subject)

    async def get_by_id(self, subject_id: int) -> SubjectResponseDTO:
        subject = await self._subject_repository.find_by_id(
            subject_id
        )

        if not subject:
            raise ValueError("Subject not found")

        return SubjectResponseDTO.model_validate(subject)

    async def list_paginated(
        self, *, user_id: int, page: int = 1, page_size: int = 8
    ) -> Dict[str, List[SubjectResponseDTO] | Dict[str, int]]:
        # La paginación y metadata se resuelven 100% en el repository
        result = await self._subject_repository.list_by_user(
            user_id=user_id, page=page, page_size=page_size
        )

        # El service solo orquesta: convierte entidades a DTOs
        subjects_dto = [
            SubjectResponseDTO.model_validate(s) for s in result["registers"]
        ]

        return {
            "registers": subjects_dto,
            "metadata": result["metadata"],
        }

    async def update(
        self,
        *,
        subject_id: int,
        user_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> SubjectResponseDTO:
        subject = await self._subject_repository.find_by_id_and_user(
            subject_id, user_id
        )

        if not subject:
            raise ValueError("Subject not found")

        kwargs = {}
        if name is not None:
            kwargs["name"] = name
        if description is not None:
            kwargs["description"] = description

        updated = await self._subject_repository.update(subject, **kwargs)

        return SubjectResponseDTO.model_validate(updated)

    async def delete(self, *, subject_id: int, user_id: int) -> str:
        subject = await self._subject_repository.find_by_id_and_user(
            subject_id, user_id
        )

        if not subject:
            raise ValueError("Subject not found")

        await self._subject_repository.delete(subject_id)

        return "Materia eliminada correctamente"
