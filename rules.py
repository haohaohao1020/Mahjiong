from tile import Tile, TileSuit

class Rules:
    def __init__(self, game):
        self.game = game
    
    def can_discard(self, player, tile):
        if player.has_ding_que_tile() and tile.suit != player.ding_que:
            return False
        return True
    
    def check_peng(self, player, tile):
        if player.has_won:
            return False
        count = player.hand.count_tile(tile)
        return count >= 2
    
    def check_gang(self, player, tile, is_ming=True):
        if player.has_won:
            return False
        if is_ming:
            count = player.hand.count_tile(tile)
            return count >= 3
        else:
            count = player.hand.count_tile(tile)
            return count == 4
    
    def check_gang_after_peng(self, player):
        for peng_tile in player.pengs:
            count = player.hand.count_tile(peng_tile)
            if count >= 1:
                return True
        return False
    
    def check_hu(self, player, winning_tile, is_zimo=True, is_gangshanghua=False):
        if not player.check_que_men():
            return False
        
        all_tiles = player.hand.tiles[:]
        for t in player.pengs:
            all_tiles.extend([t, t, t])
        for t in player.ming_gangs:
            all_tiles.extend([t, t, t, t])
        for t in player.an_gangs:
            all_tiles.extend([t, t, t, t])
        
        tile_count = {}
        for t in all_tiles:
            key = (t.suit, t.value)
            tile_count[key] = tile_count.get(key, 0) + 1
        
        if self.check_xiaoqidui(tile_count, len(all_tiles)):
            return True
        
        return self.check_standard_hu(tile_count)
    
    def check_xiaoqidui(self, tile_count, total_tiles):
        if total_tiles != 14:
            return False
        
        pair_count = 0
        for count in tile_count.values():
            if count % 2 != 0:
                return False
            pair_count += count // 2
        
        return pair_count == 7
    
    def check_standard_hu(self, tile_count):
        keys = sorted(tile_count.keys())
        
        for key in keys:
            if tile_count[key] >= 2:
                tile_count[key] -= 2
                if self.check_mianzi(tile_count, keys):
                    tile_count[key] += 2
                    return True
                tile_count[key] += 2
        
        return False
    
    def check_mianzi(self, tile_count, keys):
        for key in keys:
            count = tile_count[key]
            if count == 0:
                continue
            
            if count >= 3:
                tile_count[key] -= 3
                if self.check_mianzi(tile_count, keys):
                    tile_count[key] += 3
                    return True
                tile_count[key] += 3
            
            suit, val = key
            if val + 1 <= 9 and val + 2 <= 9:
                key1 = (suit, val + 1)
                key2 = (suit, val + 2)
                if tile_count.get(key1, 0) > 0 and tile_count.get(key2, 0) > 0:
                    tile_count[key] -= 1
                    tile_count[key1] -= 1
                    tile_count[key2] -= 1
                    if self.check_mianzi(tile_count, keys):
                        tile_count[key] += 1
                        tile_count[key1] += 1
                        tile_count[key2] += 1
                        return True
                    tile_count[key] += 1
                    tile_count[key1] += 1
                    tile_count[key2] += 1
        
        return all(c == 0 for c in tile_count.values())
    
    def calculate_fan(self, player, winning_tile, is_zimo, is_gangshanghua, is_gangshangpao, is_qianggang):
        fan_info = {
            "fans": [],
            "total_fan": 0,
            "base_score": 1
        }
        
        all_tiles = player.hand.tiles[:]
        for t in player.pengs:
            all_tiles.extend([t, t, t])
        for t in player.ming_gangs:
            all_tiles.extend([t, t, t, t])
        for t in player.an_gangs:
            all_tiles.extend([t, t, t, t])
        
        tile_count = {}
        for t in all_tiles:
            key = (t.suit, t.value)
            tile_count[key] = tile_count.get(key, 0) + 1
        
        is_xiaoqidui = self.check_xiaoqidui(tile_count, len(all_tiles))
        
        suits = set()
        for key in tile_count.keys():
            suits.add(key[0])
        is_qingyise = len(suits) == 1
        
        is_duiduihu = False
        if not is_xiaoqidui:
            is_duiduihu = True
            for key, count in tile_count.items():
                if count == 1 or count == 4:
                    shunzi_possible = False
                    suit, val = key
                    for offset in [-2, -1, 0]:
                        v1, v2, v3 = val + offset, val + offset + 1, val + offset + 2
                        if 1 <= v1 <= 9 and 1 <= v2 <= 9 and 1 <= v3 <= 9:
                            k1 = (suit, v1)
                            k2 = (suit, v2)
                            k3 = (suit, v3)
                            if tile_count.get(k1, 0) > 0 and tile_count.get(k2, 0) > 0 and tile_count.get(k3, 0) > 0:
                                shunzi_possible = True
                                break
                    if shunzi_possible and count not in [3]:
                        is_duiduihu = False
                        break
        
        is_longqidui = False
        if is_xiaoqidui:
            for count in tile_count.values():
                if count >= 4:
                    is_longqidui = True
                    break
        
        fan_info["fans"].append(("平胡", 1))
        
        if is_duiduihu:
            fan_info["fans"].append(("对对胡", 2))
        
        if is_qingyise:
            fan_info["fans"].append(("清一色", 4))
        
        if is_xiaoqidui:
            fan_info["fans"].append(("小七对", 2))
        
        if is_longqidui:
            fan_info["fans"].append(("龙七对", 4))
        
        if is_gangshanghua:
            fan_info["fans"].append(("杠上花", 2))
        
        if is_gangshangpao:
            fan_info["fans"].append(("杠上炮", 2))
        
        if is_qianggang:
            fan_info["fans"].append(("抢杠胡", 2))
        
        if is_zimo:
            fan_info["fans"].append(("自摸", 1))
        
        an_gang_count = len(player.an_gangs)
        for _ in range(an_gang_count):
            fan_info["fans"].append(("暗杠", 2))
        
        total_fan = sum(f for _, f in fan_info["fans"])
        fan_info["total_fan"] = total_fan
        
        return fan_info
    
    def settle_gang(self, player, is_ming):
        gang_score = 2 if is_ming else 4
        
        for other in self.game.players:
            if other != player and not other.has_won:
                other.gang_score -= gang_score
                player.gang_score += gang_score
    
    def settle_hu(self, player, fan_info, is_zimo, dianpao_player=None):
        total_fan = fan_info["total_fan"]
        score = total_fan
        
        if is_zimo:
            for other in self.game.players:
                if other != player:
                    other.score -= score
                    player.score += score
        else:
            if dianpao_player:
                dianpao_player.score -= score
                player.score += score
