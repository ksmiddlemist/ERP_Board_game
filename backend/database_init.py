from database import SessionLocal, engine, Base
from models import Category, Product, Sale, SaleItem, Order, OrderItem
from datetime import datetime, timedelta
from sqlalchemy import text
import random


def drop_and_create_tables():
    """Drop all tables and create them again"""
    # Disable foreign key checks to allow dropping tables with foreign keys
    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        conn.commit()

    # Drop all tables
    Base.metadata.drop_all(bind=engine)

    # Re-enable foreign key checks
    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        conn.commit()

    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("Tables dropped and recreated successfully")


def seed_mock_data():
    """Fill database with mock data"""
    db = SessionLocal()

    try:
        # Create categories
        categories_data = [
            {"name": "Стратегические игры"},
            {"name": "Карточные игры"},
            {"name": "Семейные игры"},
            {"name": "Приключения"},
            {"name": "Командные игры"}
        ]

        categories = []
        for cat_data in categories_data:
            category = Category(**cat_data)
            db.add(category)
            categories.append(category)

        db.commit()
        for cat in categories:
            db.refresh(cat)

        print(f"Created {len(categories)} categories")

        # Create products (with quantity field)
        products_data = [
            {
                "category_id": categories[0].id,
                "name": "Каркассон",
                "price": 2500.0,
                "quantity": 10,
                "description": "Настольная игра про строительство средневековых городов"
            },
            {
                "category_id": categories[0].id,
                "name": "Колонизаторы",
                "price": 3200.0,
                "quantity": 15,
                "description": "Стратегическая игра про освоение острова"
            },
            {
                "category_id": categories[1].id,
                "name": "Манчкин",
                "price": 1500.0,
                "quantity": 20,
                "description": "Юмористическая карточная игра про приключения"
            },
            {
                "category_id": categories[2].id,
                "name": "Диксит",
                "price": 2800.0,
                "quantity": 8,
                "description": "Игра на ассоциации с красивыми иллюстрациями"
            },
            {
                "category_id": categories[1].id,
                "name": "Уно",
                "price": 800.0,
                "quantity": 25,
                "description": "Классическая карточная игра для всей семьи"
            },
            {
                "category_id": categories[3].id,
                "name": "Шакал",
                "price": 2200.0,
                "quantity": 12,
                "description": "Игра про пиратов и поиск сокровищ"
            },
            {
                "category_id": categories[2].id,
                "name": "Имаджинариум",
                "price": 1900.0,
                "quantity": 18,
                "description": "Игра на ассоциации для большой компании"
            },
            {
                "category_id": categories[4].id,
                "name": "Codenames",
                "price": 1600.0,
                "quantity": 14,
                "description": "Командная игра в слова и ассоциации"
            },
            {
                "category_id": categories[0].id,
                "name": "Ticket to Ride",
                "price": 3500.0,
                "quantity": 7,
                "description": "Стратегическая игра о строительстве железных дорог"
            },
            {
                "category_id": categories[2].id,
                "name": "Активити",
                "price": 1700.0,
                "quantity": 22,
                "description": "Веселая семейная игра на объяснение слов"
            }
        ]

        products = []
        for product_data in products_data:
            product = Product(**product_data)
            db.add(product)
            products.append(product)

        db.commit()
        for product in products:
            db.refresh(product)

        print(f"Created {len(products)} products")

        # Create orders with order items
        orders_data = []
        for i in range(15):
            order = Order(
                order_date=datetime.utcnow() - timedelta(days=random.randint(0, 20))
            )
            db.add(order)
            db.flush()  # Get order ID

            # Add 1-3 items per order
            num_items = random.randint(1, 3)
            for _ in range(num_items):
                product = random.choice(products)
                quantity = random.randint(5, 20)
                order_item = OrderItem(
                    product_id=product.id,
                    order_id=order.id,
                    price=product.price,
                    quantity=quantity
                )
                db.add(order_item)

            orders_data.append(order)

        db.commit()
        print(f"Created {len(orders_data)} orders with items")

        # Create sales with sale items
        sales_data = []
        for i in range(10):
            sale = Sale(
                sale_date=datetime.utcnow() - timedelta(days=random.randint(0, 30))
            )
            db.add(sale)
            db.flush()  # Get sale ID

            # Add 1-3 items per sale
            num_items = random.randint(1, 3)
            for _ in range(num_items):
                product = random.choice(products)
                quantity = random.randint(1, 3)
                sale_item = SaleItem(
                    product_id=product.id,
                    sale_id=sale.id,
                    quantity=quantity
                )
                db.add(sale_item)

            sales_data.append(sale)

        db.commit()
        print(f"Created {len(sales_data)} sales with items")

        print("Mock data seeded successfully")

    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("Starting database initialization...")
    drop_and_create_tables()
    seed_mock_data()
    print("Database initialization completed!")

