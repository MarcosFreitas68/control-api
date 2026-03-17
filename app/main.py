from fastapi import FastAPI
from .database import engine, Base
from .routes import router

app = FastAPI(
    title="Control API - Gestão Financeira",
    description="API robusta para controle financeiro",
    version="1.0.0"
)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/", tags=["Diagnóstico"])
async def root():
    return {"message": "Control API ativa e operante"}

# 👇 ESSENCIAL
app.include_router(router)