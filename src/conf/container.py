import os
import boto3
from dotenv import load_dotenv

from sqlalchemy.ext.asyncio import AsyncEngine
from src.conf.db import engine, AsyncSessionLocal, get_db

# -----------    repositories --------------
from src.repositories.interfaces.Iuser_repository import IUserRepository
from src.repositories.interfaces.Isubject_repository import ISubjectRepository
from src.repositories.interfaces.Itopic_repository import ITopicRepository
from src.repositories.interfaces.Idata_source_repository import IDataSourceRepository
from src.repositories.interfaces.Icard_repository import ICardRepository
from src.repositories.interfaces.Istudy_session_repository import IStudySessionRepository
from src.repositories.interfaces.Icard_review_repository import ICardReviewRepository

from src.repositories.classes.QdrantRepository import QdrantRepository

# ----------------------
from src.repositories.classes.user_repository import UserRepository
from src.repositories.classes.subject_repository import SubjectRepository
from src.repositories.classes.topic_repository import TopicRepository
from src.repositories.classes.data_source_repository import DataSourceRepository
from src.repositories.classes.card_repository import CardRepository
from src.repositories.classes.study_session_repository import StudySessionRepository
from src.repositories.classes.card_review_repository import CardReviewRepository

from src.repositories.interfaces.IQdrantRepository import IQdrantRepository


# -------------- services --------------
from src.services.classes.user_service import UserService
from src.services.classes.subject_service import SubjectService
from src.services.classes.topic_service import TopicService
from src.services.classes.data_source_service import DataSourceService
from src.services.classes.card_service import CardService
from src.services.classes.study_session_service import StudySessionService
from src.services.classes.card_review_service import CardReviewService

# -------------- providers --------------
from qdrant_client import QdrantClient
from src.providers.interfaces.IseaweedFS import ISeaweedFS
from src.providers.classes.seaweedFS import SeaweedFS

load_dotenv()


class Container:
    """
    Composition Root del sistema.
    TODO lo que se construya aquí es accesible al resto de la app.
    """

    def __init__(self):
        # 🌱 ENV VARS
        self.database_url: str = os.getenv("DATABASE_URL")
        self.seaweed_s3_endpoint: str = os.getenv("SEAWEED_S3_ENDPOINT", "http://localhost:8275")
        self.seaweed_s3_access_key: str = os.getenv("SEAWEED_S3_ACCESS_KEY", "local-dev")
        self.seaweed_s3_secret_key: str = os.getenv("SEAWEED_S3_SECRET_KEY", "local-dev")
        self.seaweed_s3_bucket: str = os.getenv("SEAWEED_S3_BUCKET", "datasources")
        self.qdrant_host: str = os.getenv("QDRANT_HOST", "localhost")
        self.qdrant_port: int = int(os.getenv("QDRANT_PORT", "6333"))

        if not self.database_url:
            raise RuntimeError("DATABASE_URL no definida")

        # 🧱 Infraestructura
        self.engine: AsyncEngine = engine
        self.session_factory = AsyncSessionLocal
        self.db_session = get_db  # 👈 Para usar con Depends()

        # 📦 Repositories
        self.user_repository: IUserRepository = UserRepository(
            session_factory=self.session_factory
        )
        self.subject_repository: ISubjectRepository = SubjectRepository(
            session_factory=self.session_factory
        )
        self.topic_repository: ITopicRepository = TopicRepository(
            session_factory=self.session_factory
        )
        self.data_source_repository: IDataSourceRepository = DataSourceRepository(
            session_factory=self.session_factory
        )
        self.card_repository: ICardRepository = CardRepository(
            session_factory=self.session_factory
        )
        self.study_session_repository: IStudySessionRepository = StudySessionRepository(
            session_factory=self.session_factory
        )
        self.card_review_repository: ICardReviewRepository = CardReviewRepository(
            session_factory=self.session_factory
        )

        # 📦 Providers
        s3_client = boto3.client(
            "s3",
            endpoint_url=self.seaweed_s3_endpoint,
            aws_access_key_id=self.seaweed_s3_access_key,
            aws_secret_access_key=self.seaweed_s3_secret_key,
        )
        self.seaweed_fs: ISeaweedFS = SeaweedFS(
            s3_client=s3_client,
            default_bucket=self.seaweed_s3_bucket,
        )
        qdrant_client = QdrantClient(host=self.qdrant_host, port=self.qdrant_port)
        self.qdrant_repository: IQdrantRepository = QdrantRepository(
            qdrant_client=qdrant_client
        )

        # 🧠 Services
        self.user_service = UserService(
            user_repository=self.user_repository
        )
        self.subject_service = SubjectService(
            subject_repository=self.subject_repository
        )
        self.topic_service = TopicService(
            topic_repository=self.topic_repository
        )
        self.card_service = CardService(
            card_repository=self.card_repository
        )
        self.data_source_service = DataSourceService(
            data_source_repository=self.data_source_repository,
            seaweed_fs=self.seaweed_fs,
            qdrant_repository=self.qdrant_repository,
        )
        self.study_session_service = StudySessionService(
            study_session_repository=self.study_session_repository
        )
        self.card_review_service = CardReviewService(
            card_review_repository=self.card_review_repository
        )


# instancia única
container = Container()