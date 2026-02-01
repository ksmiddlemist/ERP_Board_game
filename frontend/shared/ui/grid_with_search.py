from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QFrame, QPushButton
from PySide6.QtCore import Qt, Signal
from shared.constants import BEIGE_LIGHT, TEXT_COLOR, PRIMARY_COLOR
from shared.ui.search_input import SearchInput
from shared.ui.flow_layout import FlowLayout


class GridWithSearch(QWidget):
    """Reusable component: search input + scrollable grid layout"""
    search_changed = Signal(str)
    action_button_clicked = Signal()

    def __init__(self, title: str = "", placeholder: str = "Поиск...",
                 action_button_text: str = None, parent=None):
        super().__init__(parent)
        self.title_text = title
        self.placeholder = placeholder
        self.action_button_text = action_button_text
        self.action_button = None
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(f"background-color: {BEIGE_LIGHT};")

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignTop)

        # Title (optional)
        if self.title_text:
            title = QLabel(self.title_text)
            title.setStyleSheet(f"""
                font-size: 32px;
                font-weight: bold;
                color: {TEXT_COLOR};
            """)
            title.setAlignment(Qt.AlignLeft)
            main_layout.addWidget(title)

        # Horizontal layout for search input and action button
        search_row = QHBoxLayout()
        search_row.setSpacing(10)

        # Search input
        self.search_input = SearchInput(placeholder=self.placeholder)
        self.search_input.search_changed.connect(self._on_search_changed)
        search_row.addWidget(self.search_input, 1)

        # Action button (optional)
        if self.action_button_text:
            self.action_button = QPushButton(self.action_button_text)
            self.action_button.setCursor(Qt.PointingHandCursor)
            self.action_button.setStyleSheet(f"""
                QPushButton {{
                    background-color: {PRIMARY_COLOR};
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-size: 14px;
                    font-weight: bold;
                    min-width: 150px;
                }}
                QPushButton:hover {{
                    background-color: #8B4513;
                }}
            """)
            self.action_button.clicked.connect(lambda: self.action_button_clicked.emit())
            search_row.addWidget(self.action_button)

        main_layout.addLayout(search_row)

        # Scroll area for grid
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setStyleSheet(f"""
            QScrollArea {{
                background-color: {BEIGE_LIGHT};
                border: none;
            }}
        """)

        # Container with flow layout
        self.grid_container = QWidget()
        self.grid_layout = FlowLayout(self.grid_container, margin=0, h_spacing=20, v_spacing=20)
        self.grid_container.setStyleSheet(f"background-color: {BEIGE_LIGHT};")

        self.scroll_area.setWidget(self.grid_container)

        main_layout.addWidget(self.scroll_area, 1)

        self.setLayout(main_layout)

    def _on_search_changed(self, text: str):
        self.search_changed.emit(text)

    def add_widget(self, widget: QWidget):
        """Add widget to grid"""
        self.grid_layout.addWidget(widget)

    def clear_grid(self):
        """Clear all widgets from grid"""
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def set_empty_message(self, message: str):
        """Show empty message in grid"""
        self.clear_grid()
        label = QLabel(message)
        label.setStyleSheet(f"""
            font-size: 16px;
            color: {TEXT_COLOR};
            padding: 20px;
        """)
        self.grid_layout.addWidget(label)

