import numpy as np
from ai_agents.base_agent import BaseAgent


class StaticEvaluatorAgent(BaseAgent):
    def __init__(self, name):
        super().__init__(name)
        # assign weights to player and opponent These weights work for BAyesian
        self.player_weights = {0: 0, 1: 60, 2: 110, 3: 150, 4: 500, 5: 1000}
        self.opponent_weights = {
            0: 0,
            1: 50,
            2: 100,
            3: 300,
            4: 700,
            5: 1100,
        }  # double check these weights, difference looks too big
        # self.player_weights = {0: 0, 1: 50, 2: 100, 3: 150, 4: 500, 5: 1000}
        # self.opponent_weights = {0: 0, 1: 60, 2: 120, 3: 300, 4: 700, 5: 1100}
        self.win_length = 5
        self.constant = self.win_length - 1

    # main static evaluator function
    def select_move(self, board, player, opponent):
        score, player_seq_count, opponent_seq_count = self._static_evaluator(
            board=board,
            player=player,
            opponent=opponent,
        )
        return score

    def _static_evaluator(self, board, player, opponent):
        # print("evaluator running smoothly")
        # board = board.player_positions_on_board
        # print("board for static evaluatir", board)

        # initialize variables to traverse the board and calculate sequence count
        rows, columns = board.shape
        score = 0
        player_seq_count = 0
        opponent_seq_count = 0

        # set up direction variables
        directions = [
            (0, 1),  # horizontal
            (1, 0),  # vertical
            (1, 1),  # diagonal down right
            (-1, 1),  # diagonal up right
        ]

        # now traverse board and check for all possible combinations of 4 horizontally, vertically, and diagonally

        for dr, dc in directions:
            start_positions = self._valid_start_positions(rows, columns, dr, dc)
            # print("start_positions", start_positions)
            for r, c in start_positions:
                segment = [
                    board[r + dr * i, c + dc * i] for i in range(self.win_length)
                ]
                player_segment_copy = np.array(segment, copy=True)
                opponent_segment_copy = np.array(segment, copy=True)
                player_count = np.count_nonzero(player_segment_copy == player)
                if player_count > 0:
                    if player_segment_copy[0] == -1:
                        player_segment_copy[0] = player
                    if player_segment_copy[-1] == -1:
                        player_segment_copy[-1] = player
                    player_count = np.count_nonzero(player_segment_copy == player)
                opponent_count = np.count_nonzero(opponent_segment_copy == opponent)
                if opponent_count > 0:
                    if opponent_segment_copy[0] == -1:
                        opponent_segment_copy[0] = opponent
                    if opponent_segment_copy[-1] == -1:
                        opponent_segment_copy[-1] = opponent
                    opponent_count = np.count_nonzero(opponent_segment_copy == opponent)
                empty_count = np.count_nonzero(segment == 0)

                # player scoring
                if player_count > 0 and opponent_count == 0:
                    base_score = self.player_weights[player_count]
                    # if player_count == self.win_length - 1 and empty_count == 1:
                    #     base_score *= 5
                    if player_segment_copy[0] == 0 and player_segment_copy[-1] == 0:
                        base_score *= 2
                    score += base_score
                    player_seq_count += 1

                # opponent scoring
                if opponent_count > 0 and player_count == 0:
                    base_score = self.opponent_weights[opponent_count]
                    # if opponent_count == self.win_length - 1 and empty_count == 1:
                    #     base_score *= 5
                    if opponent_segment_copy[0] == 0 and opponent_segment_copy[-1] == 0:
                        base_score *= 2
                    score -= base_score
                    opponent_seq_count += 1
        return score, player_seq_count, opponent_seq_count

    def _valid_start_positions(self, rows, colums, dr, dc):
        """
        Generate valid start positions for each direction. Returns an array of positions
        """
        positions = []

        for r in range(rows):
            for c in range(colums):
                end_r = r + dr * (self.constant)
                end_c = c + dc * (self.constant)
                if 0 <= end_r < rows and 0 <= end_c < colums:
                    positions.append((r, c))
        return positions

