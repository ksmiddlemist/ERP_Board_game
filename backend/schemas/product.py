from pydantic import BaseModel
from typing import Optional


class ProductBase(BaseModel):
    category_id: int
    name: str
    price: float
    quantity: int = 0
    description: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int

    class Config:
        from_attributes = True

