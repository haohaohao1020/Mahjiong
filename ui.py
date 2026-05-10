import pygame
from tile import Tile, TileSuit

class UI:
    def __init__(self, screen):
        self.screen = screen
        self.width = 1200
        self.height = 800
        
        self.tile_width = 50
        self.tile_height = 70
        self.tile_gap = 5
        
        self.colors = {
            'table': (34, 100, 34),
            'tile_bg': (245, 245, 220),
            'tile_border': (139, 69, 19),
            'tile_back': (0, 100, 0),
            'red': (220, 20, 60),
            'blue': (0, 0, 139),
            'green': (0, 100, 0),
            'black': (0, 0, 0),
            'white': (255, 255, 255),
            'gold': (255, 215, 0),
            'button': (70, 130, 180),
            'button_hover': (100, 149, 237),
            'highlight': (255, 255, 150)
        }
        
        try:
            self.font_large = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 48)
            self.font_medium = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 32)
            self.font_small = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 20)
            self.font_tile = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 24)
        except:
            self.font_large = pygame.font.SysFont("simhei", 48)
            self.font_medium = pygame.font.SysFont("simhei", 32)
            self.font_small = pygame.font.SysFont("simhei", 20)
            self.font_tile = pygame.font.SysFont("simhei", 24)
        
        self.start_button = pygame.Rect(self.width//2 - 100, self.height//2, 200, 60)
        self.restart_button = pygame.Rect(self.width//2 - 100, self.height - 100, 200, 60)
        
        self.dingque_wan = pygame.Rect(200, 500, 150, 80)
        self.dingque_tiao = pygame.Rect(525, 500, 150, 80)
        self.dingque_tong = pygame.Rect(850, 500, 150, 80)
        
        self.action_buttons = []
        self.pass_button = None
    
    def get_player_hand_area(self):
        return (self.width//2, self.height - 100, self.tile_width, self.tile_height, self.tile_gap)
    
    def draw_table(self):
        self.screen.fill(self.colors['table'])
        pygame.draw.rect(self.screen, (50, 120, 50), (50, 50, self.width-100, self.height-100), 5)
        pygame.draw.rect(self.screen, (20, 80, 20), (80, 80, self.width-160, self.height-160), 3)
    
    def draw_tile(self, x, y, tile, face_up=True, highlight=False):
        if highlight:
            pygame.draw.rect(self.screen, self.colors['highlight'], 
                           (x-3, y-3, self.tile_width+6, self.tile_height+6), border_radius=5)
        
        if face_up:
            pygame.draw.rect(self.screen, self.colors['tile_bg'], 
                           (x, y, self.tile_width, self.tile_height), border_radius=8)
            pygame.draw.rect(self.screen, self.colors['tile_border'], 
                           (x, y, self.tile_width, self.tile_height), 2, border_radius=8)
            
            if tile.suit == TileSuit.WAN:
                color = self.colors['red']
                suit_text = "万"
            elif tile.suit == TileSuit.TIAO:
                color = self.colors['green']
                suit_text = "条"
            else:
                color = self.colors['blue']
                suit_text = "筒"
            
            value_text = tile.get_display_value()
            value_surf = self.font_tile.render(value_text, True, color)
            value_rect = value_surf.get_rect(center=(x + self.tile_width//2, y + 20))
            self.screen.blit(value_surf, value_rect)
            
            suit_surf = self.font_tile.render(suit_text, True, color)
            suit_rect = suit_surf.get_rect(center=(x + self.tile_width//2, y + 48))
            self.screen.blit(suit_surf, suit_rect)
        else:
            pygame.draw.rect(self.screen, self.colors['tile_back'], 
                           (x, y, self.tile_width, self.tile_height), border_radius=8)
            pygame.draw.rect(self.screen, (0, 150, 0), 
                           (x + 5, y + 5, self.tile_width - 10, self.tile_height - 10), 2, border_radius=5)
    
    def draw_tile_small(self, x, y, tile, face_up=True):
        small_width = int(self.tile_width * 0.8)
        small_height = int(self.tile_height * 0.8)
        
        if face_up:
            pygame.draw.rect(self.screen, self.colors['tile_bg'], 
                           (x, y, small_width, small_height), border_radius=5)
            pygame.draw.rect(self.screen, self.colors['tile_border'], 
                           (x, y, small_width, small_height), 2, border_radius=5)
            
            if tile.suit == TileSuit.WAN:
                color = self.colors['red']
            elif tile.suit == TileSuit.TIAO:
                color = self.colors['green']
            else:
                color = self.colors['blue']
            
            font_small = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 16) if pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 16) else pygame.font.SysFont("simhei", 16)
            
            try:
                font = pygame.font.Font("C:/Windows/Fonts/msyh.ttc", 16)
            except:
                font = pygame.font.SysFont("simhei", 16)
            
            text = f"{tile.get_display_value()}{tile.get_display_suit()}"
            text_surf = font.render(text, True, color)
            text_rect = text_surf.get_rect(center=(x + small_width//2, y + small_height//2))
            self.screen.blit(text_surf, text_rect)
        else:
            pygame.draw.rect(self.screen, self.colors['tile_back'], 
                           (x, y, small_width, small_height), border_radius=5)
    
    def draw_player_hand(self, player, position=0):
        if position == 0:
            tiles = player.hand.tiles
            tile_count = len(tiles)
            total_width = tile_count * self.tile_width + (tile_count - 1) * self.tile_gap
            start_x = self.width//2 - total_width//2
            y = self.height - 100
            
            for i, tile in enumerate(tiles):
                x = start_x + i * (self.tile_width + self.tile_gap)
                is_que = player.ding_que and tile.suit == player.ding_que
                self.draw_tile(x, y, tile, face_up=True, highlight=is_que)
    
    def draw_ai_hands(self, players):
        for i in range(1, 4):
            player = players[i]
            tile_count = len(player.hand.tiles)
            
            if i == 1:
                start_x = self.width - 80
                start_y = self.height//2 - 100
                for j in range(tile_count):
                    x = start_x
                    y = start_y + j * 25
                    pygame.draw.rect(self.screen, self.colors['tile_back'],
                                   (x, y, 30, 50), border_radius=3)
            
            elif i == 2:
                total_width = tile_count * 35
                start_x = self.width//2 - total_width//2
                for j in range(tile_count):
                    x = start_x + j * 35
                    pygame.draw.rect(self.screen, self.colors['tile_back'],
                                   (x, 20, 30, 50), border_radius=3)
            
            elif i == 3:
                start_x = 50
                start_y = self.height//2 - 100
                for j in range(tile_count):
                    x = start_x
                    y = start_y + j * 25
                    pygame.draw.rect(self.screen, self.colors['tile_back'],
                                   (x, y, 30, 50), border_radius=3)
    
    def draw_discards(self, players):
        for i, player in enumerate(players):
            discards = player.discards[-8:]
            
            if i == 0:
                start_x = self.width//2 - 200
                y = self.height - 200
                for j, tile in enumerate(discards):
                    x = start_x + j * 40
                    self.draw_tile_small(x, y, tile)
            
            elif i == 1:
                start_y = self.height//2 - 80
                x = self.width - 150
                for j, tile in enumerate(discards):
                    y = start_y + j * 35
                    self.draw_tile_small(x, y, tile)
            
            elif i == 2:
                start_x = self.width//2 - 200
                y = 100
                for j, tile in enumerate(discards):
                    x = start_x + j * 40
                    self.draw_tile_small(x, y, tile)
            
            elif i == 3:
                start_y = self.height//2 - 80
                x = 100
                for j, tile in enumerate(discards):
                    y = start_y + j * 35
                    self.draw_tile_small(x, y, tile)
    
    def draw_melds(self, players):
        positions = [
            (self.width//2 - 200, self.height - 280),
            (self.width - 250, self.height//2 - 200),
            (self.width//2 - 200, 180),
            (150, self.height//2 - 200)
        ]
        
        for i, player in enumerate(players):
            x, y = positions[i]
            offset_x = 0
            
            for tile in player.pengs:
                for _ in range(3):
                    self.draw_tile_small(x + offset_x, y, tile)
                    offset_x += 35
                offset_x += 10
            
            for tile in player.ming_gangs:
                for _ in range(4):
                    self.draw_tile_small(x + offset_x, y, tile)
                    offset_x += 35
                offset_x += 10
    
    def draw_player_info(self, players, current_turn):
        positions = [
            (self.width//2 - 100, self.height - 130),
            (self.width - 180, self.height//2 - 180),
            (self.width//2 - 100, 50),
            (50, self.height//2 - 180)
        ]
        
        for i, player in enumerate(players):
            x, y = positions[i]
            
            name_text = player.name
            if i == current_turn and not player.has_won:
                name_text += " ←"
            
            if player.has_won:
                name_text += " [胡]"
            
            name_surf = self.font_small.render(name_text, True, self.colors['white'])
            self.screen.blit(name_surf, (x, y))
            
            if player.ding_que_selected:
                que_name = {"wan": "缺万", "tiao": "缺条", "tong": "缺筒"}
                que_text = que_name.get(player.ding_que, "")
                que_surf = self.font_small.render(que_text, True, self.colors['gold'])
                self.screen.blit(que_surf, (x, y + 25))
            
            score_text = f"分:{player.score} 杠:{player.gang_score}"
            score_surf = self.font_small.render(score_text, True, self.colors['white'])
            self.screen.blit(score_surf, (x, y + 50))
    
    def draw_deck_info(self, deck):
        remaining = deck.remaining()
        text = f"剩余: {remaining}张"
        surf = self.font_small.render(text, True, self.colors['white'])
        self.screen.blit(surf, (self.width//2 - 40, self.height//2))
    
    def draw_discard_tile(self, tile):
        if tile:
            x = self.width//2 - self.tile_width//2
            y = self.height//2 + 30
            self.draw_tile(x, y, tile, highlight=True)
    
    def draw_action_buttons(self, action_candidates, waiting):
        if not waiting or not action_candidates:
            return
        
        self.action_buttons = []
        button_width = 120
        button_height = 50
        start_x = self.width//2 - (button_width + 20) * len(action_candidates)//2
        y = self.height//2 + 120
        
        for i, (player, action_type, tile) in enumerate(action_candidates):
            if action_type.startswith("hu"):
                text = "胡"
                color = (220, 20, 60)
            elif action_type.startswith("gang"):
                text = "杠"
                color = (0, 100, 200)
            elif action_type == "peng":
                text = "碰"
                color = (0, 150, 0)
            else:
                text = "过"
                color = (100, 100, 100)
            
            rect = pygame.Rect(start_x + i * (button_width + 20), y, button_width, button_height)
            self.action_buttons.append(rect)
            
            pygame.draw.rect(self.screen, color, rect, border_radius=10)
            pygame.draw.rect(self.screen, self.colors['white'], rect, 2, border_radius=10)
            
            text_surf = self.font_medium.render(text, True, self.colors['white'])
            text_rect = text_surf.get_rect(center=rect.center)
            self.screen.blit(text_surf, text_rect)
        
        pass_x = start_x + len(action_candidates) * (button_width + 20) + 20
        self.pass_button = pygame.Rect(pass_x, y, button_width, button_height)
        
        pygame.draw.rect(self.screen, (100, 100, 100), self.pass_button, border_radius=10)
        pygame.draw.rect(self.screen, self.colors['white'], self.pass_button, 2, border_radius=10)
        
        pass_surf = self.font_medium.render("过", True, self.colors['white'])
        pass_rect = pass_surf.get_rect(center=self.pass_button.center)
        self.screen.blit(pass_surf, pass_rect)
    
    def check_start_button(self, pos):
        return self.start_button.collidepoint(pos)
    
    def check_restart_button(self, pos):
        return self.restart_button.collidepoint(pos)
    
    def check_dingque_wan(self, pos):
        return self.dingque_wan.collidepoint(pos)
    
    def check_dingque_tiao(self, pos):
        return self.dingque_tiao.collidepoint(pos)
    
    def check_dingque_tong(self, pos):
        return self.dingque_tong.collidepoint(pos)
    
    def check_action_button(self, pos, index):
        if index < len(self.action_buttons):
            return self.action_buttons[index].collidepoint(pos)
        return False
    
    def check_pass_button(self, pos):
        if self.pass_button:
            return self.pass_button.collidepoint(pos)
        return False
    
    def render_menu(self):
        self.draw_table()
        
        title = self.font_large.render("四川麻将", True, self.colors['gold'])
        title_rect = title.get_rect(center=(self.width//2, self.height//2 - 100))
        self.screen.blit(title, title_rect)
        
        subtitle = self.font_medium.render("血战到底", True, self.colors['white'])
        subtitle_rect = subtitle.get_rect(center=(self.width//2, self.height//2 - 40))
        self.screen.blit(subtitle, subtitle_rect)
        
        pygame.draw.rect(self.screen, self.colors['button'], self.start_button, border_radius=15)
        pygame.draw.rect(self.screen, self.colors['white'], self.start_button, 3, border_radius=15)
        
        start_text = self.font_medium.render("开始游戏", True, self.colors['white'])
        start_rect = start_text.get_rect(center=self.start_button.center)
        self.screen.blit(start_text, start_rect)
        
        hint = self.font_small.render("缺一门 · 血战到底 · 刮风下雨", True, self.colors['white'])
        hint_rect = hint.get_rect(center=(self.width//2, self.height//2 + 100))
        self.screen.blit(hint, hint_rect)
    
    def render_dingque(self, players):
        self.draw_table()
        
        title = self.font_medium.render("请选择定缺", True, self.colors['gold'])
        title_rect = title.get_rect(center=(self.width//2, 100))
        self.screen.blit(title, title_rect)
        
        hint = self.font_small.render("必须打缺选定的门牌，缺一门才能胡牌", True, self.colors['white'])
        hint_rect = hint.get_rect(center=(self.width//2, 140))
        self.screen.blit(hint, hint_rect)
        
        self.draw_player_hand(players[0])
        
        if players[0].ding_que_selected:
            selected = self.font_medium.render("已选定，等待其他玩家...", True, self.colors['gold'])
            selected_rect = selected.get_rect(center=(self.width//2, 400))
            self.screen.blit(selected, selected_rect)
        else:
            buttons = [
                (self.dingque_wan, "缺万", self.colors['red']),
                (self.dingque_tiao, "缺条", self.colors['green']),
                (self.dingque_tong, "缺筒", self.colors['blue'])
            ]
            
            for rect, text, color in buttons:
                pygame.draw.rect(self.screen, color, rect, border_radius=10)
                pygame.draw.rect(self.screen, self.colors['white'], rect, 3, border_radius=10)
                
                text_surf = self.font_medium.render(text, True, self.colors['white'])
                text_rect = text_surf.get_rect(center=rect.center)
                self.screen.blit(text_surf, text_rect)
    
    def render_playing(self, players, deck, discard_tile, action_candidates, waiting, current_turn):
        self.draw_table()
        
        self.draw_ai_hands(players)
        self.draw_discards(players)
        self.draw_melds(players)
        self.draw_player_hand(players[0], 0)
        self.draw_player_info(players, current_turn)
        self.draw_deck_info(deck)
        self.draw_discard_tile(discard_tile)
        self.draw_action_buttons(action_candidates, waiting)
        
        if players[0].can_discard:
            hint = self.font_small.render("点击手牌出牌", True, self.colors['gold'])
            hint_rect = hint.get_rect(center=(self.width//2, self.height - 180))
            self.screen.blit(hint, hint_rect)
        
        if players[0].has_ding_que_tile():
            hint = self.font_small.render("请先打缺门牌（黄色高亮）", True, self.colors['red'])
            hint_rect = hint.get_rect(center=(self.width//2, self.height - 220))
            self.screen.blit(hint, hint_rect)
    
    def render_settle(self, players, winners):
        self.draw_table()
        
        title = self.font_large.render("本局结束", True, self.colors['gold'])
        title_rect = title.get_rect(center=(self.width//2, 80))
        self.screen.blit(title, title_rect)
        
        if not winners:
            liu_ju = self.font_medium.render("流局", True, self.colors['white'])
            liu_ju_rect = liu_ju.get_rect(center=(self.width//2, 140))
            self.screen.blit(liu_ju, liu_ju_rect)
        else:
            winner_names = "、".join([p.name for p in winners])
            hu_text = self.font_medium.render(f"胡牌者: {winner_names}", True, self.colors['white'])
            hu_rect = hu_text.get_rect(center=(self.width//2, 140))
            self.screen.blit(hu_text, hu_rect)
        
        y = 200
        for player in players:
            total = player.score + player.gang_score
            
            info_text = f"{player.name}: 胡牌分 {player.score}, 杠分 {player.gang_score}, 总计 {total}"
            
            if player.has_won:
                color = self.colors['gold']
            elif total > 0:
                color = self.colors['green']
            elif total < 0:
                color = self.colors['red']
            else:
                color = self.colors['white']
            
            text_surf = self.font_medium.render(info_text, True, color)
            text_rect = text_surf.get_rect(center=(self.width//2, y))
            self.screen.blit(text_surf, text_rect)
            
            if player.has_won and player.fan_info:
                fan_texts = []
                for name, fan in player.fan_info["fans"]:
                    if fan > 0:
                        fan_texts.append(f"{name} {fan}番")
                fan_str = " + ".join(fan_texts)
                total_fan = player.fan_info["total_fan"]
                
                fan_surf = self.font_small.render(f"番型: {fan_str} = {total_fan}番", True, self.colors['white'])
                fan_rect = fan_surf.get_rect(center=(self.width//2, y + 35))
                self.screen.blit(fan_surf, fan_rect)
                y += 50
            
            y += 60
        
        pygame.draw.rect(self.screen, self.colors['button'], self.restart_button, border_radius=15)
        pygame.draw.rect(self.screen, self.colors['white'], self.restart_button, 3, border_radius=15)
        
        restart_text = self.font_medium.render("再来一局", True, self.colors['white'])
        restart_rect = restart_text.get_rect(center=self.restart_button.center)
        self.screen.blit(restart_text, restart_rect)
