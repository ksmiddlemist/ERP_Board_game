from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton
from PySide6.QtCore import Qt, Signal
from shared.constants import BEIGE_LIGHT, TEXT_COLOR, PRIMARY_COLOR, BEIGE_DARKER


class AddCategoryDialog(QDialog):
    """Dialog for adding a new category"""
    category_added = Signal()

    def __init__(self, existing_categories: list, parent=None):
        super().__init__(parent)
        self.existing_categories = existing_categories
        self.setWindowTitle("Добавить категорию")
        self.setModal(True)
        self.setMinimumWidth(400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # Name input
        name_label = QLabel("Название категории *")
        name_label.setStyleSheet(f"color: {TEXT_COLOR}; font-size: 14px; font-weight: bold;")
        layout.addWidget(name_label)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Введите название категории")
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

        # Error label
        self.name_error = QLabel("")
        self.name_error.setStyleSheet("color: #D32F2F; font-size: 12px;")
        self.name_error.hide()
        layout.addWidget(self.name_error)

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

    def validate_form(self) -> bool:
        """Validate form fields"""
        self.name_error.hide()

        # Get and normalize name
        name = self.name_input.text().strip()

        # Check if empty
        if not name:
            self.name_error.setText("Название обязательно для заполнения")
            self.name_error.show()
            return False

        # Check if category already exists (case-insensitive, trimmed)
        normalized_name = name.lower().strip()
        for category in self.existing_categories:
            existing_normalized = category['name'].lower().strip()
            if existing_normalized == normalized_name:
                self.name_error.setText("Категория с таким названием уже существует")
                self.name_error.show()
                return False

        return True

    def on_ok_clicked(self):
        """Handle OK button click"""
        if self.validate_form():
            self.accept()

    def get_category_name(self) -> str:
        """Get the entered category name"""
        return self.name_input.text().strip()

