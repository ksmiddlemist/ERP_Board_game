from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt
from shared.constants import TEXT_COLOR, TEXT_SECONDARY, PRIMARY_COLOR
from datetime import datetime


class SaleCard(QWidget):
    """Card displaying a grouped sale with multiple items"""

    def __init__(self, sale_date: datetime, items: list, parent=None):
        """
        Args:
            sale_date: datetime of the sale
            items: list of dicts with keys: product_name, quantity, sale_price
        """
        super().__init__(parent)
        self.sale_date = sale_date
        self.items = items
        self.total_price = sum(item['sale_price'] * item['quantity'] for item in items)

        self.init_ui()

        # IMPORTANT: Enable styled background for QWidget
        self.setAttribute(Qt.WA_StyledBackground, True)

        # Set white background with border radius
        self.setStyleSheet("""
            SaleCard {
                background-color: #FFFFFF;
                border-radius: 12px;
            }
        """)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        # Sale date and time
        date_label = QLabel(self._format_date(self.sale_date))
        date_label.setStyleSheet(f"""
            QLabel {{
                color: {PRIMARY_COLOR};
                font-size: 13px;
                font-weight: bold;
                background-color: transparent;
            }}
        """)
        layout.addWidget(date_label)

        # Separator line after date
        separator = QFrame()
        separator.setFixedHeight(1)
        separator.setStyleSheet(f"background-color: {TEXT_SECONDARY};")
        layout.addWidget(separator)

        # Items list
        for item in self.items:
            item_widget = self._create_item_widget(item)
            layout.addWidget(item_widget)

        # Separator line before total
        separator2 = QFrame()
        separator2.setFixedHeight(1)
        separator2.setStyleSheet(f"background-color: {TEXT_SECONDARY};")
        layout.addWidget(separator2)

        # Total price
        total_label = QLabel(f"Итого: {self.total_price:.2f} ₽")
        total_label.setStyleSheet(f"""
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 14px;
                font-weight: bold;
                background-color: transparent;
            }}
        """)
        layout.addWidget(total_label)


    def _create_item_widget(self, item: dict) -> QWidget:
        """Create a widget for a single item in the sale"""
        item_widget = QWidget()
        item_layout = QVBoxLayout(item_widget)
        item_layout.setContentsMargins(0, 3, 0, 3)
        item_layout.setSpacing(2)

        # Product name
        name_label = QLabel(item['product_name'])
        name_label.setStyleSheet(f"""
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 13px;
                font-weight: 600;
                background-color: transparent;
            }}
        """)
        item_layout.addWidget(name_label)

        # Quantity and price
        quantity_price = f"{item['quantity']} шт. × {item['sale_price']:.2f} ₽ = {item['quantity'] * item['sale_price']:.2f} ₽"
        detail_label = QLabel(quantity_price)
        detail_label.setStyleSheet(f"""
            QLabel {{
                color: {TEXT_SECONDARY};
                font-size: 12px;
                background-color: transparent;
            }}
        """)
        item_layout.addWidget(detail_label)

        item_widget.setStyleSheet("background-color: transparent;")
        return item_widget

    def _format_date(self, dt: datetime) -> str:
        """Format datetime to readable string"""
        # Format: "28 января 2026, 15:30"
        months = [
            "января", "февраля", "марта", "апреля", "мая", "июня",
            "июля", "августа", "сентября", "октября", "ноября", "декабря"
        ]

        day = dt.day
        month = months[dt.month - 1]
        year = dt.year
        hour = dt.hour
        minute = dt.minute

        return f"{day} {month} {year}, {hour:02d}:{minute:02d}"
