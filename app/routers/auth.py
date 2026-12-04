from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_db
from app.models.user import User, Role
from app.schemas.auth import UserRegister, UserLogin, TokenResponse
from app.services.auth_service import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])
limiter = Limiter(key_func=get_remote_address)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, db: AsyncSession = Depends(get_db)):
    # Проверяем, существует ли пользователь
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username already exists")

    # Получаем или создаём роль "user" по умолчанию
    role_result = await db.execute(select(Role).where(Role.name == "user"))
    role = role_result.scalar_one_or_none()
    if not role:
        role = Role(name="user")
        db.add(role)
        await db.flush()

    # Создаём пользователя
    new_user = User(
        username=user_data.username,
        hashed_password=hash_password(user_data.password),
        role_id=role.id
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    # Выдаём токен
    access_token = create_access_token(data={"sub": new_user.username, "role_id": new_user.role_id})
    return TokenResponse(access_token=access_token)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")  # Rate limiting: максимум 5 попыток входа в минуту
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
    # Ищем пользователя
    result = await db.execute(select(User).where(User.username == login_data.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Выдаём токен
    access_token = create_access_token(data={"sub": user.username, "role_id": user.role_id})
    return TokenResponse(access_token=access_token)