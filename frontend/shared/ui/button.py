from PySide6.QtWidgets import QPushButton
from PySide6.QtCore import Qt
from shared.constants import (
    PRIMARY_COLOR, PRIMARY_HOVER, PRIMARY_PRESSED,
    TEXT_COLOR, BEIGE_LIGHT, BEIGE_DARK
)


class PrimaryButton(QPushButton):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {PRIMARY_COLOR};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {PRIMARY_HOVER};
            }}
            QPushButton:pressed {{
                background-color: {PRIMARY_PRESSED};
            }}
            QPushButton:disabled {{
                background-color: {BEIGE_DARK};
                color: {TEXT_COLOR};
            }}
        """)


class SecondaryButton(QPushButton):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {BEIGE_LIGHT};
                color: {TEXT_COLOR};
                border: 2px solid {PRIMARY_COLOR};
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {BEIGE_DARK};
            }}
            QPushButton:pressed {{
                background-color: {PRIMARY_COLOR};
                color: white;
            }}
        """)

