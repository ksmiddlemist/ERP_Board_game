from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSpinBox, QScrollArea
from PySide6.QtCore import Qt, Signal
from shared.constants import BEIGE_LIGHT, BEIGE_MEDIUM, TEXT_COLOR, PRIMARY_COLOR, BEIGE_DARKER


class OrderSidebar(QWidget):
    """Right sidebar for managing order items"""
    order_placed = Signal()  # Signal when "Заказано" button is clicked
    tab_clicked = Signal(object)  # Signal when tab is clicked (emits datetime)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.items = {}  # {product_id: {'name': str, 'quantity': int}}
        self.is_history_mode = False  # If True, show history (no edit, no button)
        self.tabs = []  # List of tab buttons
        self.selected_tab = None  # Currently selected tab
        self.init_ui()

    def init_ui(self):
        self.setFixedWidth(380)
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {BEIGE_MEDIUM};
                border-left: 1px solid {TEXT_COLOR};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        self.title = QLabel("Заказ")
        self.title.setStyleSheet(f"""
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 20px;
                font-weight: bold;
                background-color: transparent;
            }}
        """)
        layout.addWidget(self.title)

        # Scroll area for items
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)

        self.items_container = QWidget()
        self.items_layout = QVBoxLayout(self.items_container)
        self.items_layout.setContentsMargins(0, 0, 0, 0)
        self.items_layout.setSpacing(3)
        self.items_layout.setAlignment(Qt.AlignTop)

        self.scroll_area.setWidget(self.items_container)
        layout.addWidget(self.scroll_area, 1)

        # Order button (only shown when not in history mode)
        self.order_btn = QPushButton("Заказано")
        self.order_btn.setCursor(Qt.PointingHandCursor)
        self.order_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BEIGE_DARKER};
                color: {TEXT_COLOR};
                border: 2px solid {TEXT_COLOR};
                border-radius: 8px;
                padding: 12px;
                font-size: 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {TEXT_COLOR};
                color: {BEIGE_LIGHT};
            }}
        """)
        self.order_btn.clicked.connect(self._on_order_clicked)
        layout.addWidget(self.order_btn)

        # Horizontal tabs at the bottom
        tabs_label = QLabel("История:")
        tabs_label.setStyleSheet(f"""
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 14px;
                font-weight: bold;
                background-color: transparent;
            }}
        """)
        layout.addWidget(tabs_label)

        # Horizontal scroll area for tabs
        self.tabs_scroll = QScrollArea()
        self.tabs_scroll.setWidgetResizable(True)
        self.tabs_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.tabs_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.tabs_scroll.setFixedHeight(60)
        self.tabs_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)

        self.tabs_container = QWidget()
        self.tabs_layout = QHBoxLayout(self.tabs_container)
        self.tabs_layout.setContentsMargins(0, 0, 0, 0)
        self.tabs_layout.setSpacing(10)
        self.tabs_layout.setAlignment(Qt.AlignLeft)

        self.tabs_scroll.setWidget(self.tabs_container)
        layout.addWidget(self.tabs_scroll)

    def add_item(self, product_id: int, name: str, quantity: int = 1):
        """Add item to order"""
        if product_id in self.items:
            self.items[product_id]['quantity'] += quantity
        else:
            self.items[product_id] = {'name': name, 'quantity': quantity}
        self.update_display()

    def update_item_quantity(self, product_id: int, quantity: int):
        """Update quantity of an item"""
        if quantity <= 0:
            self.remove_item(product_id)
        else:
            if product_id in self.items:
                self.items[product_id]['quantity'] = quantity
                self.update_display()

    def remove_item(self, product_id: int):
        """Remove item from order"""
        if product_id in self.items:
            del self.items[product_id]
            self.update_display()

    def clear(self):
        """Clear all items"""
        self.items = {}
        self.update_display()

    def get_all_items(self):
        """Get all items as list of dicts"""
        return [
            {'product_id': pid, 'name': item['name'], 'quantity': item['quantity']}
            for pid, item in self.items.items()
        ]

    def is_empty(self):
        """Check if order is empty"""
        return len(self.items) == 0

    def set_history_mode(self, is_history: bool):
        """Set whether sidebar is in history mode (view only)"""
        self.is_history_mode = is_history
        self.order_btn.setVisible(not is_history)
        self.update_display()

    def set_title(self, title: str):
        """Set sidebar title"""
        self.title.setText(title)

    def reset_title(self):
        """Reset title to default 'Заказ'"""
        self.title.setText("Заказ")

    def load_items(self, items: list):
        """Load items from external source (for history)"""
        self.items = {}
        for item in items:
            self.items[item['product_id']] = {
                'name': item['name'],
                'quantity': item['quantity']
            }
        self.update_display()

    def add_tab(self, tab_widget):
        """Add a tab button to the horizontal list"""
        self.tabs.append(tab_widget)
        tab_widget.clicked.connect(lambda: self._on_tab_clicked(tab_widget))
        self.tabs_layout.addWidget(tab_widget)

    def clear_tabs(self):
        """Clear all tabs"""
        for tab in self.tabs:
            tab.deleteLater()
        self.tabs = []
        self.selected_tab = None

    def _on_tab_clicked(self, tab_widget):
        """Handle tab click"""
        # Deselect all tabs
        for tab in self.tabs:
            if hasattr(tab, 'set_selected'):
                tab.set_selected(False)

        # Select clicked tab
        if hasattr(tab_widget, 'set_selected'):
            tab_widget.set_selected(True)
        self.selected_tab = tab_widget

        # Emit signal with tab's datetime
        if hasattr(tab_widget, 'order_date'):
            self.tab_clicked.emit(tab_widget.order_date)

    def deselect_all_tabs(self):
        """Deselect all tabs"""
        for tab in self.tabs:
            if hasattr(tab, 'set_selected'):
                tab.set_selected(False)
        self.selected_tab = None

    def update_display(self):
        """Update the display of items"""
        # Clear existing items
        while self.items_layout.count():
            item = self.items_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Add items
        for product_id, item_data in self.items.items():
            item_widget = self._create_item_widget(product_id, item_data)
            self.items_layout.addWidget(item_widget)

    def _create_item_widget(self, product_id: int, item_data: dict) -> QWidget:
        """Create widget for a single item"""
        item_widget = QWidget()
        item_layout = QVBoxLayout(item_widget)
        item_layout.setContentsMargins(0, 5, 0, 5)
        item_layout.setSpacing(3)

        if self.is_history_mode:
            # History mode - show name and quantity as separate lines
            # Product name
            name_label = QLabel(item_data['name'])
            name_label.setWordWrap(True)
            name_label.setStyleSheet(f"""
                QLabel {{
                    color: {TEXT_COLOR};
                    font-size: 14px;
                    font-weight: 600;
                    background-color: transparent;
                }}
            """)
            item_layout.addWidget(name_label)

            # Quantity
            qty_label = QLabel(f"Количество: {item_data['quantity']} шт.")
            qty_label.setStyleSheet(f"""
                QLabel {{
                    color: {TEXT_COLOR};
                    font-size: 12px;
                    background-color: transparent;
                }}
            """)
            item_layout.addWidget(qty_label)
        else:
            # Edit mode - horizontal layout with name and spinbox
            h_layout = QHBoxLayout()
            h_layout.setContentsMargins(0, 0, 0, 0)
            h_layout.setSpacing(10)

            # Product name
            name_label = QLabel(item_data['name'])
            name_label.setWordWrap(True)
            name_label.setStyleSheet(f"""
                QLabel {{
                    color: {TEXT_COLOR};
                    font-size: 14px;
                    background-color: transparent;
                }}
            """)
            h_layout.addWidget(name_label, 1)

            # Spinbox
            spin = QSpinBox()
            spin.setRange(0, 9999)
            spin.setValue(item_data['quantity'])
            spin.setStyleSheet(f"""
                QSpinBox {{
                    background-color: {BEIGE_LIGHT};
                    color: {TEXT_COLOR};
                    border: 1px solid {TEXT_COLOR};
                    border-radius: 4px;
                    padding: 5px;
                    min-width: 60px;
                }}
            """)
            spin.valueChanged.connect(lambda value, pid=product_id: self.update_item_quantity(pid, value))
            h_layout.addWidget(spin)

            item_layout.addLayout(h_layout)

        item_widget.setStyleSheet("background-color: transparent;")
        return item_widget

    def _on_order_clicked(self):
        """Handle order button click"""
        if not self.is_empty():
            self.order_placed.emit()

