from PySide6.QtWidgets import QLineEdit
from PySide6.QtCore import Signal
from shared.constants import (
    BEIGE_LIGHT, BEIGE_DARK, BORDER_COLOR,
    TEXT_COLOR, TEXT_SECONDARY
)


class SearchInput(QLineEdit):
    search_changed = Signal(str)

    def __init__(self, placeholder: str = "Поиск...", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setClearButtonEnabled(True)

        self.setStyleSheet(f"""
            QLineEdit {{
                background-color: white;
                color: {TEXT_COLOR};
                border: 2px solid {BORDER_COLOR};
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border-color: {TEXT_SECONDARY};
                background-color: {BEIGE_LIGHT};
            }}
            QLineEdit::placeholder {{
                color: {TEXT_SECONDARY};
            }}
        """)

        self.textChanged.connect(self._on_text_changed)

    def _on_text_changed(self, text: str):
        self.search_changed.emit(text)

