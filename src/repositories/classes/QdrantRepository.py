from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance, Filter, FieldCondition, MatchValue

from src.repositories.interfaces.IQdrantRepository import IQdrantRepository

# Colección única para páginas de data sources
COLLECTION_NAME = "data_source_pages"
MAX_VECTOR_SIZE = 1536  # dimensión máxima soportada en la colección


class QdrantRepository(IQdrantRepository):
    """
    Repositorio para vectores de embeddings de páginas en Qdrant.

    Cada punto = una página de un PDF, con su embedding y metadatos.

    Soporta dimensionalidad dinámica: vectores más chicos que MAX_VECTOR_SIZE
    se rellenan con ceros (zero-padding) para cumplir con el esquema fijo de
    Qdrant. La dimensión real se guarda en el payload para referencia.
    """

    def __init__(self, qdrant_client: QdrantClient):
        self._client = qdrant_client
        self._ensure_collection()

    # ───────────────────────────
    #  SETUP
    # ───────────────────────────
    def _ensure_collection(self) -> None:
        """Crea la colección si no existe, siempre con MAX_VECTOR_SIZE."""
        collections = self._client.get_collections().collections
        exists = any(c.name == COLLECTION_NAME for c in collections)

        if not exists:
            self._client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=MAX_VECTOR_SIZE,
                    distance=Distance.COSINE,
                ),
            )

    # ───────────────────────────
    #  HELPERS
    # ───────────────────────────
    @staticmethod
    def _pad_vector(vector: list[float], target_size: int = MAX_VECTOR_SIZE) -> list[float]:
        """Rellena el vector con ceros hasta alcanzar target_size."""
        if len(vector) >= target_size:
            return vector[:target_size]
        return vector + [0.0] * (target_size - len(vector))

    # ───────────────────────────
    #  UPSERT
    # ───────────────────────────
    def upsert_page_vector(
        self,
        *,
        vector: list[float],
        data_source_id: int,
        page: int,
        total_pages: int,
        content_type: str,  # "text" | "image"
        dimension: int = 1536,
        **extra_payload: Any,
    ) -> None:
        """
        Inserta o actualiza el embedding de una página.

        payload → metadatos para filtrar en consultas:
          - data_source_id
          - page
          - total_pages
          - content_type ("text" | "image")
          - dimension (dimensionalidad real del embedding)
          - extras opcionales
        """
        point_id = (data_source_id * 100000) + page  # único por (ds, page)

        # Zero-padding para cumplir con el esquema fijo de la colección
        padded_vector = self._pad_vector(vector)

        payload = {
            "data_source_id": data_source_id,
            "page": page,
            "total_pages": total_pages,
            "content_type": content_type,
            "dimension": dimension,
            **extra_payload,
        }

        self._client.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                PointStruct(
                    id=hash(point_id),
                    vector=padded_vector,
                    payload=payload,
                )
            ],
        )

    # ───────────────────────────
    #  DELETE BY DATA SOURCE
    # ───────────────────────────
    def delete_by_data_source(self, *, data_source_id: int) -> None:
        """
        Elimina todos los puntos vectoriales cuyo payload contenga
        el data_source_id especificado.
        """
        self._client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="data_source_id",
                        match=MatchValue(value=data_source_id),
                    ),
                ]
            ),
        )
