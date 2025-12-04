import random
import numpy as np
from ai_agents.ai_agents_helper_functions import (
    possible_opponent_hands,
    get_remaining_deck,
    calculate_belief_entropy,
    get_softmax_probabilities,
    sandbox_validate_moves,
    get_cards_in_win_length_range,
)


class BayesianBeliefModel:

    def __init__(self, deck, sample_size, board, card_position_map, opponent):
        self.deck = deck
        self.sample_size = sample_size
        self.card_position_map = card_position_map
        self.player_positions_on_board = board
        self.opponent = opponent
        self.all_possible_hands = self.get_possible_hands()
        # print("self.all_possible_hands", self.all_possible_hands)
        self.belief = self._initialize_uniform_prior()
        self.entropy_record = []

    def get_possible_hands(self):
        all_possible_hands = [
            possible_opponent_hands(
                self.sample_size,
                deck=self.deck,
                card_position_map=self.card_position_map,
                player_positions_on_board=self.player_positions_on_board,
                opponent=self.opponent,
            )
            for _ in range(self.sample_size)
        ]
        return all_possible_hands

    def _initialize_uniform_prior(self):
        print("initiating priors")
        belief = {}
        total = len(self.all_possible_hands)
        for hand in self.all_possible_hands:
            belief[tuple(hand)] = 1 / total
        # print("initial belief", belief)
        return belief

    def position_likelihood(
        self,
        observed_card,
        observed_card_pos,
        board,
        player,
        opponent,
        evaluator,
    ):
        default_penalty_score = -1000

        if observed_card_pos is not None:
            x, y = observed_card_pos
            is_valid, number_to_fill = sandbox_validate_moves(
                board=board, x=x, y=y, player=player, card=observed_card
            )
            if is_valid:
                board[x][y] = number_to_fill
                score = evaluator.select_move(board, player, opponent)
            else:
                score = default_penalty_score
        # print("score", score)
        return score

    def update_belief(
        self, deck, observed_card, observed_card_pos, board, player, evaluator
    ):
        new_belief = {}
        cards_in_observed_card_win_length_range = get_cards_in_win_length_range(
            board=board.board,
            player_positions_on_board=board.player_positions_on_board,
            observed_card_pos=observed_card_pos,
        )
        opponent = 3 - player

        # Work with a single board copy in-place
        snapshot = board.player_positions_on_board
        board_copy = board.player_positions_on_board
        undo_moves = []  # track modifications to revert later

        if observed_card_pos is not None:
            obs_x, obs_y = observed_card_pos
            prev_val = board_copy[obs_x][obs_y]
            if observed_card == "JS" or observed_card == "JH":
                board_copy[obs_x][obs_y] = opponent
                undo_moves.append((obs_x, obs_y, prev_val))
            else:
                board_copy[obs_x][obs_y] = 0
                undo_moves.append((obs_x, obs_y, prev_val))

        for hand, prior_prob in self.belief.items():
            assert 0 <= prior_prob <= 1
            hand_list = list(hand)
            remaining_deck = get_remaining_deck(deck=deck, sample_hand=hand_list)

            if not remaining_deck:
                continue

            hand_likelihood_scores = []
            cards_considered_count = 0
            cards_considered = []

            # reuse board_copy
            for possible_card, possible_pos in cards_in_observed_card_win_length_range:
                if possible_card not in hand_list:
                    continue

                # Apply move 
                x, y = possible_pos
                prev_val = board_copy[x][y]
                is_valid, number_to_fill = sandbox_validate_moves(
                    board=board_copy, x=x, y=y, player=player, card=possible_card
                )
                if is_valid:
                    board_copy[x][y] = number_to_fill
                    score = evaluator.select_move(board_copy, player, opponent)
                    board_copy[x][y] = prev_val  # undo
                else:
                    score = -1000

                hand_likelihood_scores.append(score)
                cards_considered_count += 1
                cards_considered.append(possible_card)

            if cards_considered_count == 0:
                continue

            hand_likelihood_softmax_scores = get_softmax_probabilities(
                hand_likelihood_scores
            )
            average_likelihood = (
                sum(hand_likelihood_softmax_scores) / cards_considered_count
            )

            if observed_card in hand_list:
                hand_list.remove(observed_card)

                # Expansion step,prune - only keep top M draws
                scored_draws = []
                for possible_draw in remaining_deck:
                    new_hand = tuple(sorted(hand_list + [possible_draw]))
                    posterior = (
                        prior_prob * average_likelihood * (1 / len(remaining_deck))
                    )
                    scored_draws.append((new_hand, posterior))

                # Keep only top-M draws per hand
                M = 20
                for new_hand, posterior in sorted(
                    scored_draws, key=lambda x: x[1], reverse=True
                )[:M]:
                    new_belief[new_hand] = new_belief.get(new_hand, 0) + posterior

        # Undo the observation move on snapshot
        for x, y, prev_val in undo_moves:
            board_copy[x][y] = prev_val
        if not np.array_equal(board_copy, snapshot):
            print("snapshot \n", snapshot, "\n", "board_copy \n", board_copy)
        # print(np.array_equal(board_copy, snapshot))
        assert np.array_equal(board_copy, snapshot), "Undo mismatch!"
        
        # Final pruning (global top-K)
        top_k_belief_hands = 5000
        if len(new_belief) > top_k_belief_hands:
            sorted_belief = sorted(
                new_belief.items(), key=lambda x: x[1], reverse=True
            )[:top_k_belief_hands]
            new_belief = dict(sorted_belief)

        # Normalize
        total_prob = sum(new_belief.values())
        if total_prob < 1e-12:
            print(
                "Warning: No consistent hand found with observed action. Resetting belief."
            )
            self.all_possible_hands = self.get_possible_hands()
            self.belief = self._initialize_uniform_prior()
        else:
            for hand in new_belief:
                new_belief[hand] /= total_prob

            diff = 1.0 - sum(new_belief.values())
            if abs(diff) > 1e-12:
                adjust = diff / len(new_belief)
                for hand in new_belief:
                    new_belief[hand] += adjust
            self.belief = new_belief
            if abs(sum(self.belief.values()) - 1.0) >= 1e-6:
                print(
                    "abs(sum(self.belief.values()) - 1.0)",
                    abs(sum(self.belief.values()) - 1.0),
                )
            assert abs(sum(self.belief.values()) - 1.0) < 1e-6

        self.entropy = calculate_belief_entropy(belief=self.belief)
        self.entropy_record.append(self.entropy)

    def most_probable_hands(self, top_n=5):
        # top_with_prob = sorted(self.belief.items(), key=lambda x:x[1], reverse=True)[:top_n]
        hands, probs = zip(*self.belief.items())
        top = random.choices(hands, weights=probs, k=top_n)
        # top = [hand for hand, _ in sorted(self.belief.items(), key=lambda x: x[1], reverse=True)][:top_n]
        # print("top", top)
        return top
