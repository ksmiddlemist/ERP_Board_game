from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QComboBox, QPushButton)
from PySide6.QtCore import Qt
from shared.constants import BEIGE_LIGHT, TEXT_COLOR, PRIMARY_COLOR, BEIGE_DARKER
from shared.workers import APIWorker
from shared.ui.order_sidebar import OrderSidebar
from modules.orders.order_tab import OrderTab
from api.products_api import ProductsAPI
from api.orders_api import OrdersAPI
from datetime import datetime


class OrdersModule(QWidget):
    """Orders screen with product selection and order tabs"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.products = []
        self.orders = []  # All orders from backend
        self.order_tabs = {}  # {order_date_str: {'tab': OrderTab, 'items': []}}
        self.selected_order_date = None  # Currently selected order tab
        self.is_viewing_history = False  # Track if viewing history or creating new order
        self.products_worker = None
        self.orders_worker = None
        self.create_worker = None
        self.init_ui()

    def showEvent(self, event):
        """Load data when screen is shown"""
        super().showEvent(event)
        # Load products first, then orders will be loaded when products finish
        self.load_products()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Left side: product selection and tabs
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(40, 40, 40, 40)
        left_layout.setSpacing(20)

        # Title
        title = QLabel("Заказы")
        title.setStyleSheet(f"""
            color: {TEXT_COLOR};
            font-size: 28px;
            font-weight: bold;
        """)
        left_layout.addWidget(title)

        # Product dropdown
        product_label = QLabel("Выберите товар:")
        product_label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 16px;")
        left_layout.addWidget(product_label)

        self.product_combo = QComboBox()
        self.product_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {BEIGE_DARKER};
                color: {TEXT_COLOR};
                border: 1px solid {TEXT_COLOR};
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }}
            QComboBox:hover {{
                border: 2px solid {PRIMARY_COLOR};
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QComboBox QAbstractItemView {{
                background-color: {BEIGE_DARKER};
                color: {TEXT_COLOR};
                selection-background-color: {PRIMARY_COLOR};
                selection-color: white;
            }}
        """)
        left_layout.addWidget(self.product_combo)

        # Add button
        add_btn = QPushButton("Добавить")
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BEIGE_DARKER};
                color: {TEXT_COLOR};
                border: 2px solid {TEXT_COLOR};
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {TEXT_COLOR};
                color: {BEIGE_LIGHT};
            }}
        """)
        add_btn.clicked.connect(self._on_add_clicked)
        left_layout.addWidget(add_btn)

        # Add stretch to push everything to top
        left_layout.addStretch()

        main_layout.addWidget(left_widget, 1)

        # Right side: order sidebar
        self.order_sidebar = OrderSidebar()
        self.order_sidebar.order_placed.connect(self._on_order_placed)
        self.order_sidebar.tab_clicked.connect(self._on_tab_clicked)
        self.order_sidebar.show()  # Always show sidebar now
        main_layout.addWidget(self.order_sidebar)

        self.setStyleSheet(f"background-color: {BEIGE_LIGHT};")

    def load_products(self):
        """Load all products"""
        if self.products_worker and self.products_worker.isRunning():
            self.products_worker.terminate()
            self.products_worker.wait()

        print("Loading products...")
        self.products_worker = APIWorker(ProductsAPI.get_all, skip=0, limit=1000)
        self.products_worker.finished.connect(self._on_products_loaded)
        self.products_worker.error.connect(self._on_products_error)
        self.products_worker.start()

    def _on_products_loaded(self, products):
        """Handle loaded products"""
        self.products = products
        print(f"Loaded {len(products)} products")

        self.product_combo.clear()
        for product in products:
            self.product_combo.addItem(product['name'], product['id'])

        # Load orders after products are loaded to ensure names are available
        if not self.orders:
            print("Loading orders after products...")
            self.load_orders()
        else:
            # Rebuild tabs if orders already loaded (to get correct product names)
            print("Rebuilding order tabs with product names...")
            self._build_order_tabs()

    def _on_products_error(self, error):
        """Handle products loading error"""
        print(f"Error loading products: {error}")

    def load_orders(self):
        """Load all orders from backend"""
        if self.orders_worker and self.orders_worker.isRunning():
            self.orders_worker.terminate()
            self.orders_worker.wait()

        print("Loading orders...")
        self.orders_worker = APIWorker(OrdersAPI.get_all, skip=0, limit=1000)
        self.orders_worker.finished.connect(self._on_orders_loaded)
        self.orders_worker.error.connect(self._on_orders_error)
        self.orders_worker.start()

    def _on_orders_loaded(self, orders):
        """Handle loaded orders"""
        self.orders = orders
        print(f"Loaded {len(orders)} orders")
        self._build_order_tabs()

    def _on_orders_error(self, error):
        """Handle orders loading error"""
        print(f"Error loading orders: {error}")

    def _build_order_tabs(self):
        """Build order tabs from orders"""
        # Clear existing tabs in sidebar
        self.order_tabs = {}
        self.order_sidebar.clear_tabs()

        if not self.orders:
            # No orders - show sidebar in edit mode with no tabs
            self.order_sidebar.set_history_mode(False)
            self.order_sidebar.clear()
            return

        # Create tabs for each order
        for order in sorted(self.orders, key=lambda x: x['order_date'], reverse=True):
            # Parse order_date
            if isinstance(order['order_date'], str):
                order_dt = datetime.fromisoformat(order['order_date'].replace('Z', '+00:00'))
            else:
                order_dt = order['order_date']

            # Get product names for items
            items_with_names = []
            for item in order.get('items', []):
                product = next((p for p in self.products if p['id'] == item['product_id']), None)
                product_name = product['name'] if product else f"Товар #{item['product_id']}"
                items_with_names.append({
                    'product_id': item['product_id'],
                    'name': product_name,
                    'quantity': item['quantity'],
                    'price': item.get('price', 0)
                })

            # Create tab
            tab = OrderTab(order['id'], order_dt)

            # Add tab to sidebar
            self.order_sidebar.add_tab(tab)

            # Store tab and items
            order_date_str = order_dt.isoformat()
            self.order_tabs[order_date_str] = {
                'items': items_with_names,
                'datetime': order_dt
            }

        # Clear sidebar items (no selection by default)
        self.order_sidebar.set_history_mode(False)
        self.order_sidebar.clear()

    def _on_add_clicked(self):
        """Handle add button click"""
        if self.product_combo.currentIndex() < 0:
            return

        product_id = self.product_combo.currentData()
        product_name = self.product_combo.currentText()

        # If we were viewing history, clear sidebar and switch to new order mode
        if self.is_viewing_history:
            self.order_sidebar.clear()
            self.is_viewing_history = False

        # Deselect all tabs
        self.order_sidebar.deselect_all_tabs()
        self.selected_order_date = None

        # Switch to edit mode
        self.order_sidebar.set_history_mode(False)
        self.order_sidebar.reset_title()  # Reset to "Заказ"

        # Add new item to sidebar
        self.order_sidebar.add_item(product_id, product_name, 1)

    def _on_tab_clicked(self, order_time):
        """Handle tab click from sidebar"""
        order_date_str = order_time.isoformat()

        # Store selected date and mark as viewing history
        self.selected_order_date = order_date_str
        self.is_viewing_history = True

        # Load items into sidebar (history mode)
        if order_date_str in self.order_tabs:
            items = self.order_tabs[order_date_str]['items']
            self.order_sidebar.set_history_mode(True)

            # Format date for title
            dt = self.order_tabs[order_date_str]['datetime']
            months = [
                "янв", "фев", "мар", "апр", "мая", "июн",
                "июл", "авг", "сен", "окт", "ноя", "дек"
            ]
            day = dt.day
            month = months[dt.month - 1]
            year = dt.year
            hour = dt.hour
            minute = dt.minute
            formatted_date = f"{day} {month} {year}, {hour:02d}:{minute:02d}"

            self.order_sidebar.set_title(f"Заказ от {formatted_date}")
            self.order_sidebar.load_items(items)

    def _on_order_placed(self):
        """Handle order placed (create single order with multiple items)"""
        items = self.order_sidebar.get_all_items()

        if not items:
            return

        print(f"Creating order with {len(items)} items...")

        # Reset viewing history flag
        self.is_viewing_history = False

        # Create order items array
        order_items = []
        for item in items:
            # Get product to fetch its price
            product = next((p for p in self.products if p['id'] == item['product_id']), None)
            if product:
                order_items.append({
                    "product_id": item['product_id'],
                    "price": product['price'],  # Default price from product
                    "quantity": item['quantity']
                })

        # Create single order with all items
        order_data = {
            "items": order_items
        }

        worker = APIWorker(OrdersAPI.create, order_data)
        worker.finished.connect(lambda: self._on_order_created(worker))
        worker.error.connect(lambda err: self._on_order_error(err, worker))

        if not hasattr(self, 'create_workers'):
            self.create_workers = []
        self.create_workers.append(worker)
        worker.start()

    def _on_order_created(self, worker):
        """Handle successful order creation"""
        print("Order created successfully")
        # Remove worker from list
        if hasattr(self, 'create_workers') and worker in self.create_workers:
            self.create_workers.remove(worker)
        # Clear sidebar and reload
        self.order_sidebar.clear()
        self.load_orders()

    def _on_order_error(self, err, worker):
        """Handle order creation error"""
        print(f"Error creating order: {err}")
        # Remove worker from list
        if hasattr(self, 'create_workers') and worker in self.create_workers:
            self.create_workers.remove(worker)

    def closeEvent(self, event):
        """Clean up workers on close"""
        if self.products_worker and self.products_worker.isRunning():
            self.products_worker.quit()
            self.products_worker.wait()

        if self.orders_worker and self.orders_worker.isRunning():
            self.orders_worker.quit()
            self.orders_worker.wait()

        if hasattr(self, 'create_workers'):
            for worker in self.create_workers[:]:
                if worker.isRunning():
                    worker.quit()
                    worker.wait()
            self.create_workers.clear()

        super().closeEvent(event)

