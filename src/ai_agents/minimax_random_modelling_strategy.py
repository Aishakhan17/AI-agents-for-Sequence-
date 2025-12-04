import math
import traceback
import threading
from types import SimpleNamespace
from copy import deepcopy
import numpy as np
from .minimax_strategy_base import ModellingStrategy
from backend.board_utils import replace_dead_cards
from ai_agents.ai_agents_helper_functions import possible_opponent_hands


class RandomModellingStrategy(ModellingStrategy):
    def __init__(self, name, minimax_engine, sample_size=5):
        super().__init__(minimax_engine)
        self.name = name
        self.sample_size = sample_size
        print("self.name", self.name)

    def select_best_move(self, player, opponent, board, simulation_deck):
        move_stats = []
        # run_mode = "thread"
        run_mode = "synchronous"
        sample_hands = [
            possible_opponent_hands(
                self.sample_size,
                deck=simulation_deck,
                card_position_map=board.card_position_map,
                player_positions_on_board=board.player_positions_on_board,
                opponent=opponent,
            )
            for _ in range(self.sample_size)
        ]
        print("sample_hands", sample_hands)
        if run_mode == "thread":
            best_action, best_move, best_value = self.run_threaded(
                player=player,
                opponent=opponent,
                sample_hands=sample_hands,
                move_stats=move_stats,
                simulation_deck=simulation_deck,
                card_position_map=board.card_position_map,
                player_positions_on_board=board.player_positions_on_board,
                used=board.used,
            )
        elif run_mode == "synchronous":
            best_action, best_move, best_value = self.run_synchronous(
                player=player,
                opponent=opponent,
                sample_hands=sample_hands,
                move_stats=move_stats,
                simulation_deck=simulation_deck,
                card_position_map=board.card_position_map,
                player_positions_on_board=board.player_positions_on_board,
                used=board.used,
            )
        return best_action, best_move, best_value

    # -------------------------Synchronous Mode ------------------------------------------------

    def run_synchronous(
        self,
        player,
        opponent,
        sample_hands,
        move_stats,
        simulation_deck,
        card_position_map,
        player_positions_on_board,
        used,
    ):
        original_opponent_hand = list(opponent.cards)

        for sampled_hand in sample_hands:
            try:
                # generate random opponent hand
                opponent.cards = sampled_hand
                # replace dead cards from that hand
                # opponent.cards = replace_dead_cards(
                #     player=opponent,
                #     card_position_map=card_position_map,
                #     player_positions_on_board=player_positions_on_board,
                #     used=used,
                #     deck=simulation_deck,
                # )

                # run minimax synchronously
                best_action, best_move, best_value = self.minimax_engine.evaluate(
                    board=player_positions_on_board,
                    deck=simulation_deck,
                    card_position_map=card_position_map,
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
                print("Exception in minimax loop:", e)
                traceback.print_exc()

        # restore opponent’s real hand
        opponent.cards = original_opponent_hand
        print("move_stats", move_stats)
        if move_stats:
            best_action, best_move, best_value = max(move_stats, key=lambda x: x[2])
        else:
            print("No valid moves found in RandomModellingStrategy")
            best_action, best_move, best_value = None, None, None

        return best_action, best_move, best_value

    # -------------------------THREAD MODE ------------------------------------------------
    def run_threaded(
        self,
        player,
        opponent,
        sample_hands,
        move_stats,
        simulation_deck,
        card_position_map,
        player_positions_on_board,
        used,
    ):
        threads = []
        lock = threading.Lock()

        for sampled_hand in sample_hands:
            thread_opponent = deepcopy(opponent)
            thread_board = np.copy(player_positions_on_board)
            thread_deck = simulation_deck.copy()
            thread_opponent.cards = sampled_hand
            # thread_opponent.cards = replace_dead_cards(
            #     player=thread_opponent,
            #     card_position_map=card_position_map,
            #     player_positions_on_board=thread_board,
            #     used=used,
            #     deck=thread_deck,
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

        # opponent.hand = original_opponent_cards
        if len(move_stats) != 0:
            best = max(move_stats, key=lambda x: x[2])
            best_action, best_move, best_value = best

        elif (
            len(move_stats) == 0
        ):  # just a statement to check why code crashes - move stats is empty at some point in the game. player holding all dead cards
            print("move_stats", move_stats)
            best_action, best_move, best_value = None, None, None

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
