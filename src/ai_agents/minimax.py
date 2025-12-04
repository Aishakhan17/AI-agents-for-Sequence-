import math
import numpy as np
import threading
import random
import traceback
from copy import deepcopy

from .minimax_engine import MinimaxEngine
from .minimax_perfect_information_strategy import PerfectInformationStrategy
from .minimax_random_modelling_strategy import RandomModellingStrategy
from .minimax_bayesian_modelling_strategy import BayesianModellingStrategy

from ai_agents.base_agent import BaseAgent
from ai_agents.static_evaluator import StaticEvaluatorAgent
from ai_agents.bayesian_modeling import BayesianBeliefModel
from ai_agents.ai_agents_helper_functions import (
    set_simulation_deck,
)

from backend.board_utils import is_valid_move


class MinimaxAgent(BaseAgent):
    def __init__(self, name, mode, strategy=None):
        super().__init__(name)

        # instantiate static evaluator for move heuristics
        self.name = f"{name}_{mode}"
        self.static_evaluator = StaticEvaluatorAgent(name="STATIC_EVALUATOR")
        self.minimax_engine = MinimaxEngine(static_evaluator=self.static_evaluator)
        self.mode = mode
        self.bayesian_agent = None
        self.strategy = strategy
        print("self.mode", self.mode)
        # set the mode for the minimax agent to be used. Full knowledge is basic minimax that has complete access to opponent hand. Random modelling randomly samples opponent hands from remaining deck. Bayesian model implements bayesian belief system and samples hands based on probabilities

    def select_move(self, player, opponent, board):
        # set simulation deck
        self.deck = set_simulation_deck(
            player_used_cards=player.used_cards,
            player_cards=player.cards,
            opponent_used_cards=opponent.used_cards,
            player_dead_cards=player.dead_cards,
            opponent_dead_cards=opponent.dead_cards,
        )
        # set sample size for shortlisted hands that determines how many possible hands/threads to simulate
        sample_size_final_hands = 5

        # based on agent mode, instantiate the relevant agent
        if self.strategy is None:
            if self.mode == "perfect_information":
                self.strategy = PerfectInformationStrategy(
                    self.name, self.minimax_engine
                )

            elif self.mode == "random_opponent_modelling":
                self.strategy = RandomModellingStrategy(
                    self.name, self.minimax_engine, sample_size=sample_size_final_hands
                )

            elif self.mode == "bayesian_opponent_modelling":
                if self.bayesian_agent is None:
                    sample_size_possible_hands = 100
                    print(
                        "instantiating bayesian model",
                        board.player_positions_on_board,
                        board.card_position_map,
                    )
                    self.bayesian_agent = BayesianBeliefModel(
                        self.deck,
                        sample_size=sample_size_possible_hands,
                        board=board.player_positions_on_board,
                        card_position_map=board.card_position_map,
                        opponent=opponent.number,
                    )
                print("getting bayesian strategy", sample_size_final_hands)
                self.strategy = BayesianModellingStrategy(
                    self.name,
                    self.minimax_engine,
                    self.bayesian_agent,
                    sample_size=sample_size_final_hands,
                )
        if self.mode == "bayesian_opponent_modelling":
            if len(opponent.used_cards) != 0:
                last_opponent_move = opponent.used_cards[-1][0]
                last_opponent_move_pos = opponent.used_cards[-1][-1]

                self.bayesian_agent.update_belief(
                    deck=self.deck,
                    observed_card=last_opponent_move,
                    observed_card_pos=last_opponent_move_pos,
                    board=board,
                    player=opponent.number,
                    evaluator=self.static_evaluator,
                )

        best_action, best_move, best_value = self.strategy.select_best_move(
            player, opponent, board, self.deck
        )
        print(
            "best_action from minimax",
            best_action,
            "best_move",
            best_move,
            player.name,
            player.number,
        )

        if best_move is not None:
            x, y = best_action
            is_valid, n_to_fill = is_valid_move(
                x, y, player, best_move, board.player_positions_on_board
            )

            if is_valid:
                return x, y, n_to_fill, best_move
        elif best_move is None:
            print(
                "none move found",
                best_move,
                best_action,
                board.deck,
                board.player_positions_on_board,
                "player.cards",
                player.cards,
                "opponent.cards",
                opponent.cards,
            )
        return best_move
