from typing import Dict, List, Optional

from src.dto.topic_dtos import (
    TopicDetailResponseDTO,
    TopicResponseDTO,
)
from src.entities.topic import Topic
from src.repositories.interfaces.Itopic_repository import ITopicRepository
from src.services.interfaces.Itopic_service import ITopicService


class TopicService(ITopicService):
    def __init__(
        self,
        topic_repository: ITopicRepository,
    ):
        self._topic_repository = topic_repository

    async def create(
        self, *, subject_id: int, name: str
    ) -> TopicResponseDTO:

        topic = await self._topic_repository.create(
            subject_id=subject_id, name=name
        )

        if not isinstance(topic, Topic):
            raise RuntimeError("Topic creation failed at persistence layer")

        return TopicResponseDTO.model_validate(topic)

    async def get_by_id(
        self, topic_id: int
    ) -> TopicDetailResponseDTO:

        topic = await self._topic_repository.find_by_id_with_subject(
            topic_id = topic_id,
        )
        if not topic:
            raise ValueError("Topic not found")

        dto = TopicDetailResponseDTO.model_validate(topic)

        return dto

    async def list_paginated(
        self,
        *,
        page: int = 1,
        page_size: int = 8,
        subject_id: Optional[int] = None,
    ) -> Dict[str, List[TopicResponseDTO] | Dict[str, int]]:
        # La paginación y metadata se resuelven 100% en el repository
        result = await self._topic_repository.list_by_filters(
            page=page,
            page_size=page_size,
            subject_id=subject_id,
        )

        # El service solo orquesta: convierte entidades a DTOs
        topics_dto = [
            TopicResponseDTO.model_validate(t) for t in result["registers"]
        ]

        return {
            "registers": topics_dto,
            "metadata": result["metadata"],
        }

    async def update(
        self, *, topic_id: int, name: str 
    ) -> TopicResponseDTO:
        topic = await self._topic_repository.find_by_id(topic_id)

        if not topic:
            raise ValueError("Topic not found")

        kwargs = {}
        kwargs["name"] = name

        updated = await self._topic_repository.update(topic, **kwargs)

        return TopicResponseDTO.model_validate(updated)

    async def delete(self, *, topic_id: int) -> str:
        topic = await self._topic_repository.find_by_id(topic_id)

        if not topic:
            raise ValueError("Topic not found")

        await self._topic_repository.delete(topic_id)

        return "Tema eliminado correctamente"
