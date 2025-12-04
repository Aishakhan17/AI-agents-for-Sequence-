import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def main():
    # target_dir = "ROMMA_vs_RANDOM"  # Folder is inside src
    # target_dir = "BayesMin_vs_Random"  # Folder is inside src
    target_dir = "OmniMax_vs_Random"  # Folder is inside src

    move_time_averages_agent = []
    move_time_averages_opponent = []
    plot(
        target_dir=target_dir,
        move_time_averages_agent=move_time_averages_agent,
        move_time_averages_opponent=move_time_averages_opponent,
    )

    move_times_box_plot(move_time_averages_agent, move_time_averages_opponent)


def plot(target_dir, move_time_averages_agent, move_time_averages_opponent):
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    target_dir = os.path.join(BASE_DIR, target_dir)
    games = []
    # agent_name = "MINIMAX_random_opponent_modelling"
    agent_name = "MINIMAX_perfect_information"
    # agent_name = "MINIMAX_bayesian_opponent_modelling"

    opponent_name = "RANDOM"
    # opponent_name = "MINIMAX_bayesian_opponent_modelling"
    for root, _, file_list in os.walk(target_dir):
        print("file_list", file_list)
        for filename in file_list:
            if filename.endswith(".json"):
                file_path = os.path.join(root, filename)
                with open(file_path, "r") as f:
                    data = json.load(f)
                    for key in data.keys():
                        if key != "simulation results":
                            print(
                                "filename",
                                filename,
                                data[key]["results"]["move_time_record"][agent_name],
                            )
                            agent_move_time_record_for_game = data[key]["results"][
                                "move_time_record"
                            ][agent_name]
                            opponent_move_time_record_for_game = data[key]["results"][
                                "move_time_record"
                            ][opponent_name]
                            calculate_move_time_average_per_game(
                                key,
                                agent_move_time_record_for_game,
                                opponent_move_time_record_for_game,
                                move_time_averages_agent,
                                move_time_averages_opponent,
                            )


def calculate_move_time_average_per_game(
    key,
    agent_move_time_record_for_game,
    opponent_move_time_record_for_game,
    move_time_averages_agent,
    move_time_averages_opponent,
):
    # print(
    #     "key from calc",
    #     key,
    # )
    agent_move_time_total = 0
    opponent_move_time_total = 0
    for value in agent_move_time_record_for_game.values():
        agent_move_time_total += value
    # print(
    #     "agent_move_time_total",
    #     agent_move_time_total,
    #     len(agent_move_time_record_for_game),
    # )
    avg_agent_move_time = agent_move_time_total / len(agent_move_time_record_for_game)
    move_time_averages_agent.append(avg_agent_move_time)
    # print("move_time_averages", move_time_averages_agent, len(move_time_averages_agent))
    # print(
    #     "overall_average", sum(move_time_averages_agent) / len(move_time_averages_agent)
    # )
    for value in opponent_move_time_record_for_game.values():
        opponent_move_time_total += value
    avg_opponent_move_time = opponent_move_time_total / len(
        opponent_move_time_record_for_game
    )
    move_time_averages_opponent.append(avg_opponent_move_time)
    # print(
    #     "move_time_averages opponent",
    #     move_time_averages_opponent,
    #     len(move_time_averages_opponent),
    # )
    # print(
    #     "overall_average",
    #     sum(move_time_averages_opponent) / len(move_time_averages_opponent),
    # )


def move_times_box_plot(move_time_averages_agent, move_time_averages_opponent):
    # plt.boxplot([move_time_averages_agent, move_time_averages_opponent], vert=False)
    # plt.xlabel("Average Move Time (seconds)")
    # plt.title("Boxplot of Average Move Times per Game: ROMMA")
    # plt.show()
    # plt.savefig("ROMMA move time average over 300 games")
    # df = pd.DataFrame(
    #     {"ROMMA": move_time_averages_agent, "Random": move_time_averages_opponent}
    # )
    # df = pd.DataFrame(
    #     {
    #         "MINIMAX_perfect_information": move_time_averages_agent,
    #         "MINIMAX_bayesian_opponent_modelling": move_time_averages_opponent,
    #     }
    # )

    # df = pd.DataFrame(
    #     {
    #         "MINIMAX_bayesian_opponent_modelling": move_time_averages_agent,
    #         "RANDOM": move_time_averages_opponent,
    #     }
    # )
    df = pd.DataFrame(
        {
            "MINIMAX_perfect_information": move_time_averages_agent,
            "RANDOM": move_time_averages_opponent,
        }
    )

    sns.violinplot(data=df)

    # plt.xticks(
    #     [0, 1], ["MINIMAX_perfect_information", "MINIMAX_bayesian_opponent_modelling"]
    # )
    # plt.xticks(
    #     [0, 1],
    #     ["MINIMAX_bayesian_opponent_modelling", "RANDOM"],
    # )
    plt.xticks(
        [0, 1],
        ["MINIMAX_perfect_information", "RANDOM"],
    )
    plt.ylabel("Average Move Time (s)")
    # plt.title("Distribution of Move Times ROMMA vs Random Agent")
    # plt.title(
    #     "Distribution of Move Times \n"
    #     "MINIMAX_perfect_information vs MINIMAX_bayesian_opponent_modelling"
    # )
    plt.title(
        "Distribution of Move Times \n" "MINIMAX_perfect_information vs Random Agent"
    )
    plt.savefig("MINIMAX_perfect_information and Random Agent move time average")
    plt.show()


def visualize_entropy():
    
    return


if __name__ == "__main__":
    main()
