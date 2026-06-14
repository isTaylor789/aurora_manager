from abc import ABC, abstractmethod
from typing import Any


class IQdrantRepository(ABC):
    """Interface for Qdrant vector database operations."""

    @abstractmethod
    def upsert_page_vector(
        self,
        *,
        vector: list[float],
        data_source_id: int,
        page: int,
        total_pages: int,
        content_type: str,  # "text" | "image"
        dimension: int = 1536,  # NEW: dimensionalidad real del embedding
        **extra_payload: Any,
    ) -> None:
        """
        Inserta o actualiza el embedding de una página en Qdrant.

        El payload almacena metadatos para filtrar como SQL normal:
        - data_source_id: int
        - page: int           (número de página)
        - total_pages: int
        - content_type: str   ("text" | "image")
        - dimension: int      # NEW: dimensionalidad real usada
        - cualquier extra que se pase
        """
        raise NotImplementedError

    @abstractmethod
    def delete_by_data_source(self, *, data_source_id: int) -> None:
        """
        Elimina todos los puntos vectoriales asociados a un data_source.
        Se usa cuando se borra un documento fuente, para limpiar Qdrant.
        """
        raise NotImplementedError
