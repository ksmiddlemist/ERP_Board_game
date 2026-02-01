from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QSpinBox
)
from PySide6.QtCore import Qt, Signal
from shared.constants import BEIGE_MEDIUM, TEXT_COLOR, PRIMARY_COLOR
from shared.ui.button import PrimaryButton
from shared.cart_manager import CartManager


class CartItemWidget(QWidget):
    """Single cart item row"""
    quantity_changed = Signal(int, int)  # product_id, new_quantity

    def __init__(self, product_id: int, name: str, price: float, quantity: int, max_quantity: int, parent=None):
        super().__init__(parent)
        self.product_id = product_id
        self.max_quantity = max_quantity
        self.init_ui(name, price, quantity)

    def init_ui(self, name: str, price: float, quantity: int):
        self.setStyleSheet("background-color: transparent;")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # Product name
        name_label = QLabel(name)
        name_label.setWordWrap(True)
        name_label.setStyleSheet(f"""
            QLabel {{
                font-size: 13px;
                font-weight: 600;
                color: {TEXT_COLOR};
                background-color: transparent;
            }}
        """)
        layout.addWidget(name_label, 2)

        # Quantity spinner
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setMinimum(0)
        self.quantity_spin.setMaximum(self.max_quantity)
        self.quantity_spin.setValue(quantity)
        self.quantity_spin.setFixedWidth(60)
        self.quantity_spin.setStyleSheet(f"""
            QSpinBox {{
                padding: 4px;
                font-size: 12px;
                color: {TEXT_COLOR};
                background-color: transparent;
                border: 1px solid #C8B299;
                border-radius: 4px;
            }}
        """)
        self.quantity_spin.valueChanged.connect(self._on_quantity_changed)
        layout.addWidget(self.quantity_spin)

        # Price label
        total_price = price * quantity
        self.price_label = QLabel(f"{total_price:.2f} р")
        self.price_label.setStyleSheet(f"""
            QLabel {{
                font-size: 12px;
                font-weight: bold;
                color: {PRIMARY_COLOR};
                background-color: transparent;
            }}
        """)
        self.price_label.setFixedWidth(70)
        layout.addWidget(self.price_label)

    def _on_quantity_changed(self, value: int):
        self.quantity_changed.emit(self.product_id, value)


class CartSidebar(QWidget):
    """Right sidebar showing cart items"""
    checkout_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.cart_manager = CartManager()
        self.cart_manager.cart_changed.connect(self.refresh_cart)
        self.init_ui()

    def init_ui(self):
        self.setFixedWidth(320)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"""
            CartSidebar {{
                background-color: {BEIGE_MEDIUM};
                border-left: 1px solid #C8B299;
            }}
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        # Title
        title = QLabel("Корзина")
        title.setStyleSheet(f"""
            QLabel {{
                font-size: 24px;
                font-weight: bold;
                color: {TEXT_COLOR};
                background-color: transparent;
            }}
        """)
        main_layout.addWidget(title)

        # Scroll area for cart items
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
        """)

        # Container for cart items
        self.items_container = QWidget()
        self.items_layout = QVBoxLayout(self.items_container)
        self.items_layout.setSpacing(10)
        self.items_layout.setAlignment(Qt.AlignTop)
        self.items_container.setStyleSheet("background-color: transparent;")

        scroll_area.setWidget(self.items_container)
        main_layout.addWidget(scroll_area, 1)

        # Total price
        self.total_label = QLabel("Итого: 0.00 руб.")
        self.total_label.setStyleSheet(f"""
            QLabel {{
                font-size: 18px;
                font-weight: bold;
                color: {TEXT_COLOR};
                background-color: transparent;
            }}
        """)
        main_layout.addWidget(self.total_label)

        # Checkout button
        self.checkout_btn = PrimaryButton("На продажу")
        self.checkout_btn.clicked.connect(self._on_checkout)
        main_layout.addWidget(self.checkout_btn)

        self.refresh_cart()

    def refresh_cart(self):
        """Refresh cart display"""
        # Clear existing items
        while self.items_layout.count():
            item = self.items_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Add cart items
        cart_items = self.cart_manager.get_all_items()

        if not cart_items:
            empty_label = QLabel("Корзина пуста")
            empty_label.setStyleSheet(f"""
                font-size: 14px;
                color: {TEXT_COLOR};
                padding: 20px;
            """)
            empty_label.setAlignment(Qt.AlignCenter)
            self.items_layout.addWidget(empty_label)
            self.total_label.setText("Итого: 0.00 руб.")
            return

        for cart_item in cart_items:
            item_widget = CartItemWidget(
                cart_item.product_id,
                cart_item.name,
                cart_item.price,
                cart_item.quantity,
                cart_item.max_quantity
            )
            item_widget.quantity_changed.connect(self._on_item_quantity_changed)
            self.items_layout.addWidget(item_widget)

        # Update total
        total = self.cart_manager.get_total_price()
        self.total_label.setText(f"Итого: {total:.2f} руб.")

    def _on_item_quantity_changed(self, product_id: int, quantity: int):
        self.cart_manager.update_quantity(product_id, quantity)

    def _on_checkout(self):
        if not self.cart_manager.is_empty():
            self.checkout_clicked.emit()

