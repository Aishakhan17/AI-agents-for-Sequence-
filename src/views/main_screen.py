import sys
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QPushButton,
    QVBoxLayout,
    QComboBox,
    QLabel,
    QStackedWidget,
    QSpinBox,
)

from PyQt6.QtCore import Qt


class MenuScreen(QWidget):
    def __init__(self, start_game_callback):
        super().__init__()
        layout = QVBoxLayout

        # Set Page Title
        title = QLabel("Welcome to Sequence")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(title)

        # option to select number of players
        self.player_label = QLabel("Select the Number of Players:")
        self.player_spin = QSpinBox()
        self.player_spin.setRange(2, 4)
        layout.addWidget(self.player_label)
        layout.addWidget(self.player_spin)

        # option to select preset
        self.preset_label = QLabel("Select the preset for the game")
