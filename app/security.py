"""
Módulo de Segurança

Responsável por:
- Hash de senha (armazenamento seguro)
- Verificação de senha
- Geração de token JWT
- Validação de autenticação (futuro uso em rotas protegidas)
"""

import os
from dotenv import load_dotenv

# Carrega variáveis do .env
load_dotenv()


from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

# =========================
# 🔐 CONFIGURAÇÕES DE SEGURANÇA
# =========================

# Chave secreta usada para assinar o token JWT
# ⚠️ Em produção, isso deve ficar em variável de ambiente (.env)
SECRET_KEY = os.getenv("SECRET_KEY") 

# teste 
print("SECRET:", SECRET_KEY) 

# Algoritmo de criptografia do token
ALGORITHM = os.getenv("ALGORITHM", "HS256") 

# Tempo de expiração do token (em minutos) 
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))


# =========================
# 🔑 HASH DE SENHA
# =========================

# Configuração do algoritmo de hash (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str):
    """
    Gera o hash da senha para armazenamento seguro no banco.

    Nunca armazenamos a senha em texto puro!
    """
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password):
    """
    Compara a senha informada com o hash armazenado.

    Retorna True se a senha estiver correta.
    """
    return pwd_context.verify(plain_password, hashed_password)


# =========================
# 🎟️ GERAÇÃO DE TOKEN JWT
# =========================

def create_access_token(data: dict):
    """
    Cria um token JWT com tempo de expiração.

    Parâmetros:
    - data: informações que serão armazenadas no token (ex: email)

    Fluxo:
    1. Copia os dados
    2. Define tempo de expiração
    3. Gera token assinado
    """

    to_encode = data.copy()

    # Define expiração
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    # Adiciona expiração ao payload
    to_encode.update({"exp": expire})

    # Gera token
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# =========================
# 🔐 VALIDAÇÃO DE TOKEN (PROTEGER ROTAS)
# =========================

# Define esquema de autenticação (Bearer Token)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Valida o token JWT recebido nas requisições.

    Fluxo:
    1. Recebe token do header Authorization
    2. Decodifica token
    3. Extrai usuário (email)
    4. Retorna usuário autenticado
    """

    try:
        # Decodifica token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # Recupera email do token
        email: str = payload.get("sub")

        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido"
            )

        return email

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido"
        )