from fastapi import FastAPI

from app.infrastructure.database.base import Base
from app.infrastructure.database.database import engine

from app.domain.models.user import User
from app.domain.models.product import Product
from app.domain.models.stock import Stock
from app.domain.models.order import Order
from app.domain.models.order_item import OrderItem
from app.domain.models.payment import Payment
from app.domain.models.unit import Unit

from app.api.routes.user_routes import router as user_router
from app.api.routes.auth_routes import router as auth_router
from app.api.routes.product_routes import router as product_router
from app.api.routes.stock_routes import router as stock_router
from app.api.routes.order_routes import router as order_router
from app.api.routes.payment_routes import router as payment_router
from app.api.routes.unit_routes import router as unit_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Raízes do Nordeste",
    description="Backend para gestão de pedidos, estoques e pagamentos mock.",
    version="1.0.0",
)

app.include_router(user_router)
app.include_router(auth_router)
app.include_router(product_router)
app.include_router(stock_router)
app.include_router(order_router)
app.include_router(payment_router)
app.include_router(unit_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}

