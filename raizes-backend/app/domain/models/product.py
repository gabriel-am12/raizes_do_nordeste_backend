from sqlalchemy import Column, Integer, Numeric, String

from app.infrastructure.database.base import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    description = Column(String(255), nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    category = Column(String(80), nullable=False)
    status = Column(String(30), nullable=False, default="ACTIVE")