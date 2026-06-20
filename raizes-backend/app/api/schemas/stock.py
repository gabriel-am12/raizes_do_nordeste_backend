from pydantic import BaseModel, Field


class StockMovement(BaseModel):
    product_id: int
    unit_id: int
    quantity: int = Field(gt=0)


class StockResponse(BaseModel):
    id: int
    product_id: int
    unit_id: int
    quantity: int

    class Config:
        from_attributes = True