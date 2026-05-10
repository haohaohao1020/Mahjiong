from tile import Tile

class Hand:
    def __init__(self):
        self.tiles = []
    
    def add_tile(self, tile):
        if tile:
            self.tiles.append(tile)
    
    def remove_tile(self, tile):
        if tile in self.tiles:
            self.tiles.remove(tile)
    
    def count_tile(self, tile):
        return sum(1 for t in self.tiles if t == tile)
    
    def sort(self):
        self.tiles.sort()
    
    def get_tiles(self):
        return self.tiles[:]
    
    def __len__(self):
        return len(self.tiles)
    
    def get_tile_at_pos(self, pos, hand_area):
        if not hand_area:
            return None
        
        x, y, tile_width, tile_height, gap = hand_area
        tile_count = len(self.tiles)
        total_width = tile_count * tile_width + (tile_count - 1) * gap
        start_x = x - total_width // 2
        
        mx, my = pos
        
        if not (y - tile_height <= my <= y + 20):
            return None
        
        for i in range(tile_count):
            tile_x = start_x + i * (tile_width + gap)
            if tile_x <= mx <= tile_x + tile_width:
                return i
        
        return None
