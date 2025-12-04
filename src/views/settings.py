from PyQt6.QtMultimedia import QSoundEffect
import views
from assets.animations import Animation
from PyQt6.QtCore import QParallelAnimationGroup, QPoint, QRect, QUrl, Qt
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import QComboBox, QLabel, QPushButton, QSlider, QWidget


class Configuration_Renderer:
    def __init__(self, window) -> None:
        self.window = window
        self.effect = QSoundEffect()
        self.animation = QParallelAnimationGroup()
        self.modes = [
            "",
            "perfect_information",
            "random_opponent_modelling",
            "bayesian_opponent_modelling",
        ]

    def render(self):
        self.mainPage = QWidget()
        self.mainPage.resizeEvent = lambda event: self.responser(
            self.mainPage.geometry()
        )
        # Main Background

        self.settingsBG = QLabel(self.mainPage)
        self.settingsBG.setPixmap(QPixmap("../img/main_bg.png"))
        self.settingsBG.setScaledContents(True)

        # Mask
        self.settingsBM = QLabel(self.mainPage)
        self.settingsBM.setStyleSheet("background-color: rgba(0, 0, 0, 170);")
        self.animation.addAnimation(Animation.unfade(self.settingsBM, 300))

        # font
        font = QFont()
        font.setFamily("Comfortaa")
        font.setPointSize(14)
        font.setBold(True)
        font.setUnderline(False)

        # header
        self.header = QLabel(self.mainPage)
        self.header.setGeometry(QRect(0, 70, self.window.width(), 70))
        self.header.setStyleSheet(
            "background-color: transparent; font-size: 56px; font-family: Comfortaa; color: #ebcb8b"
        )
        self.header.setText("Opponent Settings")
        self.header.setAlignment(
            Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignCenter
        )
        # seletion of bg music
        self.songBoxLabel = QLabel(self.mainPage)
        self.songBoxLabel.setText("Pick Minimax Agent")
        self.songBoxLabel.setGeometry(QRect(520, 460, 200, 61))
        self.songBoxLabel.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignLeft
        )
        self.songBoxLabel.setStyleSheet("color: #ebcb8b;background-color: transparent")
        self.songBoxLabel.setFont(font)

        # bg-audio selector
        self.opponent_settings = QComboBox(self.mainPage)
        self.opponent_settings.setGeometry(QRect(920, 440, 300, 61))
        self.opponent_settings.setFont(font)
        self.opponent_settings.setStyleSheet(
            "color: #ebcb8b;background-color: rgb(125, 125, 125);"
        )

        for mode in self.modes:
            self.opponent_settings.addItem(mode)

        # self.opponent_settings.currentTextChanged.connect(self.update_opponent_settings)
        self.opponent_settings.currentIndexChanged.connect(
            self.update_opponent_settings
        )
        # back-button
        self.menuPushButton = QPushButton(self.mainPage)
        self.menuPushButton.setGeometry(QRect(710, 670, 271, 61))
        self.menuPushButton.setFont(font)
        self.menuPushButton.setText("Back to Main Menu")
        self.menuPushButton.setStyleSheet(
            "color: #ebcb8b;\n" "background-color: rgb(125, 125, 125);"
        )

        self.menuPushButton.clicked.connect(
            lambda: self.window.setCentralWidget(
                views.menu.MenuRenderer(self.window).render(mode=self.selected_mode)
            )
        )

        self.animation.start()
        return self.mainPage

    def update_opponent_settings(self, index):
        # figure out how to get combobox item index later
        self.selected_mode = {}
        mode = self.modes[index]
        self.selected_mode[index] = mode
        print("updated self.selected_mode", self.selected_mode)

    def responser(self, geometry: QRect):
        self.settingsBG.setGeometry(geometry)
        self.settingsBG.move(QPoint(0, 0))
        self.settingsBM.setGeometry(self.settingsBG.geometry())
        self.header.setGeometry(QRect(0, 70, self.window.width(), 100))

        self.songBoxLabel.setGeometry(
            QRect(int(0.35 * self.settingsBG.width()), 460, 200, 61)
        )

        self.opponent_settings.setGeometry(
            QRect(
                int(0.6 * self.settingsBG.width()),
                440,
                int(0.1 * self.settingsBG.width()),
                61,
            )
        )

        self.menuPushButton.setGeometry(
            QRect(int(0.43 * self.settingsBG.width()), 670, 271, 61)
        )
