class player:
    def __init__(self, name, player_number):
        self.name = name
        self.number = int(player_number)
        self.score = 0
        self.cards = []
        self.used_cards = []
        self.dead_cards = []

    def add_card(self, card):
        self.cards.append(card)

    def remove_card(self, card, x, y):
        if card in self.cards:
            self.cards.remove(card)
            self.save_used_card(card, x, y)

    def save_used_card(self, card, x, y):
        self.used_cards.append([card, (x, y)])
        # print("self.used_cards", self.used_cards)

    def has_wild_card(self):
        return "JC" in self.cards or "JD" in self.cards

    def get_wild_card(self):
        return "JC" if "JC" in self.cards else "JD"

    def has_remove_card(self):
        # print("checking remove card for player")
        return "JH" in self.cards or "JS" in self.cards

    def get_remove_card(self):
        return "JH" if "JH" in self.cards else "JS"

    def remove_dead_card(self, dead_card, x, y):
        # print("remove dead card function from player working", dead_card)
        if dead_card in self.cards:
            self.cards.remove(dead_card)
            self.dead_cards.append(dead_card)
            assert len(self.dead_cards) != 0
            # print("self.dead_cards", self.dead_cards)
