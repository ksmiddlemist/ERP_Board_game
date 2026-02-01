from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QLineEdit, QTextEdit, QComboBox, QPushButton, QDoubleSpinBox)
from PySide6.QtCore import Qt, Signal
from shared.constants import BEIGE_LIGHT, TEXT_COLOR, PRIMARY_COLOR, BEIGE_DARKER
from shared.workers import APIWorker
from api.categories_api import CategoriesAPI
from api.products_api import ProductsAPI


class AddProductDialog(QDialog):
    """Dialog for adding a new product"""
    product_added = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.categories = []
        self.category_worker = None
        self.create_worker = None
        self.validation_worker = None
        self.setWindowTitle("Добавить товар")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.init_ui()
        self.load_categories()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # Category dropdown
        category_label = QLabel("Категория *")
        category_label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 14px; font-weight: bold;")
        layout.addWidget(category_label)

        self.category_combo = QComboBox()
        self.category_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {BEIGE_DARKER};
                color: {TEXT_COLOR};
                border: 1px solid {TEXT_COLOR};
                border-radius: 8px;
                padding: 8px;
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
        layout.addWidget(self.category_combo)

        # Name input
        name_label = QLabel("Название *")
        name_label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 14px; font-weight: bold;")
        layout.addWidget(name_label)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Введите название товара")
        self.name_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {BEIGE_DARKER};
                color: {TEXT_COLOR};
                border: 1px solid {TEXT_COLOR};
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border: 2px solid {PRIMARY_COLOR};
            }}
        """)
        layout.addWidget(self.name_input)

        self.name_error = QLabel("")
        self.name_error.setStyleSheet("color: #D32F2F; font-size: 12px;")
        self.name_error.hide()
        layout.addWidget(self.name_error)

        # Price input
        price_label = QLabel("Цена *")
        price_label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 14px; font-weight: bold;")
        layout.addWidget(price_label)

        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0.01, 999999.99)
        self.price_input.setDecimals(2)
        self.price_input.setSingleStep(1.0)
        self.price_input.setValue(0.01)
        self.price_input.setStyleSheet(f"""
            QDoubleSpinBox {{
                background-color: {BEIGE_DARKER};
                color: {TEXT_COLOR};
                border: 1px solid {TEXT_COLOR};
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
            }}
            QDoubleSpinBox:focus {{
                border: 2px solid {PRIMARY_COLOR};
            }}
        """)
        layout.addWidget(self.price_input)

        self.price_error = QLabel("")
        self.price_error.setStyleSheet("color: #D32F2F; font-size: 12px;")
        self.price_error.hide()
        layout.addWidget(self.price_error)

        # Description input
        description_label = QLabel("Описание")
        description_label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 14px; font-weight: bold;")
        layout.addWidget(description_label)

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Введите описание товара (опционально)")
        self.description_input.setMaximumHeight(100)
        self.description_input.setStyleSheet(f"""
            QTextEdit {{
                background-color: {BEIGE_DARKER};
                color: {TEXT_COLOR};
                border: 1px solid {TEXT_COLOR};
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
            }}
            QTextEdit:focus {{
                border: 2px solid {PRIMARY_COLOR};
            }}
        """)
        layout.addWidget(self.description_input)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        cancel_btn = QPushButton("Отмена")
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {TEXT_COLOR};
                border: 1px solid {TEXT_COLOR};
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                min-width: 100px;
            }}
            QPushButton:hover {{
                background-color: {BEIGE_DARKER};
            }}
        """)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        self.ok_btn = QPushButton("Добавить")
        self.ok_btn.setCursor(Qt.PointingHandCursor)
        self.ok_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {PRIMARY_COLOR};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
                min-width: 100px;
            }}
            QPushButton:hover {{
                background-color: #8B4513;
            }}
            QPushButton:disabled {{
                background-color: #CCCCCC;
                color: #666666;
            }}
        """)
        self.ok_btn.clicked.connect(self.on_ok_clicked)
        button_layout.addWidget(self.ok_btn)

        layout.addLayout(button_layout)

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {BEIGE_LIGHT};
            }}
        """)

    def load_categories(self):
        """Load categories from backend"""
        self.category_combo.addItem("Загрузка...", None)
        self.category_combo.setEnabled(False)

        self.category_worker = APIWorker(CategoriesAPI.get_all)
        self.category_worker.finished.connect(self._on_categories_loaded)
        self.category_worker.error.connect(self._on_categories_error)
        self.category_worker.start()

    def _on_categories_loaded(self, categories):
        """Handle loaded categories"""
        self.categories = categories
        self.category_combo.clear()

        if not categories:
            self.category_combo.addItem("Нет доступных категорий", None)
            self.category_combo.setEnabled(False)
            self.ok_btn.setEnabled(False)
            return

        for category in categories:
            self.category_combo.addItem(category['name'], category['id'])

        self.category_combo.setEnabled(True)

    def _on_categories_error(self, error):
        """Handle category loading error"""
        self.category_combo.clear()
        self.category_combo.addItem("Ошибка загрузки", None)
        self.category_combo.setEnabled(False)
        self.ok_btn.setEnabled(False)
        print(f"Error loading categories: {error}")

    def validate_form(self) -> bool:
        """Validate form fields"""
        is_valid = True

        # Hide all errors first
        self.name_error.hide()
        self.price_error.hide()

        # Validate category
        if self.category_combo.currentData() is None:
            is_valid = False

        # Validate name
        name = self.name_input.text().strip()
        if not name:
            self.name_error.setText("Название обязательно для заполнения")
            self.name_error.show()
            is_valid = False

        # Validate price
        if self.price_input.value() <= 0:
            self.price_error.setText("Цена должна быть больше 0")
            self.price_error.show()
            is_valid = False

        return is_valid


    def on_ok_clicked(self):
        """Handle OK button click"""
        if not self.validate_form():
            return

        # Disable button to prevent double-submission
        self.ok_btn.setEnabled(False)
        self.ok_btn.setText("Проверка...")

        # First check if product with this name exists
        product_name = self.name_input.text().strip()
        self.validation_worker = APIWorker(ProductsAPI.search, product_name)
        self.validation_worker.finished.connect(self._on_validation_complete)
        self.validation_worker.error.connect(self._on_validation_error)
        self.validation_worker.start()

    def _on_validation_complete(self, products):
        """Check if product name already exists"""
        product_name = self.name_input.text().strip().lower()

        # Check if any product has the same name (case-insensitive)
        for product in products:
            if product['name'].strip().lower() == product_name:
                self.name_error.setText("Товар с таким названием уже существует")
                self.name_error.show()
                self.ok_btn.setEnabled(True)
                self.ok_btn.setText("Добавить")
                return

        # Name is unique, proceed to create
        self._create_product()

    def _on_validation_error(self, error):
        """Handle validation error"""
        print(f"Validation error: {error}")
        # If validation fails, still try to create (backend will handle it)
        self._create_product()

    def _create_product(self):
        """Create the product after validation"""
        self.ok_btn.setText("Добавление...")

        # Prepare product data
        product_data = {
            "category_id": self.category_combo.currentData(),
            "name": self.name_input.text().strip(),
            "price": self.price_input.value(),
            "quantity": 0,  # Default quantity
            "description": self.description_input.toPlainText().strip() or ""
        }

        # Create product
        self.create_worker = APIWorker(ProductsAPI.create, product_data)
        self.create_worker.finished.connect(self._on_product_created)
        self.create_worker.error.connect(self._on_create_error)
        self.create_worker.start()

    def _on_product_created(self, result):
        """Handle successful product creation"""
        print(f"Product created: {result}")
        self.product_added.emit()
        self.accept()

    def _on_create_error(self, error):
        """Handle product creation error"""
        print(f"Error creating product: {error}")

        # Show generic user-friendly error
        self.name_error.setText("Не удалось создать товар. Попробуйте еще раз")
        self.name_error.show()

        # Re-enable button
        self.ok_btn.setEnabled(True)
        self.ok_btn.setText("Добавить")

    def closeEvent(self, event):
        """Clean up workers on close"""
        if self.category_worker and self.category_worker.isRunning():
            self.category_worker.quit()
            self.category_worker.wait()

        if self.validation_worker and self.validation_worker.isRunning():
            self.validation_worker.quit()
            self.validation_worker.wait()

        if self.create_worker and self.create_worker.isRunning():
            self.create_worker.quit()
            self.create_worker.wait()

        super().closeEvent(event)

