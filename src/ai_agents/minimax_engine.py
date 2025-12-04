import math
import numpy as np
from backend.board_utils import (
    is_valid_move,
    is_game_over,
    valid_positions_for_cards,
    check_sequence,
    apply_move,
    undo_move,
)


class MinimaxEngine:
    def __init__(self, static_evaluator, max_depth=3):
        self.static_evaluator = static_evaluator
        self.max_depth = max_depth

    def evaluate(
        self,
        board,
        card_position_map,
        deck,
        current_player,
        opponent,
        root_player,
        current_depth,
        max_depth,
        alpha=-math.inf,
        beta=math.inf,
        last_action=None,
    ):
        # ---------------------------------------------------------------------
        # 1. Terminal check: did the last move complete a sequence?
        # ---------------------------------------------------------------------
        if last_action is not None:
            x, y = last_action
            last_mover = opponent  # because we swapped roles on entry
            has_won, winner = check_sequence(x, y, last_mover, board)
            if has_won:
                if winner == root_player:
                    return (None, None, +100000)
                else:
                    return (None, None, -100000)

        # ---------------------------------------------------------------------
        # 2. Draw/game over condition (board full, deck empty, hand empty)
        # ---------------------------------------------------------------------
        is_terminal = is_game_over(
            player_positions_on_board=board,
            deck=deck,
            player1_cards=current_player.cards,
            player2_cards=opponent.cards,
        )
        if is_terminal:
            return (None, None, 0)  # draw

        # ---------------------------------------------------------------------
        # 3. Leaf node: run static evaluator
        # ---------------------------------------------------------------------
        if current_depth == max_depth:
            score = self.static_evaluator.select_move(
                board, current_player.number, opponent.number
            )
            # If it's opponent's turn at this depth, invert score
            if current_player != root_player:
                score *= -1
            return (None, None, score)

        # ---------------------------------------------------------------------
        # 4. Minimax recursion
        # ---------------------------------------------------------------------
        is_maximizer = current_player == root_player
        best_value = -math.inf if is_maximizer else math.inf
        best_action = None
        best_move = None

        # Iterate over cards in current player's hand
        for card in current_player.cards:
            possible_actions = valid_positions_for_cards(
                card, opponent.number, card_position_map, board
            )
            if len(possible_actions) <= 0:
                continue

            for x, y in possible_actions:
                valid_move, number_to_fill = is_valid_move(
                    x, y, current_player, card, board
                )
                if not valid_move:
                    continue

                # Snapshot board before applying
                snapshot = board.copy()
                prev_value = apply_move(board, x, y, number_to_fill)

                # Recurse with roles swapped
                _, _, value = self.evaluate(
                    board,
                    card_position_map,
                    deck,
                    current_player=opponent,
                    opponent=current_player,
                    root_player=root_player,
                    current_depth=current_depth + 1,
                    max_depth=max_depth,
                    alpha=alpha,
                    beta=beta,
                    last_action=(x, y),
                )

                # Undo move
                undo_move(board, x, y, prev_value)
                assert np.array_equal(board, snapshot), "Undo mismatch!"

                # Update best values
                if is_maximizer:
                    if value > best_value:
                        best_value, best_move, best_action = value, card, (x, y)
                    alpha = max(alpha, value)
                else:
                    if value < best_value:
                        best_value, best_move, best_action = value, card, (x, y)
                    beta = min(beta, value)

                # Alpha-beta cutoff
                if beta <= alpha:
                    break

        return best_action, best_move, best_value
