from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QGraphicsDropShadowEffect, QSizePolicy, QMessageBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from shared.constants import TEXT_COLOR, PRIMARY_COLOR, BEIGE_LIGHT
from shared.ui.button import PrimaryButton


class ProductCard(QWidget):
    """Product card with name, description, price, quantity control, and delete button"""
    add_to_cart_clicked = Signal(int, str, float, int)  # product_id, name, price, max_quantity
    delete_clicked = Signal(int)  # product_id

    def __init__(self, product_id: int, name: str, description: str, price: float, quantity: int, parent=None):
        super().__init__(parent)
        self.product_id = product_id
        self.product_name = name
        self.description = description or "Нет описания"
        self.price = price
        self.quantity = quantity
        self.init_ui()

    def init_ui(self):
        # Card size
        self.setFixedSize(300, 350)

        # Enable styled background
        self.setAttribute(Qt.WA_StyledBackground, True)

        # Add shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)

        # Stylesheet
        self.setStyleSheet(f"""
            ProductCard {{
                background-color: #FFFFFF;
                border-radius: 12px;
            }}
            ProductCard:hover {{
                background-color: #FFF8F0;
            }}
        """)

        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(10)

        # Top row: Name and Delete button
        top_layout = QHBoxLayout()
        top_layout.setSpacing(10)

        # Product name
        self.name_label = QLabel(self.product_name)
        self.name_label.setWordWrap(True)
        self.name_label.setAlignment(Qt.AlignLeft)
        self.name_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.name_label.setStyleSheet(f"""
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 18px;
                font-weight: bold;
                background-color: transparent;
            }}
        """)
        top_layout.addWidget(self.name_label, 1)

        # Delete button (X)
        self.delete_btn = QPushButton("×")
        self.delete_btn.setFixedSize(30, 30)
        self.delete_btn.setCursor(Qt.PointingHandCursor)
        self.delete_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {TEXT_COLOR};
                font-size: 24px;
                font-weight: bold;
                border: none;
                border-radius: 15px;
            }}
            QPushButton:hover {{
                background-color: #FFEBEE;
                color: #C62828;
            }}
        """)
        self.delete_btn.clicked.connect(self._on_delete)
        top_layout.addWidget(self.delete_btn, 0, Qt.AlignTop)

        main_layout.addLayout(top_layout)

        # Description
        self.desc_label = QLabel(self.description)
        self.desc_label.setWordWrap(True)
        self.desc_label.setAlignment(Qt.AlignLeft)
        self.desc_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.desc_label.setStyleSheet(f"""
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 13px;
                background-color: transparent;
            }}
        """)
        main_layout.addWidget(self.desc_label)

        # Price
        self.price_label = QLabel(f"{self.price:.2f} руб.")
        self.price_label.setStyleSheet(f"""
            QLabel {{
                color: {PRIMARY_COLOR};
                font-size: 16px;
                font-weight: bold;
                background-color: transparent;
            }}
        """)
        main_layout.addWidget(self.price_label)

        main_layout.addStretch()

        # Quantity control (read-only text)
        qty_layout = QHBoxLayout()
        qty_layout.setSpacing(10)

        qty_label = QLabel("В наличии:")
        qty_label.setStyleSheet(f"""
            QLabel {{
                font-size: 13px;
                color: {TEXT_COLOR};
                background-color: transparent;
            }}
        """)
        qty_layout.addWidget(qty_label)

        self.quantity_label = QLabel(str(self.quantity))
        self.quantity_label.setStyleSheet(f"""
            QLabel {{
                padding: 5px 10px;
                font-size: 14px;
                font-weight: bold;
                color: {TEXT_COLOR};
                background-color: transparent;
            }}
        """)
        qty_layout.addWidget(self.quantity_label)

        qty_layout.addStretch()

        main_layout.addLayout(qty_layout)

        # Add to cart button
        self.add_btn = PrimaryButton("Добавить в корзину")
        self.add_btn.clicked.connect(self._on_add_to_cart)
        main_layout.addWidget(self.add_btn)


    def _on_add_to_cart(self):
        if self.quantity > 0:
            self.add_to_cart_clicked.emit(self.product_id, self.product_name, self.price, self.quantity)
        else:
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("Недоступно")
            msg_box.setText("Товара нет в наличии")
            msg_box.setStandardButtons(QMessageBox.Ok)
            msg_box.setStyleSheet(f"""
                QMessageBox {{
                    background-color: {BEIGE_LIGHT};
                }}
                QLabel {{
                    color: {TEXT_COLOR};
                    font-size: 14px;
                }}
                QPushButton {{
                    background-color: {PRIMARY_COLOR};
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 8px 16px;
                    font-size: 14px;
                    min-width: 80px;
                }}
                QPushButton:hover {{
                    background-color: #8B4513;
                }}
            """)
            msg_box.exec()


    def _on_delete(self):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Удаление товара")
        msg_box.setText(f"Вы уверены, что хотите удалить товар '{self.product_name}'?")
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box.setDefaultButton(QMessageBox.No)
        msg_box.setStyleSheet(f"""
            QMessageBox {{
                background-color: {BEIGE_LIGHT};
            }}
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 14px;
            }}
            QPushButton {{
                background-color: {PRIMARY_COLOR};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background-color: #8B4513;
            }}
        """)

        reply = msg_box.exec()
        if reply == QMessageBox.Yes:
            self.delete_clicked.emit(self.product_id)

    def update_quantity(self, new_quantity: int):
        """Update quantity from external source"""
        self.quantity = new_quantity
        self.quantity_label.setText(str(new_quantity))

