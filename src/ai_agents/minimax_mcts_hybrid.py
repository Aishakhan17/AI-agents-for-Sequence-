from ai_agents.base_agent import BaseAgent

class MinimaxMCTSHybridAgent(BaseAgent):
    def select_move(self, board, player):
        return 