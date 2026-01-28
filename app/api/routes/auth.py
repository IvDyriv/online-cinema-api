from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.models.refresh_token import RefreshToken
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.auth import LoginRequest, TokenResponse, RefreshRequest, MessageResponse
from app.security.jwt import create_access_token, create_refresh_token
from app.security.passwords import verify_password

router = APIRouter()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is not activated")

    settings = get_settings()

    await db.execute(delete(RefreshToken).where(RefreshToken.user_id == user.id))

    access_token = create_access_token(
        subject=user.email,
        secret_key=settings.secret_key,
        expires_minutes=settings.access_token_expire_minutes,
    )

    refresh_token_value = create_refresh_token()
    refresh_expires = utcnow() + timedelta(days=settings.refresh_token_expire_days)

    db.add(
        RefreshToken(
            user_id=user.id,
            token=refresh_token_value,
            expires_at=refresh_expires,
        )
    )
    await db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_value,
        token_type="bearer",
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    settings = get_settings()

    res = await db.execute(select(RefreshToken).where(RefreshToken.token == payload.refresh_token))
    rt = res.scalar_one_or_none()

    if not rt:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    if rt.expires_at <= utcnow():
        await db.execute(delete(RefreshToken).where(RefreshToken.id == rt.id))
        await db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired")

    res_user = await db.execute(select(User).where(User.id == rt.user_id))
    user = res_user.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User is not active")

    new_access = create_access_token(
        subject=user.email,
        secret_key=settings.secret_key,
        expires_minutes=settings.access_token_expire_minutes,
    )

    new_refresh = create_refresh_token()
    rt.token = new_refresh
    rt.expires_at = utcnow() + timedelta(days=settings.refresh_token_expire_days)
    await db.commit()

    return TokenResponse(
        access_token=new_access,
        refresh_token=new_refresh,
        token_type="bearer",
    )


@router.post("/logout", response_model=MessageResponse)
async def logout(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    await db.execute(delete(RefreshToken).where(RefreshToken.token == payload.refresh_token))
    await db.commit()
    return MessageResponse(message="Logged out")
