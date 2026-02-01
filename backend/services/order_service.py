from sqlalchemy.orm import Session
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from schemas.order import OrderCreate
from typing import List, Optional


class OrderService:
    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> List[Order]:
        return db.query(Order).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, order_id: int) -> Optional[Order]:
        return db.query(Order).filter(Order.id == order_id).first()

    @staticmethod
    def get_items_by_order(db: Session, order_id: int) -> List[OrderItem]:
        return db.query(OrderItem).filter(OrderItem.order_id == order_id).all()

    @staticmethod
    def create(db: Session, order: OrderCreate) -> Order:
        # Create order
        db_order = Order()
        db.add(db_order)
        db.flush()

        # Create order items and update product quantities
        for item in order.items:
            # Check if product exists
            product = db.query(Product).filter(Product.id == item.product_id).first()
            if not product:
                raise ValueError(f"Product with id {item.product_id} not found")

            # Increase product quantity (adding stock from order)
            product.quantity += item.quantity

            # Create order item
            db_order_item = OrderItem(
                product_id=item.product_id,
                order_id=db_order.id,
                price=item.price,
                quantity=item.quantity
            )
            db.add(db_order_item)

        db.commit()
        db.refresh(db_order)
        return db_order

    @staticmethod
    def delete(db: Session, order_id: int) -> bool:
        db_order = db.query(Order).filter(Order.id == order_id).first()
        if not db_order:
            return False

        # Delete order items (cascade should handle this, but being explicit)
        db.query(OrderItem).filter(OrderItem.order_id == order_id).delete()

        db.delete(db_order)
        db.commit()
        return True

