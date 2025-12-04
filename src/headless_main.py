import json
import sys
import numpy as np
import cProfile
import pstats
import time
import statsmodels.stats.api as sms
import matplotlib.pyplot as plt
from backend.board import Board
from views.agents import get_controller_pair
from setup import (
    get_preset_name,
    check_if_minimax_agent_selected,
    get_minimax_agent_mode,
)
from backend.board_utils import (
    replace_dead_cards,
    game_board_full,
    game_deck_empty,
    check_sequence,
    is_game_over,
)


class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NumpyEncoder, self).default(obj)


def snapshot_player_state(player):
    """Take a snapshot of a player's cards/used/dead for logging."""
    return {
        "cards": list(player.cards),
        "used_cards": list(player.used_cards),
        "dead_cards": list(player.dead_cards),
    }


def build_results(player_to_play, opponent, board, has_won, winner=None):
    """Build a results dict for game termination."""
    results = {
        "has_won": has_won,
        "winner_player_number": winner.number if winner else None,
        "winner_name": winner.name if winner else None,
        f"player_{player_to_play.number}_name": player_to_play.name,
        f"player_{opponent.number}_name": opponent.name,
        "board_state": board.player_positions_on_board,
        f"player_{player_to_play.number}_used_cards": list(player_to_play.used_cards),
        f"player_{opponent.number}_used_cards": list(opponent.used_cards),
        f"player_{player_to_play.number}_dead_cards": list(player_to_play.dead_cards),
        f"player_{opponent.number}_dead_cards": list(opponent.dead_cards),
    }
    return results


def play_game(
    game_id,
    preset_name,
    controller_pair,
    minimax_modes,
    verbose=True,
    player_to_play=None,
):
    logs = {}
    move_time_record = {}

    # --------------------------------------------------------------
    # Initialize board and players
    # --------------------------------------------------------------
    board = Board(
        preset_name=preset_name,
        controller_pair=controller_pair,
        minimax_modes=minimax_modes,
    )
    if player_to_play is None:
        player_to_play, opponent = board._calculate_player_to_play()

    has_won = False
    _game_over = False
    turn = 0

    # --------------------------------------------------------------
    # Main game loop
    # --------------------------------------------------------------
    while not has_won and not _game_over:
        turn += 1

        # -- replace dead cards before every move --
        player_to_play.cards = replace_dead_cards(
            player_to_play,
            board.card_position_map,
            board.player_positions_on_board,
            used=board.used,
            deck=board.deck,
        )

        # agent selects a move
        agent = board.agent_instances[player_to_play.name]
        t0 = time.perf_counter()
        x, y, number_to_fill, card = agent.select_move(player_to_play, opponent, board)
        print("x, y, number_to_fill, card from headless", x, y, number_to_fill, card)
        t1 = time.perf_counter()
        move_time = t1 - t0

        # -- update board with the move --
        move_made = board.set_box_agents(x, y, number_to_fill, player_to_play, card)
        # print("move_made", board.player_positions_on_board)
        if not move_made:
            print(
                "board.player_positions_on_board",
                board.player_positions_on_board,
                x,
                y,
                card,
                number_to_fill,
            )
            sys.exit()

        # --------------------------------------------------------------
        # Logging for one game
        # --------------------------------------------------------------
        logs[turn] = {
            "move_time": move_time,
            "agent_name": player_to_play.name,
            "agent_number": player_to_play.number,
            "agent_state": snapshot_player_state(player_to_play),
            "card_played": card,
            "number_to_fill": number_to_fill,
            "move_position_on_board": (x, y),
            "board_state": board.player_positions_on_board.tolist(),
        }

        # --------------------------------------------------------------
        # Check for win/draw
        # --------------------------------------------------------------
        has_won, winner = check_sequence(
            x, y, player_to_play, board.player_positions_on_board
        )
        if has_won:
            results = build_results(player_to_play, opponent, board, has_won, winner)
        elif game_deck_empty(board.deck) or game_board_full(
            board.player_positions_on_board
        ):
            results = build_results(player_to_play, opponent, board, has_won, None)

        _game_over = is_game_over(
            board.player_positions_on_board,
            board.deck,
            board.player1.cards,
            board.player2.cards,
        )

        # swap turns
        player_to_play, opponent = opponent, player_to_play

    # --------------------------------------------------------------
    # Post-processing (timing, entropy etc.)
    # --------------------------------------------------------------
    for key, values in logs.items():
        if "move_time" in values:
            agent_name = values["agent_name"]
            if agent_name not in move_time_record:
                move_time_record[agent_name] = {}
            move_time_record[agent_name][key] = values["move_time"]

    if "move_time_record" not in results:
        results["move_time_record"] = move_time_record

    minimax = None
    if (
        player_to_play.name == "MINIMAX_bayesian_opponent_modelling"
        or opponent.name == "MINIMAX_bayesian_opponent_modelling"
    ):
        print("minimax found")
        agent = board.agent_instances["MINIMAX_bayesian_opponent_modelling"]
        if agent.mode == "bayesian_opponent_modelling":
            print(
                "getting entropy record",
                agent.bayesian_agent.entropy_record,
            )
            results["entropy_record"] = agent.bayesian_agent.entropy_record

    return results, logs, board.agent_instances, board.player1.name, board.player2.name


def run_game(
    number_of_simulations, batch_number, preset_name, controller_pair, minimax_modes
):
    # --------------------------------------------------------------
    # Initialize variables
    # --------------------------------------------------------------
    record = {"draws": 0}
    game_logs = {}
    entropy_records = []

    # --------------------------------------------------------------
    # Main simulation loop
    # --------------------------------------------------------------
    for i in range(number_of_simulations):
        print(f"Round {i+1}")
        game_id = i
        results, logs, agent_instances, player1, player2 = play_game(
            game_id=i,
            preset_name=preset_name,
            controller_pair=controller_pair,
            minimax_modes=minimax_modes,
        )

        # --------------------------------------------------------------
        # Logging for all gamees in number of simulations
        # --------------------------------------------------------------
        if game_id not in game_logs:
            game_logs[game_id] = {}
        game_logs[game_id] = logs

        key = "game_entropy_record"
        if key in results:
            entropy_records.append(results[key])

        if results["has_won"]:
            winner_player_number = results["winner_player_number"]
            winner_name = results["winner_name"]

            print(f"Player {winner_player_number}, {winner_name}, wins.")
            if winner_player_number not in record:
                record[winner_player_number] = {}
                record[winner_player_number]["player_name"] = winner_name
                record[winner_player_number]["wins"] = 1
            else:
                record[winner_player_number]["wins"] += 1
        else:
            print("Draw")
            record["draws"] += 1
        game_logs[game_id]["results"] = results
        # game_logs[game_id]["move_time_record"] = move_time_record

    if "simulation record" not in game_logs:
        game_logs["simulation results"] = record
    # --------------------------------------------------------------
    # Dump simulation data to json format
    # --------------------------------------------------------------
    file_name = f"{player1}_vs_{player2}_batch_{batch_number}_simulation_results.json"
    with open(file_name, "w") as f:  # make this dynamic
        json.dump(game_logs, f, indent=4, cls=NumpyEncoder)

    if entropy_records:
        entropy_file_name = f"{preset_name}_batch_number_{batch_number}_entropy_records"
        with open(entropy_file_name, "w") as f:  # make this dynamic
            json.dump(entropy_records, f, indent=4, cls=NumpyEncoder)
    return game_logs, preset_name, agent_instances, player1, player2


def run_multiple_simulation_batches(number_of_batches, number_of_simulations):
    batch_results = []

    preset_name = get_preset_name()
    controller_pair = get_controller_pair(preset_name)
    minimax_selected, count = check_if_minimax_agent_selected(controller_pair)

    if minimax_selected:
        minimax_modes = get_minimax_agent_mode(count)

    for i in range(number_of_batches):
        results, preset_name, agent_instances, player1, player2 = run_game(
            number_of_simulations=number_of_simulations,
            batch_number=i + 1,
            preset_name=preset_name,
            controller_pair=controller_pair,
            minimax_modes=minimax_modes,
        )
        batch_results.append(results["simulation results"])
    file_name = f"{player1}_vs_{player2}_cumulative_simulation_results.json"
    with open(file_name, "w") as f:  # make this dynamic
        json.dump(batch_results, f, indent=4, cls=NumpyEncoder)
    return batch_results, agent_instances


# def calculate_win_confidence_interval(wins, total_games, alpha=0.05):
#     """
#     Function to compute the win rate confidence interval for each player
#     """
#     win_rate = wins / total_games
#     ci_high, ci_low = sms.proportion_confint(
#         wins, total_games, alpha=alpha, method="wilson"
#     )
#     return win_rate, ci_high, ci_low


# def plot_confidence_intervals(
#     agent_instances, batch_results, number_of_batches, number_of_simulations
# ):
#     players = []
#     for key in agent_instances.keys():
#         players.append(key)
#     print("players from plot interval", players)
#     player_1 = players[0]
#     player_1_num = 1
#     player_1_rates, player_1_highs, player_1_lows = [], [], []

#     player_2 = players[-1]
#     player_2_num = 2
#     player_2_rates, player_2_highs, player_2_lows = [], [], []

#     for batch in batch_results:
#         print("batch", batch)
#         total_games = number_of_simulations

#         # player 1 wins
#         if player_1_num in batch:
#             print("player found", batch[player_1_num])
#             wins = batch[player_1_num]["wins"]
#             rate, ci_high, ci_low = calculate_win_confidence_interval(wins, total_games)
#             player_1_rates.append(rate)
#             player_1_highs.append(ci_high)
#             player_1_lows.append(ci_low)

#         # player 2 wins
#         if player_2_num in batch:
#             print("this si running", batch[player_2_num])
#             wins = batch[player_2_num]["wins"]
#             rate, ci_high, ci_low = calculate_win_confidence_interval(wins, total_games)
#             player_2_rates.append(rate)
#             player_2_highs.append(ci_high)
#             player_2_lows.append(ci_low)

#     x = np.arange(len(batch_results))
#     print("x", x, "player_1_rates", player_1_rates, "player_2_rates", player_2_rates)
#     plt.errorbar(
#         x,
#         player_1_rates,
#         yerr=[player_1_lows, player_1_highs],
#         fmt="o-",
#         capsize=5,
#         label=player_1,
#     )
#     plt.errorbar(
#         x,
#         player_2_rates,
#         yerr=[player_2_lows, player_2_highs],
#         fmt="o-",
#         capsize=5,
#         label=player_2,
#     )
#     plt.xticks(x, [f"Batch {i+1}" for i in x])
#     plt.ylim(0, 1)
#     plt.ylabel("Win Rate")
#     plt.xlabel("Batch")
#     plt.title("Win Rate with 95% Confidence Interval")
#     plt.legend()
#     plt.grid(True, linestyle="--", alpha=0.6)
#     plt.show()
#     plt.savefig(f"{player_1}_vs_{player_2}_confidence_interval.png")


# def plot_player_decision_making_time_per_move:

number_of_batches = int(input("Enter the number of simulation batches \n"))
number_of_simulations = int(input("Enter the number of simulations you want to run \n"))


def run():
    batch_results, agent_instances = run_multiple_simulation_batches(
        number_of_batches=number_of_batches, number_of_simulations=number_of_simulations
    )


if __name__ == "__main__":
    profiler = cProfile.Profile()
    profiler.enable()
    run()
    profiler.disable()

    stats = pstats.Stats(profiler).sort_stats("cumtime")  # cumulative time
    stats.print_stats(20)  # top 20 functions
# plot_confidence_intervals(
#     agent_instances, batch_results, number_of_batches, number_of_simulations
# )
