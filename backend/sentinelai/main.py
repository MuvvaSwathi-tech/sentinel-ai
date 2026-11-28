from fastapi import FastAPI

app = FastAPI(
    title="SentinelAI API",
    description="Production incident detection and investigation platform",
    version="0.1.0",
)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "sentinelai-api"}
