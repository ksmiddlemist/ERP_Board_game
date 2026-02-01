from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea
from PySide6.QtCore import Qt
from shared.constants import BEIGE_LIGHT, TEXT_COLOR
from shared.workers import APIWorker
from modules.sales.sale_card import SaleCard
from api.sales_api import SalesAPI
from api.products_api import ProductsAPI
from datetime import datetime


class SalesModule(QWidget):
    """Sales screen showing all sales grouped by transaction"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.sales = []
        self.products = {}  # Cache for product info
        self.sales_worker = None
        self.products_worker = None
        self.init_ui()

    def showEvent(self, event):
        """Load sales when screen is shown"""
        super().showEvent(event)
        self.load_sales()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        # Title
        title = QLabel("Продажи")
        title.setStyleSheet(f"""
            color: {TEXT_COLOR};
            font-size: 28px;
            font-weight: bold;
        """)
        layout.addWidget(title)

        # Scroll area for sales
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
        """)

        # Container for sale cards
        self.sales_container = QWidget()
        self.sales_container.setStyleSheet("background-color: transparent;")
        self.sales_layout = QVBoxLayout(self.sales_container)
        self.sales_layout.setContentsMargins(0, 0, 0, 0)
        self.sales_layout.setSpacing(15)
        self.sales_layout.setAlignment(Qt.AlignTop)

        self.scroll_area.setWidget(self.sales_container)
        layout.addWidget(self.scroll_area)

        self.setStyleSheet(f"background-color: {BEIGE_LIGHT};")

    def load_sales(self):
        """Load all sales from backend"""
        if self.sales_worker and self.sales_worker.isRunning():
            self.sales_worker.terminate()
            self.sales_worker.wait()

        print("Loading sales...")
        self.sales_worker = APIWorker(SalesAPI.get_all, skip=0, limit=1000)
        self.sales_worker.finished.connect(self._on_sales_loaded)
        self.sales_worker.error.connect(self._on_sales_error)
        self.sales_worker.start()

    def _on_sales_loaded(self, sales):
        """Handle loaded sales"""
        self.sales = sales
        print(f"Loaded {len(sales)} sales")

        if not sales:
            self.display_empty_message()
            return

        # Load product info to get product names
        self.load_products()

    def load_products(self):
        """Load all products to get names"""
        if self.products_worker and self.products_worker.isRunning():
            self.products_worker.terminate()
            self.products_worker.wait()

        print("Loading products for sales...")
        self.products_worker = APIWorker(ProductsAPI.get_all, skip=0, limit=1000)
        self.products_worker.finished.connect(self._on_products_loaded)
        self.products_worker.error.connect(self._on_products_error)
        self.products_worker.start()

    def _on_products_loaded(self, products):
        """Handle loaded products and display sales"""
        # Create product lookup dictionary
        self.products = {p['id']: p for p in products}
        print(f"Loaded {len(products)} products")

        # Now display sales with product names
        self.display_sales()

    def _on_sales_error(self, error):
        """Handle sales loading error"""
        print(f"Error loading sales: {error}")
        self.display_empty_message()

    def _on_products_error(self, error):
        """Handle products loading error"""
        print(f"Error loading products: {error}")
        # Display sales anyway, but without product names
        self.display_sales()

    def display_sales(self):
        """Display sales with their items"""
        # Clear existing cards
        self.clear_sales()

        if not self.sales:
            self.display_empty_message()
            return

        # Create card for each sale
        for sale in sorted(self.sales, key=lambda x: x['sale_date'], reverse=True):
            # Parse sale_date
            if isinstance(sale['sale_date'], str):
                sale_dt = datetime.fromisoformat(sale['sale_date'].replace('Z', '+00:00'))
            else:
                sale_dt = sale['sale_date']

            # Prepare items with product names and prices
            items = []
            for item in sale.get('items', []):
                product = self.products.get(item['product_id'])
                product_name = product['name'] if product else f"Товар #{item['product_id']}"
                product_price = product['price'] if product else 0

                items.append({
                    'product_name': product_name,
                    'quantity': item['quantity'],
                    'sale_price': product_price  # Use current product price
                })

            # Create sale card
            card = SaleCard(sale_dt, items)
            self.sales_layout.addWidget(card)

        # Add stretch at the end
        self.sales_layout.addStretch()


    def clear_sales(self):
        """Remove all sale cards from layout"""
        while self.sales_layout.count():
            item = self.sales_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def display_empty_message(self):
        """Display message when no sales available"""
        self.clear_sales()

        empty_label = QLabel("Продажи не найдены")
        empty_label.setAlignment(Qt.AlignCenter)
        empty_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            font-size: 18px;
        """)
        self.sales_layout.addWidget(empty_label)
        self.sales_layout.addStretch()

    def closeEvent(self, event):
        """Clean up workers on close"""
        if self.sales_worker and self.sales_worker.isRunning():
            self.sales_worker.quit()
            self.sales_worker.wait()

        if self.products_worker and self.products_worker.isRunning():
            self.products_worker.quit()
            self.products_worker.wait()

        super().closeEvent(event)

