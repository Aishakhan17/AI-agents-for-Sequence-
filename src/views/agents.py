from enum import Enum, auto
from ai_agents.random_agent import RandomAgent
from ai_agents.minimax import MinimaxAgent
from ai_agents.mcts import MCTSAgent
from ai_agents.static_evaluator import StaticEvaluatorAgent
from ai_agents.minimax_mcts_hybrid import MinimaxMCTSHybridAgent


class Agents(Enum):
    USER = auto()
    MINIMAX = auto()
    MCTS = auto()
    MINIMAX_MCTS_HYBRID = auto()
    STATIC_EVALUATOR = auto()
    RANDOM = auto()


def get_controller_pair(name: str = "user_vs_random"):
    # load all possible presets in a dictionary
    presets = {
        "user_vs_random": [Agents.USER, Agents.RANDOM],
        "random_vs_random": [Agents.RANDOM, Agents.RANDOM],
        "user_vs_minimax": [Agents.USER, Agents.MINIMAX],
        "user_vs_mcts": [Agents.USER, Agents.MCTS],
        "user_vs_minimax_mcts_hybrid": [Agents.USER, Agents.MINIMAX_MCTS_HYBRID],
        "minimax_vs_minimax": [Agents.MINIMAX, Agents.MINIMAX],
        "minimax_vs_mcts": [Agents.MINIMAX, Agents.MCTS],
        "minimax_vs_minimax_mcts_hybrid": [Agents.MINIMAX, Agents.MINIMAX_MCTS_HYBRID],
        "minimax_vs_random_agent": [Agents.MINIMAX, Agents.RANDOM],
        "mcts_vs_minimax_mcts_hybrid": [Agents.MCTS, Agents.MINIMAX_MCTS_HYBRID],
        "mcts_vs_random_agent": [Agents.MCTS, Agents.RANDOM],
        "minimax_mcts_hybrid_vs_random_agent": [
            Agents.MINIMAX_MCTS_HYBRID,
            Agents.RANDOM,
        ],
        "static_evaluator_vs_random_agent": [Agents.STATIC_EVALUATOR, Agents.RANDOM],
    }
    return presets.get(name)


def get_agent_classes():
    AGENT_CLASSES = {
        Agents.RANDOM: RandomAgent,
        Agents.MINIMAX: MinimaxAgent,
        Agents.MCTS: MCTSAgent,
        Agents.MINIMAX_MCTS_HYBRID: MinimaxMCTSHybridAgent,
        Agents.STATIC_EVALUATOR: StaticEvaluatorAgent,
    }
    return AGENT_CLASSES
