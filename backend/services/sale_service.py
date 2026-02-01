from sqlalchemy.orm import Session
from models.sale import Sale
from models.sale_item import SaleItem
from models.product import Product
from schemas.sale import SaleCreate
from typing import List, Optional


class SaleService:
    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> List[Sale]:
        return db.query(Sale).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, sale_id: int) -> Optional[Sale]:
        return db.query(Sale).filter(Sale.id == sale_id).first()

    @staticmethod
    def get_items_by_sale(db: Session, sale_id: int) -> List[SaleItem]:
        return db.query(SaleItem).filter(SaleItem.sale_id == sale_id).all()

    @staticmethod
    def create(db: Session, sale: SaleCreate) -> Sale:
        try:
            # Create sale
            db_sale = Sale()
            db.add(db_sale)
            db.flush()

            # Create sale items and decrease product quantity
            for item in sale.items:
                # Check if product exists
                product = db.query(Product).filter(Product.id == item.product_id).first()
                if not product:
                    db.rollback()
                    raise ValueError(f"Product with id {item.product_id} not found")

                # Check if enough quantity in stock
                if product.quantity < item.quantity:
                    db.rollback()
                    raise ValueError(f"Not enough quantity for product {product.name}. Available: {product.quantity}, Requested: {item.quantity}")

                # Decrease product quantity
                product.quantity -= item.quantity

                # Create sale item
                db_sale_item = SaleItem(
                    product_id=item.product_id,
                    sale_id=db_sale.id,
                    quantity=item.quantity
                )
                db.add(db_sale_item)

            db.commit()
            db.refresh(db_sale)
            return db_sale
        except ValueError:
            # Re-raise ValueError as is
            raise
        except Exception as e:
            db.rollback()
            print(f"Error creating sale: {type(e).__name__}: {str(e)}")
            raise ValueError(f"Error creating sale: {str(e)}")

    @staticmethod
    def delete(db: Session, sale_id: int) -> bool:
        db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
        if not db_sale:
            return False

        # Delete sale items (cascade should handle this, but being explicit)
        db.query(SaleItem).filter(SaleItem.sale_id == sale_id).delete()

        db.delete(db_sale)
        db.commit()
        return True

