from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from fastapi import Depends

from app.db.session import get_db
from app.api.routes.users import router as users_router
from app.api.routes.auth import router as auth_router
from app.api.routes.me import router as me_router


app = FastAPI(title="Online Cinema API")

app.include_router(me_router, tags=["auth"])
app.include_router(users_router, prefix="/users", tags=["users"])
app.include_router(auth_router, prefix="/auth", tags=["auth"])


class HealthResponse(dict):
    pass


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/health/db")
async def db_health_check(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"status": "ok"}
