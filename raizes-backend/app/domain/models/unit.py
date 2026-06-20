from sqlalchemy import Column, Integer, String

from app.infrastructure.database.base import Base


class Unit(Base):
    __tablename__ = "units"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    address = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False)
    status = Column(String(30), nullable=False, default="ACTIVE")