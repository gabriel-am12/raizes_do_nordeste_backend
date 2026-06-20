from pydantic import BaseModel, Field


class UnitCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    address: str = Field(min_length=3, max_length=255)
    city: str = Field(min_length=2, max_length=100)


class UnitResponse(BaseModel):
    id: int
    name: str
    address: str
    city: str
    status: str

    class Config:
        from_attributes = True