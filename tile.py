class TileSuit:
    WAN = "wan"
    TIAO = "tiao"
    TONG = "tong"

class Tile:
    def __init__(self, suit, value):
        self.suit = suit
        self.value = value
    
    def __eq__(self, other):
        if not isinstance(other, Tile):
            return False
        return self.suit == other.suit and self.value == other.value
    
    def __hash__(self):
        return hash((self.suit, self.value))
    
    def __lt__(self, other):
        suit_order = {TileSuit.WAN: 0, TileSuit.TIAO: 1, TileSuit.TONG: 2}
        if suit_order[self.suit] != suit_order[other.suit]:
            return suit_order[self.suit] < suit_order[other.suit]
        return self.value < other.value
    
    def __repr__(self):
        suit_name = {TileSuit.WAN: "万", TileSuit.TIAO: "条", TileSuit.TONG: "筒"}
        return f"{self.value}{suit_name[self.suit]}"
    
    def get_display_value(self):
        return f"{self.value}"
    
    def get_display_suit(self):
        suit_name = {TileSuit.WAN: "万", TileSuit.TIAO: "条", TileSuit.TONG: "筒"}
        return suit_name[self.suit]
    
    def copy(self):
        return Tile(self.suit, self.value)
