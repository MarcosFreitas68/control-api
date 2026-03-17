from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from .database import get_db
from .models import Usuario
from .schemas import UserCreate, UserResponse, LoginRequest

# 🔐 segurança
from .security import (
    get_current_user,
    verify_password,
    create_access_token,
    get_password_hash
)

router = APIRouter()


# =========================
# 🔐 AUTENTICAÇÃO
# =========================
@router.post("/login", tags=["Autenticação"])

async def login(
    data: OAuth2PasswordRequestForm = Depends(), 
    db: AsyncSession = Depends(get_db)
):
    # O OAuth2PasswordRequestForm usa 'username' em vez de 'email'
    result = await db.execute(select(Usuario).where(Usuario.email == data.username))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário não encontrado"
        )

    if not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Senha inválida"
        )

    token = create_access_token(data={"sub": user.email})

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# =========================
# 👤 USUÁRIOS (PROTEGIDO)
# =========================
@router.get(
    "/users",
    response_model=List[UserResponse],
    tags=["Usuários"]
)
async def get_users(
    user: str = Depends(get_current_user),  # 🔐 proteção
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Usuario))
    return result.scalars().all()


# =========================
# ➕ CRIAR USUÁRIO
# =========================
@router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Usuários"]
)
async def create_user(user: UserCreate, db: AsyncSession = Depends(get_db)):

    # verifica duplicidade
    result = await db.execute(select(Usuario).where(Usuario.email == user.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email já cadastrado"
        )

    hashed_pwd = get_password_hash(user.password)

    new_user = Usuario(
        full_name=user.full_name,
        email=user.email,
        hashed_password=hashed_pwd
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user


# =========================
# ✏️ ATUALIZAR USUÁRIO
# =========================
@router.put(
    "/users/{user_id}",
    response_model=UserResponse,
    tags=["Usuários"]
)
async def update_user(user_id: int, user_data: UserCreate, db: AsyncSession = Depends(get_db)):

    result = await db.execute(select(Usuario).where(Usuario.id == user_id))
    db_user = result.scalar_one_or_none()

    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado"
        )

    db_user.full_name = user_data.full_name
    db_user.email = user_data.email
    db_user.hashed_password = get_password_hash(user_data.password)

    await db.commit()
    await db.refresh(db_user)

    return db_user