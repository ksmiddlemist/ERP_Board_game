from PySide6.QtCore import QThread, Signal
from typing import Callable, Any, List, Dict


class APIWorker(QThread):
    """Worker thread for API requests to avoid blocking UI"""
    finished = Signal(object)
    error = Signal(str)

    def __init__(self, api_function: Callable, *args, **kwargs):
        super().__init__()
        self.api_function = api_function
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            result = self.api_function(*self.args, **self.kwargs)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))

