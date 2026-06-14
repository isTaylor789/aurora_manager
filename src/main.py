from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager

from src.conf.routes import register_routers
from src.conf.container import container
from src.conf.db import Base

# forzar carga de entities
import src.entities


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 🔌 Probar conexión
    async with container.engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
        print("✅ DB OK")

    # 🧱 Crear tablas
    async with container.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield


app = FastAPI(
    title="aurora-manager",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Hola, FastAPI está vivo 🚀"}


@app.get("/health")
async def health(db: AsyncSession = Depends(container.db_session)):
    await db.execute(text("SELECT 1"))
    return {"status": "ok"}

# routes
register_routers(app)