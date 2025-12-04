import numpy as np


# -----------------------------------------------------------------------------------------------------------------------------
# Card and Deck State Functions
# -----------------------------------------------------------------------------------------------------------------------------
def check_dead_card(player_positions_on_board, card_positions):
    count = 0
    for position in card_positions:
        # print("position", position)
        x, y = position
        # print("self.player_positions_on_board", self.player_positions_on_board)
        if player_positions_on_board[x][y] != 0:
            count += 1
    return count >= 2


def replace_dead_cards(
    player, card_position_map, player_positions_on_board, used, deck
):
    # print("checking for dead cards", player.name, player.cards)
    jacks = ["JS", "JC", "JD", "JH"]
    cards = list(player.cards)
    for card in cards:
        if card not in jacks:
            # print("card", card)
            card_positions = card_position_map[card]
            # print("card_positions", card_positions)
            dead_card = check_dead_card(player_positions_on_board, card_positions)
            if dead_card:
                # print("replacing dead card", player.name, cards, card)
                # sys.exit()
                update_player_cards(
                    player, card=card, used=used, deck=deck, x=0, y=0, dead=True
                )
    return player.cards


def update_player_cards(player, card, used, deck, x, y, dead=False):
    if dead:
        player.remove_dead_card(card, x, y)
    else:
        player.remove_card(card, x, y)
    new_card = get_new_card(used, deck)
    # print("updating player cards", player.name, "card removed", card, "new_card", new_card)
    if new_card is not None:
        player.add_card(new_card)


def get_new_card(used, deck):
    while deck:
        newCard = deck.pop(0)
        if not used[newCard] == 2:
            used[newCard] += 1
            return newCard


# -----------------------------------------------------------------------------------------------------------------------------
# Board State Functions
# -----------------------------------------------------------------------------------------------------------------------------
def game_board_full(player_positions_on_board):
    """
    Check if the board is full pieces and there's no room for more to go in
    """
    _game_over = np.all(player_positions_on_board)
    return _game_over


def game_deck_empty(deck):
    """Check if the game's run out of cards in the deck"""
    _game_over = len(deck) <= 0
    return _game_over


def player_hand_empty(player1_cards, player2_cards):
    _game_over = len(player1_cards) <= 0 or len(player2_cards) <= 0
    return _game_over


def is_game_over(player_positions_on_board, deck, player1_cards, player2_cards):
    _game_over = (
        game_board_full(player_positions_on_board)
        or game_deck_empty(deck)
        or player_hand_empty(player1_cards, player2_cards)
    )
    return _game_over


def valid_positions_for_cards(
    card, opponent, card_position_map, player_positions_on_board
):
    jacks = ["JS", "JC", "JD", "JH"]
    if card not in jacks:
        valid_positions = card_position_map[card]
    elif card in ["JS", "JH"]:
        valid_positions = get_opponent_positions_on_board(
            opponent, player_positions_on_board
        )
        # print("valid_positions for one_eyed jacks", valid_positions)
    elif card in ["JD", "JC"]:
        valid_positions = get_empty_positions_on_board(player_positions_on_board)
        # print("valid_positions for two_eyed jacks", valid_positions)
    return valid_positions


def get_opponent_positions_on_board(player_number, player_positions_on_board):
    # print("getting opponent_positions", self.player_positions_on_board)
    opponent_positions = np.argwhere(player_positions_on_board == player_number)
    return opponent_positions


def get_empty_positions_on_board(player_positions_on_board):
    # print("getting empty_positions", self.player_positions_on_board)
    zero_indices = np.argwhere(player_positions_on_board == 0)
    return zero_indices


def check_sequence(x, y, player, board):  # Don't need to pass board as an argument here
    """
    Check if there's a sequence of 5 and the player has won with the new move.
    Return true if yes; otherwise returns false
    For efficiency, we only need to check the row/cols/diagonals through the most recent move (at (row, column))
    """
    # print("x, y from check sequence", x, y)
    winner = None
    sequence_count = 0
    sequence_length = 5
    corner_sequence_length = 4
    corners = -1
    str_board = board.astype(str)
    player_str = str(player.number)
    victory_patterns = [
        player_str * sequence_length,  # 5 in a row
        str(corners)
        + player_str * corner_sequence_length,  # 4 in a row plus a corner at the start
        player_str * corner_sequence_length
        + str(corners),  # 4 in a row plus a corner at the end
    ]
    if x is not None and y is not None:
        # fix needed. churrent patterns are for sequences of 10??
        row_str = "".join(str_board[x, :])
        col_str = "".join(str_board[:, y])
        up_diag_str = "".join(np.diagonal(str_board, offset=(y - x)))
        down_diag_str = "".join(
            np.diagonal(np.rot90(str_board), offset=-str_board.shape[1] + (y + x) + 1)
        )

        lines = [row_str, col_str, up_diag_str, down_diag_str]
        for line in lines:
            for victory_pattern in victory_patterns:
                if victory_pattern in line:
                    # _game_over = True
                    winner = player
                    # print("victory_pattern", victory_pattern, "line", line)
                    sequence_count += 1

    return sequence_count > 0, winner


# -----------------------------------------------------------------------------------------------------------------------------
# Move Simulation
# -----------------------------------------------------------------------------------------------------------------------------
def apply_move(board, x, y, number_to_fill):
    """Function to apply simulated move in place"""
    original_number = board[x, y]
    board[x, y] = number_to_fill
    return original_number


def undo_move(board, x, y, original_number):
    board[x, y] = original_number


# -----------------------------------------------------------------------------------------------------------------------------
# Validate moves on board
# -----------------------------------------------------------------------------------------------------------------------------


def is_valid_move(x, y, player, card, player_positions_on_board):
    rows, columns = player_positions_on_board.shape
    # check if valid spot on the board is picked, if not return False
    # print("player_position_on_board \n", player_positions_on_board)
    move_position = player_positions_on_board[x][y]
    if not (0 <= x < rows and 0 <= y < columns) and not card in player.cards:
        return False, -1

    # check if the cell is one of the four corners. If it is, it's an invalid move
    if move_position == -1:
        # print("Corners are free for everyone to use!")
        return False, -1

    # check if player is trying to place a chip in a cell that they already occupy.
    if move_position == player.number:
        # print("You're already there", "move_position", move_position)
        return False, -1

    # check if the player is trying to place the chip in a cell that the opponent occupies. If yes, check if they have a remove card (one eyed jack) to do so. If not, return an invalid move
    if move_position > 0 and move_position != player.number:
        # print("condition to remove card")
        number_to_fill = 0
        if player.has_remove_card():
            # print("remove card found and used", player.has_remove_card())
            return True, number_to_fill
        return False, -1

    # if the cell being considered is empty, check if they have the exact card or if they have a wild card (two eyed jack)
    if move_position == 0:
        # print("valid empty cell found")
        number_to_fill = player.number
        if card in player.cards:
            return True, number_to_fill
        elif player.has_wild_card():
            return True, number_to_fill
        return False, -1
