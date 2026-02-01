from PySide6.QtWidgets import QLayout, QWidgetItem
from PySide6.QtCore import Qt, QSize, QRect, QPoint


class FlowLayout(QLayout):
    """Custom layout that arranges widgets in a flow, wrapping to next line when needed"""

    def __init__(self, parent=None, margin=0, h_spacing=-1, v_spacing=-1):
        super().__init__(parent)

        if parent is not None:
            self.setContentsMargins(margin, margin, margin, margin)

        self._h_space = h_spacing
        self._v_space = v_spacing
        self._item_list = []

    def __del__(self):
        item = self.takeAt(0)
        while item:
            item = self.takeAt(0)

    def addItem(self, item):
        self._item_list.append(item)

    def horizontalSpacing(self):
        if self._h_space >= 0:
            return self._h_space
        else:
            return self.smartSpacing(Qt.Horizontal)

    def verticalSpacing(self):
        if self._v_space >= 0:
            return self._v_space
        else:
            return self.smartSpacing(Qt.Vertical)

    def count(self):
        return len(self._item_list)

    def itemAt(self, index):
        if 0 <= index < len(self._item_list):
            return self._item_list[index]
        return None

    def takeAt(self, index):
        if 0 <= index < len(self._item_list):
            return self._item_list.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        height = self._do_layout(QRect(0, 0, width, 0), True)
        return height

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._do_layout(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()

        for item in self._item_list:
            size = size.expandedTo(item.minimumSize())

        size += QSize(2 * self.contentsMargins().top(), 2 * self.contentsMargins().top())
        return size

    def _do_layout(self, rect, test_only):
        x = rect.x()
        y = rect.y()
        line_height = 0

        for item in self._item_list:
            widget = item.widget()
            space_x = self.horizontalSpacing()
            space_y = self.verticalSpacing()

            if space_x == -1:
                space_x = widget.style().layoutSpacing(
                    widget.sizePolicy().controlType(),
                    widget.sizePolicy().controlType(),
                    Qt.Horizontal
                )

            if space_y == -1:
                space_y = widget.style().layoutSpacing(
                    widget.sizePolicy().controlType(),
                    widget.sizePolicy().controlType(),
                    Qt.Vertical
                )

            next_x = x + item.sizeHint().width() + space_x

            if next_x - space_x > rect.right() and line_height > 0:
                x = rect.x()
                y = y + line_height + space_y
                next_x = x + item.sizeHint().width() + space_x
                line_height = 0

            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), item.sizeHint()))

            x = next_x
            line_height = max(line_height, item.sizeHint().height())

        return y + line_height - rect.y()

    def smartSpacing(self, orientation):
        parent = self.parent()
        if parent is None:
            return -1
        elif parent.isWidgetType():
            if orientation == Qt.Horizontal:
                return parent.style().pixelMetric(parent.style().PM_LayoutHorizontalSpacing, None, parent)
            else:
                return parent.style().pixelMetric(parent.style().PM_LayoutVerticalSpacing, None, parent)
        else:
            return parent.spacing()

