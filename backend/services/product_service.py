from sqlalchemy.orm import Session
from sqlalchemy import func
from models.product import Product
from models.order_item import OrderItem
from models.sale_item import SaleItem
from schemas.product import ProductCreate
from typing import List, Optional


class ProductService:
    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> List[Product]:
        return db.query(Product).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, product_id: int) -> Optional[Product]:
        return db.query(Product).filter(Product.id == product_id).first()

    @staticmethod
    def get_by_category(db: Session, category_id: int) -> List[Product]:
        return db.query(Product).filter(Product.category_id == category_id).all()

    @staticmethod
    def create(db: Session, product: ProductCreate) -> Product:
        # Check if product with same name already exists (case-insensitive, trimmed)
        normalized_name = product.name.strip().lower()
        existing_product = db.query(Product).filter(
            Product.name.ilike(normalized_name)
        ).first()

        if existing_product:
            raise ValueError(f"Product with name '{product.name}' already exists")

        db_product = Product(**product.dict())
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product

    @staticmethod
    def update(db: Session, product_id: int, product: ProductCreate) -> Optional[Product]:
        db_product = db.query(Product).filter(Product.id == product_id).first()
        if not db_product:
            return None

        for key, value in product.dict().items():
            setattr(db_product, key, value)

        db.commit()
        db.refresh(db_product)
        return db_product

    @staticmethod
    def delete(db: Session, product_id: int) -> bool:
        db_product = db.query(Product).filter(Product.id == product_id).first()
        if not db_product:
            return False

        db.delete(db_product)
        db.commit()
        return True

    @staticmethod
    def search(db: Session, query: str) -> List[Product]:
        search_term = query.strip().lower()
        return db.query(Product).filter(
            Product.name.ilike(f"%{search_term}%")
        ).all()

    @staticmethod
    def get_product_quantity(db: Session, product_id: int) -> int:
        """Calculate available quantity for a product (ordered - sold)"""
        total_ordered = db.query(func.sum(OrderItem.quantity)).filter(
            OrderItem.product_id == product_id
        ).scalar() or 0

        total_sold = db.query(func.sum(SaleItem.quantity)).filter(
            SaleItem.product_id == product_id
        ).scalar() or 0

        return total_ordered - total_sold

