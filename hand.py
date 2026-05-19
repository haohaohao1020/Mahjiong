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
