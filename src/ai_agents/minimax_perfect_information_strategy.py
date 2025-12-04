import math
from .minimax_strategy_base import ModellingStrategy


class PerfectInformationStrategy(ModellingStrategy):
    def __init__(self, name, minimax_engine):
        super().__init__(minimax_engine)
        self.name = name

    def select_best_move(self, player, opponent, board, simulation_deck=None):
        best_action, best_move, best_value = self.minimax_engine.evaluate(
            board=board.player_positions_on_board,
            card_position_map=board.card_position_map,
            deck=board.deck,
            current_player=player,
            opponent=opponent,
            root_player=player,
            current_depth=0,
            max_depth=3,
            alpha=-math.inf,
            beta=math.inf,
            last_action=None,
        )
        print("best_action from omnimax", best_action, best_move, best_value)
        return best_action, best_move, best_value
