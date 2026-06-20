from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.infrastructure.database.base import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    client_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    )

    unit_id = Column(
        Integer,
        ForeignKey("units.id"),
        nullable=False,
    )

    channel = Column(String(30), nullable=False)
    status = Column(String(40), nullable=False, default="WAITING_PAYMENT")
    total = Column(Numeric(10, 2), nullable=False, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("User")
    unit = relationship("Unit")
    items = relationship("OrderItem", back_populates="order")