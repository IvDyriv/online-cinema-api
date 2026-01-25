from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.user_group import UserGroup
from app.schemas.users import UserCreate, UserRead, UserUpdate
from app.security.passwords import hash_password

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    # перевірка групи
    group = await db.scalar(select(UserGroup).where(UserGroup.id == payload.group_id))
    if group is None:
        raise HTTPException(status_code=400, detail="User group with this id does not exist")

    user = User(
        email=str(payload.email),
        hashed_password=hash_password(payload.password),
        group_id=payload.group_id,
        is_active=True,
    )

    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="User with this email already exists")

    await db.refresh(user)
    return user


@router.get("/", response_model=list[UserRead])
async def list_users(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(User).order_by(User.id))
    return list(res.scalars().all())


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await db.scalar(select(User).where(User.id == user_id))
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/{user_id}", response_model=UserRead)
async def update_user(user_id: int, payload: UserUpdate, db: AsyncSession = Depends(get_db)):
    user = await db.scalar(select(User).where(User.id == user_id))
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    data = payload.model_dump(exclude_unset=True)

    if "group_id" in data:
        group = await db.scalar(select(UserGroup).where(UserGroup.id == data["group_id"]))
        if group is None:
            raise HTTPException(status_code=400, detail="User group with this id does not exist")
        user.group_id = data["group_id"]

    if "email" in data:
        user.email = str(data["email"])

    if "is_active" in data:
        user.is_active = data["is_active"]

    if "password" in data:
        user.hashed_password = hash_password(data["password"])

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="User with this email already exists")

    await db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await db.scalar(select(User).where(User.id == user_id))
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    await db.delete(user)
    await db.commit()
    return None
