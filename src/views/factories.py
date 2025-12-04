from views.agents import Agents, get_agent_classes
from backend.player import player
import sys

# set preset name for the desirec simulation. For more preset options, refer to agents.py


def create_players(controller_pair, modes):
    gui = True
    # gui = False
    players = controller_pair
    agent_instances = {}
    instantiated_players = []
    print("modes from create players", modes, players)

    for i in range(len(players)):
        print(i, players[i])
        mode = None
        _player = players[i]
        if _player == Agents.USER:
            generate_player = player("USER", i + 1)
            instantiated_players.append(generate_player)
        elif _player != Agents.USER:
            if _player == Agents.MINIMAX:
                if not gui:
                    index = i + 1
                    if modes:
                        mode = modes[index]
                else:
                    if modes:
                        for key in modes.keys():
                            mode = modes[key]

            agent = instantiate_agents(_player, mode)
            if agent not in agent_instances:
                agent_instances[agent.name] = agent
            generate_player = player(agent.name, i + 1)
            instantiated_players.append(generate_player)
            print("agent_instances", agent_instances)

    player_1 = instantiated_players[0]
    player_2 = instantiated_players[-1]
    print("player_1 from factories", player_1.name, player_2.name)
    return (
        player_1,
        player_2,
        agent_instances,
    )


def instantiate_agents(_player, mode=None):
    agent_classes = get_agent_classes()
    if mode is not None:
        agent_instance = agent_classes[_player](name=_player.name, mode=mode)
        print("agent_instance with mode", agent_instance.name)
    else:
        agent_instance = agent_classes[_player](name=_player.name)
        print("agent_instance", agent_instance)
    return agent_instance
