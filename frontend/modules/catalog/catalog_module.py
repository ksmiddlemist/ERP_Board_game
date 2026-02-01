from PySide6.QtWidgets import QWidget, QStackedWidget, QVBoxLayout
from PySide6.QtCore import QTimer
from shared.ui.grid_with_search import GridWithSearch
from shared.workers import APIWorker
from modules.catalog.category_card import CategoryCard
from modules.catalog.category_products_screen import CategoryProductsScreen
from modules.catalog.add_category_dialog import AddCategoryDialog
from api.categories_api import CategoriesAPI


class CatalogModule(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.categories = []
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.timeout.connect(self._perform_search)
        self.current_search_query = ""
        self.api_worker = None
        self.init_ui()

    def showEvent(self, event):
        """Load categories every time the screen is shown"""
        super().showEvent(event)
        # Only load if we're on categories screen
        if self.stack.currentIndex() == 0:
            self.load_categories()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Stack for switching between categories list and products screen
        self.stack = QStackedWidget()

        # Categories screen
        self.grid = GridWithSearch(
            title="Каталог",
            placeholder="Поиск категорий...",
            action_button_text="Добавить категорию"
        )
        self.grid.search_changed.connect(self.on_search_changed)
        self.grid.action_button_clicked.connect(self.on_add_category_clicked)
        self.stack.addWidget(self.grid)

        main_layout.addWidget(self.stack)

    def on_search_changed(self, text: str):
        self.current_search_query = text
        self.search_timer.stop()
        self.search_timer.start(300)

    def _perform_search(self):
        if self.current_search_query.strip():
            self.search_categories(self.current_search_query)
        else:
            self.load_categories()

    def load_categories(self):
        if self.api_worker and self.api_worker.isRunning():
            self.api_worker.terminate()
            self.api_worker.wait()

        print("Loading categories...")
        self.api_worker = APIWorker(CategoriesAPI.get_all)
        self.api_worker.finished.connect(self._on_categories_loaded)
        self.api_worker.error.connect(self._on_api_error)
        self.api_worker.start()

    def _on_categories_loaded(self, categories):
        self.categories = categories
        print(f"Loaded {len(categories)} categories")
        self.display_categories()

    def _on_api_error(self, error_message: str):
        print(f"Error loading categories: {error_message}")
        self.categories = []
        self.display_categories()

    def search_categories(self, query: str):
        if self.api_worker and self.api_worker.isRunning():
            self.api_worker.terminate()
            self.api_worker.wait()

        print(f"Searching categories with query: {query}")
        self.api_worker = APIWorker(CategoriesAPI.search, query)
        self.api_worker.finished.connect(self._on_search_completed)
        self.api_worker.error.connect(self._on_api_error)
        self.api_worker.start()

    def _on_search_completed(self, categories):
        self.categories = categories
        print(f"Search found {len(categories)} categories")
        self.display_categories()

    def display_categories(self):
        print(f"Displaying {len(self.categories)} categories")
        self.grid.clear_grid()

        if not self.categories:
            self.grid.set_empty_message("Категории не найдены")
            return

        for category in self.categories:
            card = CategoryCard(category["id"], category["name"])
            card.clicked.connect(self.on_category_clicked)
            self.grid.add_widget(card)

    def on_category_clicked(self, category_id: int, category_name: str):
        print(f"Category clicked: {category_id} - {category_name}")

        # Create and show products screen
        # Pass self as catalog_module parameter before adding to stack
        products_screen = CategoryProductsScreen(category_id, category_name, catalog_module=self)

        # Add to stack and show
        self.stack.addWidget(products_screen)
        self.stack.setCurrentWidget(products_screen)

    def on_add_category_clicked(self):
        """Handle add category button click"""
        print("Add category button clicked")

        # Open dialog
        dialog = AddCategoryDialog(self.categories, parent=self)
        if dialog.exec():
            # Get category name and create it
            category_name = dialog.get_category_name()
            self.create_category(category_name)

    def create_category(self, name: str):
        """Create a new category"""
        if self.api_worker and self.api_worker.isRunning():
            self.api_worker.terminate()
            self.api_worker.wait()

        print(f"Creating category: {name}")
        category_data = {"name": name}

        self.api_worker = APIWorker(CategoriesAPI.create, category_data)
        self.api_worker.finished.connect(self._on_category_created)
        self.api_worker.error.connect(self._on_create_error)
        self.api_worker.start()

    def _on_category_created(self, category):
        """Handle category creation success"""
        print(f"Category created: {category}")
        # Reload categories
        self.load_categories()

    def _on_create_error(self, error_message: str):
        """Handle category creation error"""
        print(f"Error creating category: {error_message}")

