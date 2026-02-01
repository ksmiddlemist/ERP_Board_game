import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QStackedWidget
from PySide6.QtCore import Qt
from shared.ui.sidebar import Sidebar
from modules.catalog.catalog_module import CatalogModule
from modules.sales.sales_module import SalesModule
from modules.orders.orders_module import OrdersModule
from shared.constants import WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT, BEIGE_LIGHT


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("ERP Система - Настольные игры")
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.screen_changed.connect(self.on_screen_changed)

        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet(f"background-color: {BEIGE_LIGHT};")

        self.catalog_module = CatalogModule()
        self.sales_module = SalesModule()
        self.orders_module = OrdersModule()

        self.content_stack.addWidget(self.catalog_module)
        self.content_stack.addWidget(self.sales_module)
        self.content_stack.addWidget(self.orders_module)

        self.content_stack.setCurrentWidget(self.catalog_module)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content_stack)

        central_widget.setLayout(main_layout)

    def on_screen_changed(self, screen_name: str):
        if screen_name == "catalog":
            self.content_stack.setCurrentWidget(self.catalog_module)
        elif screen_name == "sales":
            self.content_stack.setCurrentWidget(self.sales_module)
        elif screen_name == "orders":
            self.content_stack.setCurrentWidget(self.orders_module)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

