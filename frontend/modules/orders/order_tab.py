from PySide6.QtWidgets import QPushButton
from PySide6.QtCore import Qt, Signal
from shared.constants import TEXT_COLOR, PRIMARY_COLOR, BEIGE_LIGHT
from datetime import datetime


class OrderTab(QPushButton):
    """Tab button for order"""
    clicked_with_id = Signal(int)  # Emits order_id when clicked

    def __init__(self, order_id: int, order_date: datetime, parent=None):
        super().__init__(parent)
        self.order_id = order_id
        self.order_date = order_date
        self.is_selected = False
        self.setText(self._format_date(order_date))
        self.setCursor(Qt.PointingHandCursor)
        self.clicked.connect(lambda: self.clicked_with_id.emit(self.order_id))
        self.update_style()

    def _format_date(self, dt: datetime) -> str:
        """Format datetime to readable string"""
        months = [
            "янв", "фев", "мар", "апр", "мая", "июн",
            "июл", "авг", "сен", "окт", "ноя", "дек"
        ]
        day = dt.day
        month = months[dt.month - 1]
        year = dt.year
        hour = dt.hour
        minute = dt.minute
        return f"{day} {month} {year}, {hour:02d}:{minute:02d}"

    def set_selected(self, selected: bool):
        """Set selected state"""
        self.is_selected = selected
        self.update_style()

    def update_style(self):
        """Update button style based on selection"""
        if self.is_selected:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {PRIMARY_COLOR};
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 15px;
                    font-size: 13px;
                    font-weight: bold;
                    text-align: left;
                }}
                QPushButton:hover {{
                    background-color: #A0522D;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {BEIGE_LIGHT};
                    color: {TEXT_COLOR};
                    border: 1px solid {TEXT_COLOR};
                    border-radius: 8px;
                    padding: 10px 15px;
                    font-size: 13px;
                    text-align: left;
                }}
                QPushButton:hover {{
                    background-color: #E8D7C3;
                }}
            """)

