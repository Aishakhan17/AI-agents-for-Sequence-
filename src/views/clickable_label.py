from PyQt6.QtWidgets import (
    QLabel,
)
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtCore import (
    Qt,
    pyqtSignal,
)


class Clickable_Label(QLabel):
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.create()

    def mousePressEvent(self, ev: QMouseEvent) -> None:
        if ev.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

        return super().mousePressEvent(ev)
