from PySide6.QtCore import QObject, Signal
from typing import Dict, List


class CartItem:
    def __init__(self, product_id: int, name: str, price: float, quantity: int, max_quantity: int):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.quantity = quantity
        self.max_quantity = max_quantity

    def total_price(self) -> float:
        return self.price * self.quantity

    def to_dict(self) -> Dict:
        return {
            "product_id": self.product_id,
            "name": self.name,
            "price": self.price,
            "quantity": self.quantity,
            "max_quantity": self.max_quantity
        }


class CartManager(QObject):
    """Singleton state manager for shopping cart"""
    cart_changed = Signal()

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        super().__init__()
        self._cart: Dict[int, CartItem] = {}
        self._initialized = True

    def add_item(self, product_id: int, name: str, price: float, quantity: int, max_quantity: int):
        """Add item to cart or update quantity"""
        if product_id in self._cart:
            # Update quantity but don't exceed max
            new_quantity = min(self._cart[product_id].quantity + quantity, max_quantity)
            self._cart[product_id].quantity = new_quantity
            self._cart[product_id].max_quantity = max_quantity  # Update max in case it changed
        else:
            self._cart[product_id] = CartItem(product_id, name, price, min(quantity, max_quantity), max_quantity)

        self.cart_changed.emit()

    def update_quantity(self, product_id: int, quantity: int) -> bool:
        """Update item quantity. Returns False if invalid"""
        if product_id not in self._cart:
            return False

        cart_item = self._cart[product_id]

        # Remove if quantity is 0 or less
        if quantity <= 0:
            del self._cart[product_id]
            self.cart_changed.emit()
            return True

        # Don't allow more than max
        if quantity > cart_item.max_quantity:
            return False

        cart_item.quantity = quantity
        self.cart_changed.emit()
        return True

    def remove_item(self, product_id: int):
        """Remove item from cart"""
        if product_id in self._cart:
            del self._cart[product_id]
            self.cart_changed.emit()

    def get_item(self, product_id: int) -> CartItem:
        """Get cart item by product_id"""
        return self._cart.get(product_id)

    def get_all_items(self) -> List[CartItem]:
        """Get all items in cart"""
        return list(self._cart.values())

    def get_total_price(self) -> float:
        """Calculate total cart price"""
        return sum(item.total_price() for item in self._cart.values())

    def get_item_count(self) -> int:
        """Get number of different items in cart"""
        return len(self._cart)

    def clear(self):
        """Clear entire cart"""
        self._cart.clear()
        self.cart_changed.emit()

    def is_empty(self) -> bool:
        """Check if cart is empty"""
        return len(self._cart) == 0

    def update_max_quantity(self, product_id: int, new_max: int):
        """Update max quantity for item (when stock changes)"""
        if product_id in self._cart:
            cart_item = self._cart[product_id]
            cart_item.max_quantity = new_max
            # Adjust quantity if it exceeds new max
            if cart_item.quantity > new_max:
                if new_max <= 0:
                    del self._cart[product_id]
                else:
                    cart_item.quantity = new_max
                self.cart_changed.emit()

