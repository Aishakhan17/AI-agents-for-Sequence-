import math
from copy import deepcopy
import statistics
import random
import numpy as np
from backend.board_utils import valid_positions_for_cards


def possible_opponent_hands(
    sample_size,
    deck,
    card_position_map,
    player_positions_on_board,
    opponent,
):
    """
    Generate a plausible opponent hand biased toward playable cards.
    Instead of purely random, cards with more valid placements on the board
    are more likely to be drawn.
    """

    if len(deck) >= 7:
        k = 7
    else:
        k = max(1, len(deck) // sample_size)

    # compute playability weights
    weights = []
    for card in deck:
        if card in ["JS", "JC", "JD", "JH"]:  # jacks handled separately
            weight = 2  # give them small positive weight
        else:
            possible_actions = valid_positions_for_cards(
                card=card,
                opponent=opponent,  # assuming opponent is always "2" here, adjust if needed
                card_position_map=card_position_map,
                player_positions_on_board=player_positions_on_board,
            )
            weight = len(possible_actions) + 1e-3  # add small epsilon to avoid zero
        weights.append(weight)

    weights = np.array(weights, dtype=np.float64)
    weights /= weights.sum()  # normalize into probability distribution

    # sample opponent hand biased by playability
    if deck:
        sample_hand = [
            str(card)
            for card in np.random.choice(deck, size=k, replace=False, p=weights)
        ]

    # print("sample_hand", sample_hand)
    return sample_hand


# def possible_opponent_hands_random(sample_size, deck):
#     if len(deck) >= 7:
#         k = 7
#     else:
#         k = len(deck) // sample_size
#     sample_hand = random.sample(deck, k=k)
#     return sample_hand


def set_simulation_deck(
    player_used_cards,
    player_cards,
    opponent_used_cards,
    player_dead_cards,
    opponent_dead_cards,
):
    """
    Function that mimics the actual deck and picks sample hands for the opponent. Takes full deck and removes player cards and used opponent cards to create sample hands.
    """
    deck = [
        f"{i}{j}" for i in list("KQJA") + list(map(str, range(2, 11))) for j in "SHCD"
    ] * 2

    player_used_cards = [card[0] for card in player_used_cards]
    opponent_used_cards = [card[0] for card in opponent_used_cards]
    player_dead_cards = [card[0] for card in player_dead_cards]
    opponent_dead_cards = [card[0] for card in opponent_dead_cards]
    # print(
    #     "player_cards",
    #     player_cards,
    #     "player_used_cards",
    #     player_used_cards,
    #     "opponent_used_cards",
    #     opponent_used_cards,
    #     "player_dead_cards",
    #     player_dead_cards,
    #     "opponent_dead_cards",
    #     opponent_dead_cards,
    # )
    observed_cards = []
    observed_cards.extend(player_cards)
    observed_cards.extend(player_used_cards)
    observed_cards.extend(opponent_used_cards)
    observed_cards.extend(player_dead_cards)
    observed_cards.extend(opponent_dead_cards)
    # print("observed_cards", len(observed_cards), "observed_cards", observed_cards)
    for observed_card in observed_cards:
        if observed_card in deck:
            # print("card found", observed_card)
            deck.remove(observed_card)
    return deck


def get_remaining_deck(deck, sample_hand):
    # print(len(deck))
    if deck:
        remaining_deck = deepcopy(deck)
        for card in sample_hand:
            if card in remaining_deck:
                remaining_deck.remove(card)
        if remaining_deck == deck:
            print("deck", deck, "remaining_deck", remaining_deck, "card", card)
        return remaining_deck
    return []


def calculate_belief_entropy(belief):
    entropy = 0.0
    for p in belief.values():
        if p > 0:
            entropy -= p * math.log2(p)
    return entropy


def sandbox_validate_moves(board, x, y, player, card):
    move_position = board[x][y]
    rows = 10
    columns = 10

    if not (0 <= x < rows and 0 <= y < columns):
        return False, -1
    if move_position == -1:
        # print("Corners are free for everyone to use!")
        return False, -1

    # check if player is trying to place a chip in a cell that they already occupy.
    if move_position == player:
        # print("You're already there", "move_position", move_position)
        return False, -1

    # check if the player is trying to place the chip in a cell that the opponent occupies. If yes, check if they have a remove card (one eyed jack) to do so. If not, return an invalid move
    if move_position > 0 and move_position != player:
        # print("condition to remove card")
        number_to_fill = 0
        if card == "JS" or card == "JH":
            # print("remove card found and used", player.has_remove_card())
            return True, number_to_fill
        return False, -1

    # if the cell being considered is empty, check if they have the exact card or if they have a wild card (two eyed jack)
    if move_position == 0:
        # print("valid empty cell found")
        number_to_fill = player
        return True, number_to_fill


def prepare_base_board_for_bayesian_observation(
    board, observed_card, observed_card_pos, opponent
):
    board_copy = np.copy(board)
    # assert board_copy != board
    if observed_card_pos is not None:
        obs_x, obs_y = observed_card_pos
        if observed_card == "JS" or observed_card == "JH":
            board_copy[obs_x][obs_y] = opponent
        else:
            board_copy[obs_x][obs_y] = 0
    return board_copy


def build_likelihood_cache(
    board,
    observed_card,
    observed_card_pos,
    player,
    opponent,
    evaluator,
    cards_in_range,
):
    base_board = prepare_base_board_for_bayesian_observation(
        board, observed_card, observed_card_pos, opponent
    )
    cache = {}
    for card, (x, y) in cards_in_range:
        score = score_moves(
            board_array=base_board,
            x=x,
            y=y,
            player=player,
            opponent=opponent,
            card=card,
            evaluator=evaluator,
        )
        cache[(card, (x, y))] = score
    return cache


def score_moves(board_array, x, y, player, opponent, card, evaluator):
    original_cell_value = board_array[x, y]
    is_valid, number_to_fill = sandbox_validate_moves(
        board=board_array,
        x=x,
        y=y,
        player=player,
        card=card,
    )
    if not is_valid:
        return -1000
    board_array[x, y] = number_to_fill
    score = evaluator.select_move(board_array, player, opponent)
    board_array[x, y] = original_cell_value
    return score


def get_softmax_probabilities(scores):
    scores = np.asarray(scores, dtype=np.float64)
    if scores.size == 1:
        return np.array([1.0])
    # subtract max for numerical stability
    shifted = scores - scores.max()
    exp_vals = np.exp(shifted)
    return exp_vals / exp_vals.sum()


def get_cards_in_win_length_range(board, player_positions_on_board, observed_card_pos):
    directions = [(0, 1), (1, 0), (1, 1), (-1, 1)]
    x, y = observed_card_pos
    lines = []
    for dx, dy in directions:
        line = get_lines(board, player_positions_on_board, x, y, dx, dy)
        lines.extend(line)
    return lines


def get_lines(board, player_positions_on_board, x, y, dx, dy):
    rows, cols = len(board), len(board[0])
    line = []
    r, c = x, y

    while 0 <= r - dx < rows and 0 <= c - dy < cols:
        # print("r,c first while loop", r, c)
        r -= dx
        c -= dy

    while 0 <= r < rows and 0 <= c < cols:
        # print("r, c second while loop", r, c, line)
        if player_positions_on_board[r][c] == 0:
            line.append((board[r][c], (r, c)))
        r += dx
        c += dy
    return line
