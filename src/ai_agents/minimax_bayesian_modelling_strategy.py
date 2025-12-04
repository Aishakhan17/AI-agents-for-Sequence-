import math
import threading
import traceback
import numpy as np
from copy import deepcopy

from .minimax_strategy_base import ModellingStrategy

# from bayesian_modeling import BayesianBeliefModel
from backend.board_utils import replace_dead_cards


class BayesianModellingStrategy(ModellingStrategy):
    def __init__(self, name, minimax_engine, bayesian_agent, sample_size):
        super().__init__(minimax_engine)
        self.name = name
        self.bayesian_agent = bayesian_agent
        self.sample_size = sample_size

    def select_best_move(self, player, opponent, board, simulation_deck):
        print("board that bayesian is getting", board.player_positions_on_board)
        move_stats = []
        # run_mode = "thread"
        run_mode = "synchronous"
        sample_hands = self.bayesian_agent.most_probable_hands(top_n=self.sample_size)
        print("sample_hands bayesian", sample_hands, len(sample_hands))

        if run_mode == "thread":
            best_action, best_move, best_value = self.run_threaded(
                player=player,
                opponent=opponent,
                move_stats=move_stats,
                sample_hands=sample_hands,
                simulation_deck=simulation_deck,
                card_position_map=board.card_position_map,
                player_positions_on_board=board.player_positions_on_board,
                used=board.used,
            )
        elif run_mode == "synchronous":
            best_action, best_move, best_value = self.run_synchronous(
                player=player,
                opponent=opponent,
                move_stats=move_stats,
                sample_hands=sample_hands,
                simulation_deck=simulation_deck,
                card_position_map=board.card_position_map,
                player_position_on_board=board.player_positions_on_board,
                used=board.used,
            )
        return best_action, best_move, best_value

    def run_synchronous(
        self,
        player,
        opponent,
        move_stats,
        sample_hands,
        simulation_deck,
        card_position_map,
        player_position_on_board,
        used,
    ):
        original_opponent_hand = opponent.cards
        for sampled_hand in sample_hands:
            try:
                opponent.cards = list(sampled_hand)
                # opponent.cards = replace_dead_cards(
                #     player=opponent,
                #     card_position_map=card_position_map,
                #     player_positions_on_board=player_position_on_board,
                #     used=used,
                #     deck=simulation_deck,
                # )
                best_action, best_move, best_value = self.minimax_engine.evaluate(
                    board=player_position_on_board,
                    card_position_map=card_position_map,
                    deck=simulation_deck,
                    current_player=player,
                    opponent=opponent,
                    root_player=player,
                    current_depth=0,
                    max_depth=2,
                    alpha=-math.inf,
                    beta=math.inf,
                    last_action=None,
                )
                if best_action is not None:
                    move_stats.append((best_action, best_move, best_value))
            except Exception as e:
                print("Exception in synchronous minimax loop:", e)
                traceback.print_exc()
        # restore opponent's real cards here
        opponent.cards = original_opponent_hand
        if len(move_stats) != 0:
            best = max(move_stats, key=lambda x: x[2])
            best_action, best_move, best_value = best

        elif (
            len(move_stats) == 0
        ):  # just a statement to check why code crashes - move stats is empty at some point in the game. player holding all dead cards
            print("move_stats", move_stats)
        return best_action, best_move, best_value

    def run_threaded(
        self,
        player,
        opponent,
        move_stats,
        sample_hands,
        simulation_deck,
        card_position_map,
        player_positions_on_board,
        used,
    ):
        threads = []
        lock = threading.Lock()
        for i in range(len(sample_hands)):
            thread_opponent = deepcopy(opponent)
            thread_opponent.cards = sample_hands[i]
            thread_board = np.copy(player_positions_on_board)
            thread_deck = simulation_deck.copy()
            # print("thread_opponent_hand", thread_opponent_hand)
            # thread_opponent.cards = replace_dead_cards(
            #     player=thread_opponent,
            #     card_position_map=card_position_map,
            #     player_positions_on_baord=player_positions_on_board,
            #     used=used,
            #     deck=self.deck,
            # )
            thread = threading.Thread(
                target=self.run_minimax_thread,
                args=(
                    player,
                    thread_board,
                    card_position_map,
                    move_stats,
                    thread_opponent,
                    thread_deck,
                    lock,
                ),
            )
            threads.append(thread)
            thread.start()

        for t in threads:
            t.join()
        # opponent.cards = original_opponent_hand
        if len(move_stats) != 0:
            best = max(move_stats, key=lambda x: x[2])
            best_action, best_move, best_value = best

        elif (
            len(move_stats) == 0
        ):  # just a statement to check why code crashes - move stats is empty at some point in the game. player holding all dead cards
            print("move_stats", move_stats)
        return best_action, best_move, best_value

    def run_minimax_thread(
        self,
        player,
        board,
        card_position_map,
        move_stats,
        opponent,
        simulation_deck,
        lock,
    ):
        try:
            best_action, best_move, best_value = self.minimax_engine.evaluate(
                board=board,
                card_position_map=card_position_map,
                deck=simulation_deck,
                current_player=player,
                opponent=opponent,
                root_player=player,
                current_depth=0,
                max_depth=2,
                alpha=-math.inf,
                beta=math.inf,
                last_action=None,
            )
            if best_action is not None:
                with lock:
                    move_stats.append((best_action, best_move, best_value))

        except Exception as e:
            print("Exception in run_minimax_thread:", e)
            traceback.print_exc()
