from views.agents import Agents


def get_preset_name():
    preset_names = [
        "minimax_vs_random_agent",
        "minimax_vs_minimax",
        "minimax_vs_mcts",
    ]
    preset_number = int(
        input(
            f"Pick game preset. \n This game has the following preset options at the moment \n 1. {preset_names[0]} \n 2. {preset_names[1]} \n 3. {preset_names[2]}. To pick yours, enter 1, 2 or 3 \n"
        )
    )
    preset_name = preset_names[preset_number - 1]
    return preset_name


def check_if_minimax_agent_selected(controller_pair):
    count = 0
    for agent in controller_pair:
        print("agent", agent)
        if agent == Agents.MINIMAX:
            print("Minimax agent found")
            count += 1
    print("count", count)
    return True, count


def get_minimax_agent_mode(number_of_minimax_agents):
    modes = [
        "perfect_information",
        "random_opponent_modelling",
        "bayesian_opponent_modelling",
    ]
    chosen_modes = {}

    if number_of_minimax_agents > 1:
        string = "agents"
    else:
        string = "agent"
    print(
        f"You have picked {number_of_minimax_agents} Minimax {string}. This game has 3 types of Minimax Agents. \n 1. {modes[0]}. 2. {modes[1]}. 3. {modes[2]}"
    )
    for i in range(number_of_minimax_agents):
        mode = int(input(f"Type 1, 2 or 3 to pick the mode for player {i+1} \n"))
        chosen_modes[i + 1] = modes[mode - 1]
    # print("chosen_modes", chosen_modes)
    return chosen_modes
