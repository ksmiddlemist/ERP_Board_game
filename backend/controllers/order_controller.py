from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from schemas.order import OrderCreate, OrderResponse, OrderItemResponse
from services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=List[OrderResponse])
def get_orders(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    orders = OrderService.get_all(db, skip, limit)
    # For each order, get its items
    result = []
    for order in orders:
        items = OrderService.get_items_by_order(db, order.id)
        order_dict = {
            "id": order.id,
            "order_date": order.order_date,
            "items": items
        }
        result.append(order_dict)
    return result


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = OrderService.get_by_id(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    items = OrderService.get_items_by_order(db, order.id)
    return {
        "id": order.id,
        "order_date": order.order_date,
        "items": items
    }


@router.get("/{order_id}/items", response_model=List[OrderItemResponse])
def get_order_items(order_id: int, db: Session = Depends(get_db)):
    order = OrderService.get_by_id(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    items = OrderService.get_items_by_order(db, order_id)
    return items


@router.post("/", response_model=OrderResponse)
def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    try:
        created_order = OrderService.create(db, order)
        items = OrderService.get_items_by_order(db, created_order.id)
        return {
            "id": created_order.id,
            "order_date": created_order.order_date,
            "items": items
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))



@router.delete("/{order_id}")
def delete_order(order_id: int, db: Session = Depends(get_db)):
    success = OrderService.delete(db, order_id)
    if not success:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"message": "Order deleted successfully"}

