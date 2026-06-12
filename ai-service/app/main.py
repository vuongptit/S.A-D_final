from fastapi import FastAPI

from app.config import get_settings
from app.routers import chatbot_router, data_router, events_router, health_router, recommendation_router, training_router

settings = get_settings()

app = FastAPI(
    title="AI Service",
    version="0.1.0",
    debug=settings.debug,
)

app.include_router(health_router.router)
app.include_router(data_router.router)
app.include_router(events_router.router)
app.include_router(recommendation_router.router)
app.include_router(chatbot_router.router)
app.include_router(training_router.router)
