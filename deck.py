import random
from tile import Tile, TileSuit

class Deck:
    def __init__(self):
        self.tiles = []
        self.reset()
    
    def reset(self):
        self.tiles = []
        for suit in [TileSuit.WAN, TileSuit.TIAO, TileSuit.TONG]:
            for value in range(1, 10):
                for _ in range(4):
                    self.tiles.append(Tile(suit, value))
        random.shuffle(self.tiles)
    
    def draw(self):
        if self.tiles:
            return self.tiles.pop()
        return None
    
    def remaining(self):
        return len(self.tiles)
    
    def draw_count(self, count):
        tiles = []
        for _ in range(count):
            if self.tiles:
                tiles.append(self.tiles.pop())
            else:
                break
        return tiles
