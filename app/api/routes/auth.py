from app.core.config import get_settings
from app.db import UserGroup
from app.db.models.enums import UserRole
from app.db.models.refresh_token import RefreshToken
from app.security.jwt import create_access_token
from app.security.passwords import verify_password
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from app.db.session import get_db
from app.db.models.user import User
from app.db.models.activation_token import ActivationToken
from app.schemas.auth import (
    RegisterRequest,
    ActivateRequest,
    ResendActivationRequest,
    MessageResponse,
    LoginRequest,
    TokenResponse,
    RefreshRequest,
    ActivationTokenResponse
)
from app.security.passwords import hash_password
from app.security.jwt import create_refresh_token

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


@router.post(
    "/register",
    response_model=ActivationTokenResponse,
    status_code=status.HTTP_201_CREATED,
)

async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)):

    res = await db.execute(select(User).where(User.email == payload.email))
    if res.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="User already exists")

    group_res = await db.execute(
        select(UserGroup).where(UserGroup.name == UserRole.USER)
    )
    user_group = group_res.scalar_one()

    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        group_id=user_group.id,
        is_active=False,
    )
    db.add(user)
    await db.flush()


    activation_token_value = create_refresh_token()

    activation_token = ActivationToken(
        user_id=user.id,
        token=activation_token_value,
        expires_at=utcnow() + timedelta(hours=24),
    )
    db.add(activation_token)

    await db.commit()

    return {
        "message": "User registered. Please activate your account.",
        "activation_token": activation_token_value,
    }


@router.post("/activate", response_model=MessageResponse)
async def activate(payload: ActivateRequest, db: AsyncSession = Depends(get_db)):
    res = await db.execute(
        select(ActivationToken).options(selectinload(ActivationToken.user)).where(ActivationToken.token == payload.token)
    )
    token = res.scalar_one_or_none()

    if not token:
        raise HTTPException(status_code=400, detail="Invalid activation token")

    if token.expires_at <= utcnow():
        await db.delete(token)
        await db.commit()
        raise HTTPException(status_code=400, detail="Activation token expired")

    user = token.user

    if user.is_active:
        await db.delete(token)
        await db.commit()
        return {"message": "Account already activated"}

    user.is_active = True
    await db.delete(token)
    await db.commit()

    return {"message": "Account activated successfully"}


@router.post(
    "/resend-activation",
    response_model=ActivationTokenResponse,
)
async def resend_activation(
    payload: ResendActivationRequest,
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(User).where(User.email == payload.email))
    user = res.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.is_active:
        raise HTTPException(status_code=400, detail="Account already activated")

    if user.activation_token:
        await db.delete(user.activation_token)

    token_value = create_refresh_token()

    activation_token = ActivationToken(
        user_id=user.id,
        token=token_value,
        expires_at=utcnow() + timedelta(hours=24),
    )
    db.add(activation_token)

    await db.commit()

    return {
        "message": "Activation token resent",
        "activation_token": token_value,
    }
