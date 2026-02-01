from .category_controller import router as category_router

__all__ = ["category_router", "product_router", "sale_router", "order_router"]

from .order_controller import router as order_router
from .sale_controller import router as sale_router
from .product_controller import router as product_router

