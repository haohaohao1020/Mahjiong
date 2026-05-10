import random
from player import Player
from tile import Tile, TileSuit

class AIPlayer(Player):
    def __init__(self, index, name):
        super().__init__(index, name)
        self.is_ai = True
    
    def auto_ding_que(self):
        wan_count = self.get_suit_count(TileSuit.WAN)
        tiao_count = self.get_suit_count(TileSuit.TIAO)
        tong_count = self.get_suit_count(TileSuit.TONG)
        
        min_count = min(wan_count, tiao_count, tong_count)
        if min_count == wan_count:
            self.set_ding_que(TileSuit.WAN)
        elif min_count == tiao_count:
            self.set_ding_que(TileSuit.TIAO)
        else:
            self.set_ding_que(TileSuit.TONG)
    
    def choose_discard(self, from_peng=False):
        tiles = self.hand.tiles[:]
        
        if self.has_ding_que_tile():
            que_tiles = [t for t in tiles if t.suit == self.ding_que]
            if que_tiles:
                return random.choice(que_tiles)
        
        if self.just_drawn:
            just_drawn = self.just_drawn
            remaining_tiles = [t for t in tiles if t != just_drawn]
            if remaining_tiles:
                tiles = remaining_tiles
        
        tile_scores = {}
        for tile in tiles:
            score = self.evaluate_tile(tile, tiles)
            tile_scores[tile] = score
        
        if not tile_scores:
            return random.choice(self.hand.tiles)
        
        min_score = min(tile_scores.values())
        candidates = [t for t, s in tile_scores.items() if s == min_score]
        
        return random.choice(candidates)
    
    def evaluate_tile(self, tile, all_tiles):
        score = 0
        
        same_count = sum(1 for t in all_tiles if t == tile)
        if same_count >= 3:
            score -= 10
        elif same_count == 2:
            score -= 5
        
        shang_count = sum(1 for t in all_tiles 
                         if t.suit == tile.suit and abs(t.value - tile.value) == 1)
        score -= shang_count * 2
        
        jian_count = sum(1 for t in all_tiles 
                        if t.suit == tile.suit and abs(t.value - tile.value) == 2)
        score -= jian_count
        
        if tile.suit == self.ding_que:
            score += 100
        
        return score
