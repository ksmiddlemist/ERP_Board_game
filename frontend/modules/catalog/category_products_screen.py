from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QMessageBox
from PySide6.QtCore import Qt, QTimer
from shared.constants import BEIGE_LIGHT, TEXT_COLOR, PRIMARY_COLOR
from shared.ui.grid_with_search import GridWithSearch
from shared.ui.cart_sidebar import CartSidebar
from shared.workers import APIWorker
from shared.cart_manager import CartManager
from modules.catalog.product_card import ProductCard
from modules.catalog.add_product_dialog import AddProductDialog
from api.products_api import ProductsAPI
from api.sales_api import SalesAPI


class CategoryProductsScreen(QWidget):
    """Screen showing products of a specific category"""

    def __init__(self, category_id: int, category_name: str, catalog_module=None, parent=None):
        super().__init__(parent)
        self.category_id = category_id
        self.category_name = category_name
        self.catalog_module = catalog_module  # Reference to CatalogModule
        self.products = []
        self.api_worker = None
        self.delete_workers = []  # Keep references to delete workers
        self.quantity_workers = []  # Keep references to quantity update workers
        self.sales_workers = []  # Keep references to sales workers
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.timeout.connect(self._perform_search)
        self.current_search_query = ""
        self.cart_manager = CartManager()
        self.init_ui()

    def closeEvent(self, event):
        """Clean up workers when widget is closed"""
        self._cleanup_workers()
        super().closeEvent(event)

    def _cleanup_workers(self):
        """Terminate all running workers"""
        # Stop main API worker
        if self.api_worker and self.api_worker.isRunning():
            self.api_worker.finished.disconnect()
            self.api_worker.error.disconnect()
            self.api_worker.quit()
            self.api_worker.wait()

        # Stop all delete workers
        for worker in self.delete_workers[:]:
            if worker.isRunning():
                worker.finished.disconnect()
                worker.error.disconnect()
                worker.quit()
                worker.wait()
        self.delete_workers.clear()

        # Stop all quantity workers
        for worker in self.quantity_workers[:]:
            if worker.isRunning():
                worker.finished.disconnect()
                worker.error.disconnect()
                worker.quit()
                worker.wait()
        self.quantity_workers.clear()

        # Stop all sales workers
        for worker in self.sales_workers[:]:
            if worker.isRunning():
                worker.finished.disconnect()
                worker.error.disconnect()
                worker.quit()
                worker.wait()
        self.sales_workers.clear()

    def showEvent(self, event):
        """Load products when screen is shown"""
        super().showEvent(event)
        self.load_products()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Left side: products grid
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(40, 40, 40, 40)
        left_layout.setSpacing(20)

        # Back button and search in horizontal layout
        header_layout = QHBoxLayout()
        header_layout.setSpacing(20)

        back_btn = QPushButton("← Назад")
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {PRIMARY_COLOR};
                border: none;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                text-align: left;
            }}
            QPushButton:hover {{
                background-color: {BEIGE_LIGHT};
            }}
        """)
        back_btn.clicked.connect(self._on_back_clicked)
        header_layout.addWidget(back_btn, 0)

        # Grid with search (without title)
        self.grid = GridWithSearch(title="", placeholder="Поиск товаров...")
        self.grid.search_changed.connect(self.on_search_changed)
        header_layout.addWidget(self.grid.search_input, 1)

        # Add product button
        add_product_btn = QPushButton("+ Добавить товар")
        add_product_btn.setCursor(Qt.PointingHandCursor)
        add_product_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {PRIMARY_COLOR};
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
            }}
            QPushButton:hover {{
                background-color: #8B4513;
            }}
        """)
        add_product_btn.clicked.connect(self._on_add_product_clicked)
        header_layout.addWidget(add_product_btn, 0)


        left_layout.addLayout(header_layout)

        # Grid container for products
        left_layout.addWidget(self.grid.scroll_area, 1)

        main_layout.addWidget(left_widget, 1)

        # Right side: cart sidebar (conditionally shown)
        self.cart_sidebar = CartSidebar()
        self.cart_sidebar.checkout_clicked.connect(self._on_checkout)
        self.cart_manager.cart_changed.connect(self._update_cart_visibility)

        # Initially hide if cart is empty
        if self.cart_manager.is_empty():
            self.cart_sidebar.hide()

        main_layout.addWidget(self.cart_sidebar)

        self.setStyleSheet(f"background-color: {BEIGE_LIGHT};")

    def _update_cart_visibility(self):
        """Show/hide cart sidebar based on cart contents"""
        if self.cart_manager.is_empty():
            self.cart_sidebar.hide()
        else:
            self.cart_sidebar.show()

    def on_search_changed(self, text: str):
        self.current_search_query = text
        self.search_timer.stop()
        self.search_timer.start(300)

    def _perform_search(self):
        if self.current_search_query.strip():
            self.search_products(self.current_search_query)
        else:
            self.load_products()

    def load_products(self):
        """Load products for this category"""
        if self.api_worker and self.api_worker.isRunning():
            self.api_worker.terminate()
            self.api_worker.wait()

        print(f"Loading products for category {self.category_id}...")
        self.api_worker = APIWorker(ProductsAPI.get_by_category, self.category_id)
        self.api_worker.finished.connect(self._on_products_loaded)
        self.api_worker.error.connect(self._on_api_error)
        self.api_worker.start()

    def search_products(self, query: str):
        """Search products"""
        if self.api_worker and self.api_worker.isRunning():
            self.api_worker.terminate()
            self.api_worker.wait()

        print(f"Searching products: {query}")
        self.api_worker = APIWorker(ProductsAPI.search, query)
        self.api_worker.finished.connect(self._on_search_completed)
        self.api_worker.error.connect(self._on_api_error)
        self.api_worker.start()

    def _on_products_loaded(self, products):
        # Filter by category
        self.products = [p for p in products if p.get('category_id') == self.category_id]
        print(f"Loaded {len(self.products)} products")
        # Fetch quantities for all products
        self._fetch_quantities()

    def _fetch_quantities(self):
        """Fetch quantity for all products"""
        if not self.products:
            self.display_products()
            return

        # Add quantity field to each product by fetching from backend
        self.quantities_to_fetch = len(self.products)
        self.quantities_fetched = 0

        for product in self.products:
            worker = APIWorker(ProductsAPI.get_quantity, product['id'])
            worker.finished.connect(lambda result, p=product: self._on_quantity_fetched(p, result))
            worker.error.connect(lambda err, p=product: self._on_quantity_fetch_error(p, err))
            self.quantity_workers.append(worker)
            worker.start()

    def _on_quantity_fetched(self, product, result):
        """Handle quantity fetch result"""
        product['quantity'] = result.get('quantity', 0)
        self.quantities_fetched += 1

        if self.quantities_fetched >= self.quantities_to_fetch:
            # All quantities fetched, display products
            self.display_products()

    def _on_quantity_fetch_error(self, product, error):
        """Handle quantity fetch error"""
        print(f"Error fetching quantity for product {product['id']}: {error}")
        product['quantity'] = 0  # Default to 0 if error
        self.quantities_fetched += 1

        if self.quantities_fetched >= self.quantities_to_fetch:
            # All quantities fetched, display products
            self.display_products()

    def _on_search_completed(self, products):
        # Filter by category
        self.products = [p for p in products if p.get('category_id') == self.category_id]
        print(f"Search found {len(self.products)} products")
        # Fetch quantities for all products
        self._fetch_quantities()

    def _on_api_error(self, error_message: str):
        print(f"Error: {error_message}")
        self.products = []
        self.display_products()

    def display_products(self):
        """Display products in grid"""
        self.grid.clear_grid()

        if not self.products:
            self.grid.set_empty_message("Товары не найдены")
            return

        for product in self.products:
            card = ProductCard(
                product_id=product['id'],
                name=product['name'],
                description=product.get('description', ''),
                price=product['price'],
                quantity=product['quantity']
            )
            card.add_to_cart_clicked.connect(self._on_add_to_cart)
            card.delete_clicked.connect(self._on_product_deleted)
            self.grid.add_widget(card)


    def _on_add_to_cart(self, product_id: int, name: str, price: float, max_quantity: int):
        """Add product to cart"""
        self.cart_manager.add_item(product_id, name, price, 1, max_quantity)
        print(f"Added {name} to cart")


    def _on_product_deleted(self, product_id: int):
        """Delete product from database"""
        print(f"Deleting product {product_id}")
        worker = APIWorker(ProductsAPI.delete, product_id)
        worker.finished.connect(lambda: self._on_delete_success(product_id, worker))
        worker.error.connect(lambda err: self._on_delete_error(err, worker))
        self.delete_workers.append(worker)
        worker.start()

    def _on_delete_success(self, product_id: int, worker):
        """Handle successful product deletion"""
        print(f"Product {product_id} deleted")
        # Remove from cart if present
        self.cart_manager.remove_item(product_id)
        # Reload products
        self.load_products()
        # Clean up worker
        if worker in self.delete_workers:
            self.delete_workers.remove(worker)

    def _on_delete_error(self, err, worker):
        """Handle delete error"""
        QMessageBox.critical(self, "Ошибка", f"Не удалось удалить товар: {err}")
        # Clean up worker
        if worker in self.delete_workers:
            self.delete_workers.remove(worker)

    def _on_checkout(self):
        """Process checkout - create single sale with multiple items"""
        cart_items = self.cart_manager.get_all_items()

        if not cart_items:
            return

        # Create sale items array
        sale_items = []
        for item in cart_items:
            sale_items.append({
                "product_id": item.product_id,
                "quantity": item.quantity
            })

        # Create single sale with all items
        sale_data = {
            "items": sale_items
        }

        print(f"Creating sale with {len(sale_items)} items...")

        # Create single sale
        worker = APIWorker(SalesAPI.create, sale_data)
        worker.finished.connect(lambda: self._on_sale_created(worker))
        worker.error.connect(lambda err: self._on_sale_error(err, worker))
        self.sales_workers.append(worker)
        worker.start()

    def _on_sale_created(self, worker):
        """Handle successful sale creation"""
        print("Sale created successfully")
        # Show success message
        self._show_success_message()
        # Clear cart and reload
        self.cart_manager.clear()
        self.load_products()
        # Clean up worker
        if worker in self.sales_workers:
            self.sales_workers.remove(worker)

    def _on_sale_error(self, err, worker):
        """Handle sale creation error"""
        QMessageBox.critical(self, "Ошибка", f"Не удалось создать продажу: {err}")
        # Clean up worker
        if worker in self.sales_workers:
            self.sales_workers.remove(worker)

    def _show_success_message(self):
        """Show styled success message"""
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Покупка совершена")
        msg_box.setText("Продажа успешно оформлена!")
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


    def _on_back_clicked(self):
        """Navigate back to categories"""
        # Clean up all workers first
        self._cleanup_workers()

        # Use the catalog_module reference
        if self.catalog_module and hasattr(self.catalog_module, 'stack'):
            # Switch back to categories (index 0)
            self.catalog_module.stack.setCurrentIndex(0)
            # Remove current products screen from stack
            self.catalog_module.stack.removeWidget(self)
            # Delete this widget
            self.deleteLater()
        else:
            print(f"Error: catalog_module is {type(self.catalog_module) if self.catalog_module else 'None'}")

    def _on_add_product_clicked(self):
        """Open add product dialog"""
        dialog = AddProductDialog(self)
        dialog.product_added.connect(self._on_product_added)
        dialog.exec()

    def _on_product_added(self):
        """Reload products after adding a new one"""
        print("Product added, reloading...")
        self.load_products()


