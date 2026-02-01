from sqlalchemy.orm import Session
from models.category import Category
from schemas.category import CategoryCreate
from typing import List, Optional


class CategoryService:
    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> List[Category]:
        return db.query(Category).offset(skip).limit(limit).all()

    @staticmethod
    def search(db: Session, query: str) -> List[Category]:
        search_term = query.strip().lower()
        return db.query(Category).filter(
            Category.name.ilike(f"%{search_term}%")
        ).all()

    @staticmethod
    def get_by_id(db: Session, category_id: int) -> Optional[Category]:
        return db.query(Category).filter(Category.id == category_id).first()

    @staticmethod
    def create(db: Session, category: CategoryCreate) -> Category:
        db_category = Category(**category.dict())
        db.add(db_category)
        db.commit()
        db.refresh(db_category)
        return db_category

    @staticmethod
    def update(db: Session, category_id: int, category: CategoryCreate) -> Optional[Category]:
        db_category = db.query(Category).filter(Category.id == category_id).first()
        if not db_category:
            return None

        for key, value in category.dict().items():
            setattr(db_category, key, value)

        db.commit()
        db.refresh(db_category)
        return db_category

    @staticmethod
    def delete(db: Session, category_id: int) -> bool:
        db_category = db.query(Category).filter(Category.id == category_id).first()
        if not db_category:
            return False

        db.delete(db_category)
        db.commit()
        return True

