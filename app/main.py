from fastapi import FastAPI, Depends
from fastapi.security import OAuth2PasswordBearer 
from .database import engine, Base
from .routes import router

app = FastAPI(
    title="Control API - Gestão Financeira",
    description="API robusta para controle financeiro",
    version="1.0.0"
) 

# Isso faz o cadeado aparecer no Swagger e aponta para a sua rota de login
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/", tags=["Diagnóstico"])
async def root():
    return {"message": "Control API ativa e operante"}

# 👇 ESSENCIAL
app.include_router(router)