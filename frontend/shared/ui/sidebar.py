from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import Signal, Qt
from shared.constants import (
    SIDEBAR_WIDTH, SIDEBAR_BG, SIDEBAR_ITEM_HEIGHT,
    PRIMARY_COLOR, TEXT_COLOR, BEIGE_LIGHT
)


class Sidebar(QWidget):
    screen_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_screen = "catalog"
        self.init_ui()

    def init_ui(self):
        self.setFixedWidth(SIDEBAR_WIDTH)
        self.setStyleSheet(f"background-color: {SIDEBAR_BG};")

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignTop)

        self.catalog_btn = self.create_menu_button("Каталог", "catalog")
        self.sales_btn = self.create_menu_button("Продажи", "sales")
        self.orders_btn = self.create_menu_button("Заказы", "orders")

        layout.addWidget(self.catalog_btn)
        layout.addWidget(self.sales_btn)
        layout.addWidget(self.orders_btn)

        layout.addStretch()

        self.setLayout(layout)

        self.set_active_button(self.catalog_btn)

    def create_menu_button(self, text: str, screen_name: str) -> QPushButton:
        button = QPushButton(text)
        button.setFixedHeight(SIDEBAR_ITEM_HEIGHT)
        button.setCursor(Qt.PointingHandCursor)
        button.clicked.connect(lambda: self.on_menu_click(button, screen_name))

        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {SIDEBAR_BG};
                color: {TEXT_COLOR};
                border: none;
                border-left: 4px solid transparent;
                text-align: left;
                padding-left: 20px;
                font-size: 15px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {BEIGE_LIGHT};
            }}
        """)

        return button

    def on_menu_click(self, button: QPushButton, screen_name: str):
        if self.current_screen != screen_name:
            self.set_active_button(button)
            self.current_screen = screen_name
            self.screen_changed.emit(screen_name)

    def set_active_button(self, active_button: QPushButton):
        for button in [self.catalog_btn, self.sales_btn, self.orders_btn]:
            if button == active_button:
                button.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {BEIGE_LIGHT};
                        color: {PRIMARY_COLOR};
                        border: none;
                        border-left: 4px solid {PRIMARY_COLOR};
                        text-align: left;
                        padding-left: 20px;
                        font-size: 15px;
                        font-weight: bold;
                    }}
                """)
            else:
                button.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {SIDEBAR_BG};
                        color: {TEXT_COLOR};
                        border: none;
                        border-left: 4px solid transparent;
                        text-align: left;
                        padding-left: 20px;
                        font-size: 15px;
                        font-weight: 500;
                    }}
                    QPushButton:hover {{
                        background-color: {BEIGE_LIGHT};
                    }}
                """)

