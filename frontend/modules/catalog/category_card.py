from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QSizePolicy, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QMouseEvent, QColor
from shared.constants import TEXT_COLOR, PRIMARY_COLOR


class CategoryCard(QWidget):
    clicked = Signal(int, str)

    def __init__(self, category_id: int, category_name: str, parent=None):
        super().__init__(parent)
        self.category_id = category_id
        self.category_name = category_name
        self.init_ui()

    def init_ui(self):
        # Square card 200x200
        self.setFixedSize(200, 200)
        self.setCursor(Qt.PointingHandCursor)

        # IMPORTANT: Enable styled background for QWidget
        self.setAttribute(Qt.WA_StyledBackground, True)

        # Add subtle shadow for card depth
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)

        # Set stylesheet with white background
        self.setStyleSheet(f"""
            CategoryCard {{
                background-color: #FFFFFF;
                border-radius: 12px;
            }}
            CategoryCard:hover {{
                background-color: #FFF8F0;
                border: 2px solid {PRIMARY_COLOR};
            }}
        """)

        # Create layout that fills entire widget
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(0)

        # Add stretch before label to center it vertically
        layout.addStretch(1)

        self.label = QLabel(self.category_name)
        self.label.setWordWrap(True)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.label.setStyleSheet(f"""
            QLabel {{
                color: {TEXT_COLOR};
                font-size: 16px;
                font-weight: 600;
                background-color: transparent;
                border: none;
            }}
        """)

        layout.addWidget(self.label)

        # Add stretch after label to keep it centered
        layout.addStretch(1)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.category_id, self.category_name)
        super().mousePressEvent(event)

