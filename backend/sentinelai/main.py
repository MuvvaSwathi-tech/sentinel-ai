from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sentinelai.api.routes.detection import router as detection_router
from sentinelai.api.routes.events import router as events_router
from sentinelai.api.routes.incidents import router as incidents_router
from sentinelai.api.routes.knowledge import router as knowledge_router
from sentinelai.core.config import get_settings

settings = get_settings()
app = FastAPI(title=settings.app_name,
              description="Production incident detection and investigation platform",
              version="0.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(events_router, prefix="/api/v1")
app.include_router(incidents_router, prefix="/api/v1")
app.include_router(detection_router, prefix="/api/v1")
app.include_router(knowledge_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "sentinelai-api"}
