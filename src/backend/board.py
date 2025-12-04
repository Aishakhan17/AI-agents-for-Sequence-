import random
import numpy as np
from collections import defaultdict
from PyQt6.QtWidgets import QLabel
from backend.player import player
from views.factories import create_players
from backend.board_utils import get_new_card, update_player_cards, is_valid_move


class Board:
    ROW_COUNT = 10
    COLUMN_COUNT = 10

    def __init__(
        self, preset_name, controller_pair, minimax_modes=None, game_over=False
    ):
        # set the board display. cards on the board have an order and this will preserve it
        self.board = [
            ["XX", "6D", "7D", "8D", "9D", "10D", "QD", "KD", "AD", "XX"],
            ["5D", "3H", "2H", "2S", "3S", "4S", "5S", "6S", "7S", "AC"],
            ["4D", "4H", "KD", "AD", "AC", "KC", "QC", "10C", "8S", "KC"],
            ["3D", "5H", "QD", "QH", "10H", "9H", "8H", "9C", "9S", "QC"],
            ["2D", "6H", "10D", "KH", "3H", "2H", "7H", "8C", "10S", "10C"],
            ["AS", "7H", "9D", "AH", "4H", "5H", "6H", "7C", "QS", "9C"],
            ["KS", "8H", "8D", "2C", "3C", "4C", "5C", "6C", "KS", "8C"],
            ["QS", "9H", "7D", "6D", "5D", "4D", "3D", "2D", "AS", "7C"],
            ["10S", "10H", "QH", "KH", "AH", "2C", "3C", "4C", "5C", "6C"],
            ["XX", "9S", "8S", "7S", "6S", "5S", "4S", "3S", "2S", "XX"],
        ]
        self.rows = Board.ROW_COUNT
        self.columns = Board.COLUMN_COUNT
        self._game_over = game_over

        self.card_position_map = self.map_cards_to_position()

        # initialize players, preset names and modes for the game
        self.preset_name = preset_name  # fetch preset name
        self.controller_pair = controller_pair  # fetch controller pair i.e types of players based on preset
        print("self.preset_name from board", self.preset_name, self.controller_pair)
        # instantiate player and agent classes only once at the start of the game, store in a list and fetch them as needed
        self.player1, self.player2, self.agent_instances = create_players(
            self.controller_pair, minimax_modes
        )
        print("check", self.player1.name, self.player2.name, self.agent_instances)

        # print(
        #     "self.agent_instances board",
        #     self.player1.name,
        #     self.player2.name,
        #     self.agent_instances,
        # )
        self.pos = defaultdict(list)
        self.used = defaultdict(int)
        self.coins = defaultdict(QLabel)

        # initialize two deck of cards
        self.deck = self.initialize_deck()

        # distribute cards
        self.distribute(self.player1)
        self.distribute(self.player2)
        # print("deck length after distribution", len(self.deck))

        # make another board in parallel to track player positions on the board
        self.player_positions_on_board = np.zeros((self.rows, self.columns), dtype=int)
        blocked = -1
        # set the corners to XX. Corners can be used by any player to make a sequence
        self.player_positions_on_board[0][0] = self.player_positions_on_board[0][-1] = (
            self.player_positions_on_board[-1][0]
        ) = self.player_positions_on_board[-1][-1] = blocked

    def initialize_deck(self):
        deck = [
            f"{i}{j}"
            for i in list("KQJA") + list(map(str, range(2, 11)))
            for j in "SHCD"
        ] * 2
        return deck

    def map_cards_to_position(self):
        """Function to map card positions to value and store in a dictionary"""
        card_position_map = {}
        for x, row in enumerate(self.board):
            for y, value in enumerate(row):
                if value not in card_position_map:
                    card_position_map[value] = [(x, y)]
                elif value in card_position_map:
                    card_position_map[value].append((x, y))
        return card_position_map

    def simulate_play(self, x, y, number_to_fill, board):
        """
        Function to simulate a game for decision making. Does not modify the original board but returns a copy of the board
        """
        new_board = np.copy(board)
        assert new_board != board
        new_board[x][y] = number_to_fill
        # print("simulating","\n" , new_board.player_positions_on_board)
        return new_board

    def storeLocations(self):
        for i in range(10):
            for j in range(10):
                self.pos[self.board[i][j]] += ((i, j),)

    def distribute(self, player: player):
        # shuffle deck before distributing initial round of cards
        number_of_shuffles = 2
        for i in range(number_of_shuffles):
            random.shuffle(self.deck)
        for _ in range(7):
            player.add_card(get_new_card(used=self.used, deck=self.deck))

    def valid_positions_for_cards(self, card, opponent):
        jacks = ["JS", "JC", "JD", "JH"]
        if card not in jacks:
            valid_positions = self.card_position_map[card]
        elif card == "JS" or card == "JH":
            valid_positions = self.get_opponent_positions_on_board(opponent)
            # print("valid_positions for one_eyed jacks", valid_positions)
        elif card == "JD" or card == "JC":
            valid_positions = self.get_empty_positions_on_board()
            # print("valid_positions for two_eyed jacks", valid_positions)
        return valid_positions

    def _calculate_player_to_play(self):
        #  Works out whose turn it is, for this board
        # Returns Board.PLAYER1 or Board.PLAYER2 depending on which player

        num_player_1_turns = len(self.player1.used_cards)
        num_player_2_turns = len(self.player2.used_cards)
        # print("num_player_1_turns", num_player_1_turns, "num_player_2_turns", num_player_2_turns)
        if num_player_1_turns > num_player_2_turns:
            return self.player2, self.player1
        else:
            return self.player1, self.player2

    def set_box_agents(self, x, y, number_to_fill, player, card):
        # print(
        #     "board is being changed",
        #     player,
        #     card,
        #     x,
        #     y,
        #     number_to_fill,
        #     "\n",
        #     self.player_positions_on_board,
        # )
        print("board being changed by agent")
        if player.name == self.player1.name:
            opponent = self.player2
        else:
            opponent = self.player1

        # print("number_to_fill", number_to_fill, "card", card, "player", player.number, player.name, opponent.name, "x", x, "y", y, self.player_positions_on_board)
        assert card in player.cards
        if number_to_fill != 0:
            # print("player.cards", player.cards, "opponent_cards",opponent.used_cards)
            assert self.player_positions_on_board[x][y] != opponent.number
        self.player_positions_on_board[x][y] = number_to_fill
        update_player_cards(
            player, card, used=self.used, deck=self.deck, x=x, y=y, dead=False
        )

        return True

    def set_box_user(self, x, y, player, card, player_positions_on_board):
        card = self.board[x][y]
        print(
            "card from set box user",
            card,
            x,
            y,
            player.cards,
            player.name,
            "\n",
            player_positions_on_board,
        )
        valid_move, number_to_fill = is_valid_move(
            x, y, player, card=card, player_positions_on_board=player_positions_on_board
        )
        # print("player valid move and number to fill", valid_move, number_to_fill)
        # if the move is invalid, notify the player
        if not valid_move:
            print(
                f"The move you picked isn't valid either because you don't have the right card, or you're picking a cell you can't move to"
            )

        # if the move is valid, place a chip on the cell
        if valid_move:
            # print("set_box_user after valid", card, type(card), player.cards)
            self.player_positions_on_board[x][y] = number_to_fill

            if number_to_fill == 0:
                remove_card = player.get_remove_card()
                card = remove_card
                update_player_cards(
                    player, card, used=self.used, deck=self.deck, x=x, y=y, dead=False
                )
                return "removed"
            else:
                if card not in player.cards:
                    wild_card = player.get_wild_card()
                    card = wild_card
                update_player_cards(
                    player, card, used=self.used, deck=self.deck, x=x, y=y, dead=False
                )

            # once cards have been updated, check if anyone is holding a dead card
            # self.replace_dead_cards(player)
            return True
