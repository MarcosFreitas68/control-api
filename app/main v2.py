
"""
Control API - Módulo Principal
Este módulo centraliza a configuração do FastAPI, a inicialização do banco de dados
e a definição das rotas principais de usuários e saúde do sistema.
"""

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from .database import engine, Base, get_db
from .models import Usuario 
from .schemas import UserCreate, UserResponse
from .security import get_password_hash

# Inicialização do App
app = FastAPI(
    title="Control API - Gestão Financeira",
    description="API robusta para controle de receitas, despesas e autenticação de usuários.",
    version="1.0.0"
)

@app.on_event("startup")
async def startup():
    """Garante a criação das tabelas no PostgreSQL ao iniciar."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/", tags=["Diagnóstico"])
async def root():
    return {"message": "Control API ativa e operante"}

# --- ROTAS DE USUÁRIOS ---

@app.get(
    "/users", 
    response_model=List[UserResponse], 
    tags=["Usuários"],
    summary="Lista todos os usuários"
)
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Usuario))
    return result.scalars().all()

@app.post(
    "/users", 
    response_model=UserResponse, 
    status_code=status.HTTP_201_CREATED,
    tags=["Usuários"],
    summary="Cadastra um novo usuário"
)
async def create_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    # Verificação de duplicidade
    result = await db.execute(select(Usuario).where(Usuario.email == user.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,  
            detail="Este e-mail já está cadastrado no sistema."
        )
    
    # Hash da senha e criação do objeto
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

@app.put(
    "/users/{user_id}", 
    response_model=UserResponse, 
    tags=["Usuários"],
    summary="Atualiza um usuário existente"
)
async def update_user(user_id: int, user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    # 1. Busca o usuário pelo ID
    result = await db.execute(select(Usuario).where(Usuario.id == user_id))
    db_user = result.scalar_one_or_none()
    
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado."
        )
    
    # 2. Atualiza os campos
    db_user.full_name = user_data.full_name
    db_user.email = user_data.email
    db_user.hashed_password = get_password_hash(user_data.password)
    
    # 3. Salva no banco
    await db.commit()
    await db.refresh(db_user)
    return db_user