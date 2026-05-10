from hand import Hand
from tile import TileSuit

class Player:
    def __init__(self, index, name):
        self.index = index
        self.name = name
        self.is_ai = False
        self.reset()
    
    def reset(self):
        self.hand = Hand()
        self.pengs = []
        self.ming_gangs = []
        self.an_gangs = []
        self.discards = []
        self.ding_que = None
        self.ding_que_selected = False
        self.score = 0
        self.gang_score = 0
        self.has_won = False
        self.can_discard = False
        self.just_drawn = None
        self.gang_just_happened = False
        self.fan_info = None
    
    def set_ding_que(self, suit):
        self.ding_que = suit
        self.ding_que_selected = True
    
    def has_ding_que_tile(self):
        if not self.ding_que:
            return False
        return any(t.suit == self.ding_que for t in self.hand.tiles)
    
    def get_suit_count(self, suit):
        return sum(1 for t in self.hand.tiles if t.suit == suit)
    
    def count_all_suits(self):
        suits = set()
        for t in self.hand.tiles:
            suits.add(t.suit)
        for t in self.pengs:
            suits.add(t.suit)
        for t in self.ming_gangs:
            suits.add(t.suit)
        for t in self.an_gangs:
            suits.add(t.suit)
        return len(suits)
    
    def check_que_men(self):
        if not self.ding_que:
            return False
        if self.has_ding_que_tile():
            return False
        suit_count = self.count_all_suits()
        return suit_count <= 2
