import random
from ai_agents.base_agent import BaseAgent
from backend.board_utils import (
    is_valid_move,
    get_opponent_positions_on_board,
    get_empty_positions_on_board,
)


class RandomAgent(BaseAgent):
    def __init__(self, name):
        super().__init__(name)

    def select_move(self, player, opponent, board):
        # print("randomagentcard", player.cards)
        cards = player.cards
        # print("random agent cards", cards, player.used_cards)
        jacks = ["JS", "JC", "JD", "JH"]
        valid_moves = []

        for card in cards:
            if card not in jacks:
                card_positions = board.card_position_map[card]
                for pos in card_positions:
                    x, y = pos
                    valid_move, number_to_fill = is_valid_move(
                        x=x,
                        y=y,
                        player=player,
                        card=card,
                        player_positions_on_board=board.player_positions_on_board,
                    )

                    if valid_move:
                        valid_moves.append((x, y, number_to_fill, card))
            else:
                # print("Jack Used Correctly")
                if card == "JS" or card == "JH":
                    number_to_fill = 0
                    opponent_positions = get_opponent_positions_on_board(
                        player_number=opponent.number,
                        player_positions_on_board=board.player_positions_on_board,
                    )
                    for opponent_position in opponent_positions:
                        x, y = opponent_position[0], opponent_position[1]
                        valid_moves.append((x, y, number_to_fill, card))
                elif card == "JC" or card == "JD":
                    number_to_fill = player.number
                    open_positions = get_empty_positions_on_board(
                        player_positions_on_board=board.player_positions_on_board
                    )
                    for open_position in open_positions:
                        x, y = open_position[0], open_position[1]
                        valid_moves.append((x, y, number_to_fill, card))
        if valid_moves:
            # print("valid_moves", valid_moves)
            x, y, number_to_fill, card = random.choice(valid_moves)
            # move = (x, y, card, number_to_fill)
            # print("moveq", move)
            return x, y, number_to_fill, card
