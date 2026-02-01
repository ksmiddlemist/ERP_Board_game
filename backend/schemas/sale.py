from pydantic import BaseModel
from datetime import datetime
from typing import List


class SaleItemBase(BaseModel):
    product_id: int
    quantity: int


class SaleItemCreate(SaleItemBase):
    pass


class SaleItemResponse(SaleItemBase):
    id: int
    sale_id: int

    class Config:
        from_attributes = True


class SaleBase(BaseModel):
    pass


class SaleCreate(BaseModel):
    items: List[SaleItemCreate]


class SaleResponse(SaleBase):
    id: int
    sale_date: datetime
    items: List[SaleItemResponse] = []

    class Config:
        from_attributes = True

