"""
Schemas (Pydantic)

Responsável por:
- Validar dados de entrada (request)
- Definir formato de saída (response)
- Garantir segurança e padronização da API
"""

from pydantic import BaseModel, EmailStr, Field, validator
 

# =========================
# 📥 Entrada de dados (CREATE)
# =========================
class UserCreate(BaseModel):
    """
    Schema usado para criar um usuário.
    Aplica validações automáticas nos dados recebidos.
    """

    # Nome completo com mínimo de 3 caracteres
    full_name: str = Field(
        ..., 
        min_length=3, 
        description="Nome completo do usuário"
    )

    # Validação automática de e-mail válido
    email: EmailStr

    # Senha com mínimo de 6 caracteres
    password: str = Field(
        ..., 
        min_length=6, 
        description="Senha com no mínimo 6 caracteres"
    )

    # Validação customizada de senha
    @validator("password")
    def validar_senha(cls, v):
        """
        Regra adicional de segurança para senha
        """
        if "123" in v:
            raise ValueError("Senha muito fraca")
        return v


# =========================
# 📤 Saída de dados (RESPONSE)
# =========================
class UserResponse(BaseModel):
    """
    Schema usado para retornar dados ao cliente.
    Nunca expõe informações sensíveis (ex: senha).
    """

    id: int
    full_name: str
    email: EmailStr

    class Config:
        """
        Permite converter automaticamente objetos do SQLAlchemy
        para resposta JSON
        """
        from_attributes = True


# =========================
# 🔐 LOGIN
# =========================
class LoginRequest(BaseModel):
    """
    Schema para autenticação (login)
    """
    email: EmailStr
    password: str