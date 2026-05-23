from fastapi import FastAPI

from app.infrastructure.database.base import Base
from app.infrastructure.database.database import engine

from app.domain.models.user import User

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Raízes do Nordeste",
    description="Backend para gestão de pedidos, estoques e pagamentos mock.",
    version="1.0.0",
)

@app.get("/health")
def health_check():
    return {"status": "ok"}