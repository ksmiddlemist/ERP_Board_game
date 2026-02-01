from sqlalchemy import Column, Integer, Float, ForeignKey
from database import Base


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)

