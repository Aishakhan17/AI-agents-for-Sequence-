class BaseAgent:
    def __init__(self, name):
        """Base Agent that all the other agents will inherit from"""
        self.name = name
        # print("base_agent", self.name)

    def select_move(self, player, opponent, board):
        """Function that returns a tuple (x,y,card) representing the proposed move using board state and player"""
        raise NotImplementedError
