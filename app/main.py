from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="Online Cinema API",
    version="0.1.0",
    description="Backend API for an online cinema platform.",
)

class HealthResponse(BaseModel):
    status: str

@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
)
async def health_check():
    return {"status": "ok"}
