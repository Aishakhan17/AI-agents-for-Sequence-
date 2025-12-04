from abc import ABC, abstractmethod


class ModellingStrategy(ABC):
    def __init__(self, minimax_engine):
        self.minimax_engine = minimax_engine
        # self.deck = deck

    @abstractmethod
    def select_best_move():
        pass
