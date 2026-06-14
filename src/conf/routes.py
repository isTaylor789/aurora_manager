from src.controllers.user import router as user_router
from src.controllers.subject import router as subject_router
from src.controllers.topic import router as topic_router
from src.controllers.data_source import router as data_source_router
from src.controllers.card import router as card_router
from src.controllers.study_session import router as study_session_router
from src.controllers.card_review import router as card_review_router


def register_routers(app):
    app.include_router(user_router)
    app.include_router(subject_router)
    app.include_router(topic_router)
    app.include_router(data_source_router)
    app.include_router(card_router)
    app.include_router(study_session_router)
    app.include_router(card_review_router)

