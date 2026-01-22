from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.routes.users import router as users_router


app = FastAPI(
    title="Online Cinema API",
    version="0.1.0",
    description="Backend API for an online cinema platform.",
)


class HealthResponse(BaseModel):
    status: str


@app.get("/health", response_model=HealthResponse, summary="Health check")
async def health_check():
    return {"status": "ok"}


@app.get(
    "/health/db",
    response_model=HealthResponse,
    summary="Database health check",
)
async def db_health_check(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"status": "ok"}



app.include_router(users_router)
