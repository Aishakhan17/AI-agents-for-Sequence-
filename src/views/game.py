# import standard library
import math
from functools import partial
import configparser
from collections import defaultdict

# Third party imports
from PyQt6.QtCore import (
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
    QRect,
    Qt,
    QTimer,
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QDialog,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

# local imports
from backend.board import Board
from backend.board_utils import replace_dead_cards, check_sequence, is_game_over
from views.clickable_label import Clickable_Label
from components.QLight import QLightReflectionButton
import views
from views.agents import get_controller_pair


class Game_Renderer:
    def __init__(
        self,
        window,
        mode,
        player_to_play=None,
        user_agent_move=None,
    ) -> None:
        self.window = window
        self.main_page = QWidget()

        self.preset_name = "user_vs_minimax"
        self.controller_pair = get_controller_pair(name=self.preset_name)
        self.minimax_modes = mode
        self.player_to_play = player_to_play
        self.user_agent_move = user_agent_move
        self.user_can_play = False
        self.has_won = False

    def play(self):
        # initialize game board
        print(
            "configurations from game.py",
            self.preset_name,
            self.controller_pair,
            self.minimax_modes,
        )
        self.board = Board(
            preset_name=self.preset_name,
            controller_pair=self.controller_pair,
            minimax_modes=self.minimax_modes,
        )
        self.game_display_board = self.board.board

        # get current player
        if self.player_to_play is None:
            player_to_play, opponent = self.board._calculate_player_to_play()
        self.player_to_play, self.opponent = player_to_play, opponent

        # config
        self.config = configparser.ConfigParser()
        self.config.read("../sequence.ini")
        self.animation = QParallelAnimationGroup()

        # position maps
        self.position = defaultdict(lambda: (0, 0))  # QRect -> (i, j)
        self.revposition = defaultdict(QWidget)  # (i, j) -> Card QLabel
        self.coins = defaultdict(Clickable_Label)  # QRect -> Coin QLabel

        self._play_turn()

    def _play_turn(self):
        replace_dead_cards(
            self.player_to_play,
            card_position_map=self.board.card_position_map,
            player_positions_on_board=self.board.player_positions_on_board,
            used=self.board.used,
            deck=self.board.deck,
        )
        print(
            "self.player_to_play.name",
            self.player_to_play.name,
            "self.opponent.name",
            self.opponent.name,
        )
        if self.player_to_play.name == "USER":
            self.user_can_play = True
            if self.user_agent_move is None:
                # wait for user click
                return
            else:
                x, y, card = self.user_agent_move
                self.user_agent_move = None
        else:
            agent = self.board.agent_instances[self.player_to_play.name]
            x, y, number_to_fill, card = agent.select_move(
                self.player_to_play, self.opponent, self.board
            )
            print("agent move", x, y, number_to_fill, card)
            move_made = self.board.set_box_agents(
                x, y, number_to_fill, self.player_to_play, card
            )
            if move_made:
                self.add_remove_coins(number_to_fill, x, y)

        self.has_won, self.winner = check_sequence(
            x, y, self.player_to_play, self.board.player_positions_on_board
        )

        if self.has_won:
            self.board._game_over = self.has_won
            self.declare(f"{self.winner.name}")
            return

        if is_game_over(
            player_positions_on_board=self.board.player_positions_on_board,
            deck=self.board.deck,
            player1_cards=self.board.player1.cards,
            player2_cards=self.board.player2.cards,
        ):
            self.declare("draw")
            return

        # next turn
        print("turn being switched", self.player_to_play.name, self.opponent.name)
        self.player_to_play, self.opponent = self.opponent, self.player_to_play
        print("turn after switching", self.player_to_play.name, self.opponent.name)
        if self.player_to_play.name != "USER":
            QTimer.singleShot(300, self._play_turn)

    def add_remove_coins(self, number_to_fill, x, y):
        if number_to_fill == 0:
            card = self.revposition[(x, y)]
            if card and self.coins.get(card.geometry()):
                self.coins[card.geometry()].hide()
        else:
            card_widget = self.revposition[(x, y)]
            assert self.board.player_positions_on_board[x][y] != self.opponent.number
            self.place_coin(
                card_widget.geometry(), self.player_to_play.number, card_widget
            )

    def create_card(self, parent, value, x, y):
        card = Clickable_Label(self.main_page)
        card.setGeometry(QRect(500, 20, 50, 70))
        card.setPixmap(QPixmap(f"../img/compressed_cards/{value}.png"))
        card.setScaledContents(True)
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        card.setProperty("codeName", value)

        # card.clicked.connect(lambda c=card: self.click(self.player_to_play, c, True))
        card.clicked.connect(lambda c=card: self.click(c, True))

        animation = QPropertyAnimation(card, b"pos")
        animation.setStartValue(QPoint(500, 0))
        animation.setEndValue(QPoint(x, y))
        animation.setDuration(300)
        self.animation.addAnimation(animation)
        return card

    def draw_board(self):
        # Absolute positioning only (no layouts interfering)
        constX = int(0.31 * self.window.width())
        x, y = constX, 10

        for i, row in enumerate(self.game_display_board):
            for j, value in enumerate(row):
                card = self.create_card(self.main_page, value, x, y)
                self.position[QRect(x, y, 50, 70)] = (i, j)
                self.revposition[(i, j)] = card
                x += 70
            x = constX
            y += 80

    def clean_close(self):
        callback = lambda: self.window.setCentralWidget(
            views.menu.MenuRenderer(self.window).render()
        )
        dialog = self.create_dialog(
            "Quit Sequence",
            "Do you wish to leave in midst of the board ?",
            yes_callback=callback,
            no_callback=lambda: dialog.reject(),
        )
        dialog.exec()

    def create_dialog(self, title, message, yes_callback, no_callback=None):
        dialog = QDialog(self.main_page)
        dialog.setWindowTitle(title)
        dialog.setFixedSize(500, 250)
        dialog.setStyleSheet("background-color: #3b4252")

        label = QLabel(dialog)
        label.setFixedSize(dialog.size())

        layout = QVBoxLayout()
        quit_label = QLabel(message)
        quit_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        quit_label.setStyleSheet(
            "color: #ebcb8b; font-size: 18px; font-style: comfortaa"
        )

        layout.addWidget(quit_label)

        no_button = QLightReflectionButton()
        no_button.setText("No")
        no_button.setFixedHeight(50)
        no_button.clicked.connect(no_callback or dialog.close)

        yes_button = QLightReflectionButton()
        yes_button.setText("Yes")
        yes_button.setFixedHeight(50)
        yes_button.clicked.connect(yes_callback)

        layout.addWidget(no_button)
        layout.addWidget(yes_button)
        label.setLayout(layout)
        return dialog

    def set_background_view(self, main_page):
        main_bg = QLabel(main_page)
        main_bg.setPixmap(QPixmap("../img/main_bg.png"))
        main_bg.setScaledContents(True)
        return main_bg

    def set_background_mask(self, main_page):
        background_mask = QLabel(main_page)
        background_mask.setStyleSheet("background-color: rgba(0, 0, 0, 120);")
        background_mask.raise_()
        return background_mask

    def create_push_button(self, text, main_page, callback):
        button = QPushButton(main_page)
        button.setGeometry(
            int(0.04 * self.main_page.width()),
            int(0.12 * self.main_page.height()),
            120,
            50,
        )
        button.setText(text)
        button.setStyleSheet(
            "color: rgb(220, 220, 0);background-color: rgb(125, 125, 125);font-style: comfortaa;font-size: 18px"
        )
        button.clicked.connect(callback)
        return button  # <-- return it so we can keep absolute positioning only

    def render(self) -> QWidget:
        # absolute layout only; do not set a QWidget layout on main_page
        self.main_page.resizeEvent = lambda event: self.responser(
            self.main_page.geometry()
        )

        # Background
        self.main_backround = self.set_background_view(self.main_page)
        self.main_background_mask = self.set_background_mask(self.main_page)

        # Back button (absolute)
        self.menu_back_button = self.create_push_button(
            "Go Back", self.main_page, callback=self.clean_close
        )
        self.menu_back_button.show()

        # Board & cards
        self.draw_board()

        # User cards strip if applicable
        if self.player_to_play.name == "USER" or self.opponent.name == "USER":
            self.show_cards()

        self.animation.start()
        return self.main_page

    def create_coin(self, main_page, image, position, callback, style):
        coin = Clickable_Label(self.main_page)
        coin.setFixedSize(40, 40)
        coin.setScaledContents(True)
        coin.setStyleSheet(style)
        coin.setPixmap(QPixmap(f"../img/coins/{image}.png"))
        coin.move(position.x() + 5, position.y() + 15)
        coin.clicked.connect(callback)
        return coin

    def place_coin(self, position: QRect, image, card: QWidget):
        # position is the card geometry; place coin relative to it
        callback = lambda: self.click(card)
        style = "background-color: transparent"
        coin = self.create_coin(self.main_page, image, position, callback, style)
        self.coins[position] = coin
        coin.show()

    def declare(self, who=""):
        message = "The winner is "
        callback = lambda: self.window.setCentralWidget(
            views.menu.MenuRenderer(self.window).render()
        )
        dialog = self.create_dialog(
            message, who, yes_callback=callback, no_callback=lambda: dialog.reject()
        )
        dialog.exec()

    def click(self, card, position=None, f=False, image=None):
        if not self.user_can_play:
            return
        player = self.player_to_play

        # compute (x, y) from the card's current geometry
        x, y = self.position[card.geometry()]
        ok = self.board.set_box_user(
            x, y, player, card, self.board.player_positions_on_board
        )
        if not ok:
            return "Invalid"

        if ok == "removed":
            if self.coins.get(card.geometry()):
                self.coins[card.geometry()].hide()
        else:
            self.place_coin(
                self.revposition[(x, y)].geometry(), self.player_to_play.number, card
            )

        self.show_cards()
        self.user_agent_move = (x, y, card)
        QTimer.singleShot(50, self._play_turn)

    def responser(self, geometry):
        self.main_backround.setGeometry(geometry)
        self.main_backround.move(0, 0)
        self.main_background_mask.setGeometry(self.main_backround.geometry())
        if hasattr(self, "currentCards") and (
            self.player_to_play.name == "USER" or self.opponent.name == "USER"
        ):
            self.currentCards.setGeometry(
                QRect(
                    int(0.27 * self.window.width()),
                    int(0.85 * self.window.height()),
                    int(0.45 * self.window.width()),
                    int(0.1 * self.window.height()),
                )
            )

    def show_cards(self):
        if hasattr(self, "currentCards"):
            self.currentCards.deleteLater()
        self.currentCards = QLabel(self.main_page)
        self.currentCards.setStyleSheet("background-color: #ebcb8b")
        self.currentCards.setGeometry(
            QRect(
                int(0.27 * self.window.width()),
                int(0.85 * self.window.height()),
                int(0.45 * self.window.width()),
                int(0.1 * self.window.height()),
            )
        )
        self.currentCards.show()

        # simple horizontal strip of current player's cards
        x = self.currentCards.x() + 10
        y = self.currentCards.y() + 10
        for cardTag in self.player_to_play.cards:
            lbl = QLabel(self.main_page)
            lbl.setScaledContents(True)
            lbl.setFixedSize(50, 70)
            lbl.setPixmap(QPixmap(f"../img/compressed_cards/{cardTag}.png"))
            lbl.move(x, y)
            lbl.show()
            x += 60
