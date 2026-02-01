from pydantic import BaseModel
from datetime import datetime
from typing import List


class OrderItemBase(BaseModel):
    product_id: int
    price: float
    quantity: int


class OrderItemCreate(OrderItemBase):
    pass


class OrderItemResponse(OrderItemBase):
    id: int
    order_id: int

    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    pass


class OrderCreate(BaseModel):
    items: List[OrderItemCreate]


class OrderResponse(OrderBase):
    id: int
    order_date: datetime
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True

