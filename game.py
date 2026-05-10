import pygame
from tile import Tile
from deck import Deck
from player import Player
from ai import AIPlayer
from rules import Rules
from ui import UI

class GameState:
    MENU = "menu"
    DING_QUE = "dingque"
    PLAYING = "playing"
    SETTLE = "settle"

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.state = GameState.MENU
        self.deck = Deck()
        self.ui = UI(screen)
        
        self.players = [
            Player(0, "你"),
            AIPlayer(1, "下家"),
            AIPlayer(2, "对家"),
            AIPlayer(3, "上家")
        ]
        
        self.current_turn = 0
        self.discard_tile = None
        self.waiting_for_action = False
        self.action_candidates = []
        self.game_over = False
        self.winners = []
        
        self.pending_action = None
        self.pending_delay = 0
        self.last_update = pygame.time.get_ticks()
        
        self.rules = Rules(self)
        
        self.reset_game()
    
    def reset_game(self):
        self.deck.reset()
        for p in self.players:
            p.reset()
        
        self.winners = []
        self.game_over = False
        self.discard_tile = None
        self.waiting_for_action = False
        self.action_candidates = []
        self.pending_action = None
        self.pending_delay = 0
    
    def start_new_game(self):
        self.reset_game()
        self.deal_tiles()
        self.state = GameState.DING_QUE
        for ai in self.players[1:]:
            ai.auto_ding_que()
    
    def deal_tiles(self):
        self.current_turn = 0
        for p in self.players:
            for _ in range(13):
                p.hand.add_tile(self.deck.draw())
            p.hand.sort()
        
        dealer = self.players[self.current_turn]
        dealer.hand.add_tile(self.deck.draw())
        dealer.hand.sort()
    
    def check_all_ding_que(self):
        return all(p.ding_que_selected for p in self.players)
    
    def start_playing(self):
        self.state = GameState.PLAYING
        if not self.players[self.current_turn].is_ai:
            self.players[self.current_turn].can_discard = True
        else:
            self.schedule_action(lambda: self.ai_play(self.players[self.current_turn]), 800)
    
    def schedule_action(self, action, delay_ms):
        self.pending_action = action
        self.pending_delay = delay_ms
        self.last_update = pygame.time.get_ticks()
    
    def update(self):
        if self.pending_action:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_update >= self.pending_delay:
                action = self.pending_action
                self.pending_action = None
                self.pending_delay = 0
                action()
    
    def next_turn(self):
        if self.game_over:
            return
        
        self.current_turn = (self.current_turn + 1) % 4
        while self.players[self.current_turn].has_won:
            self.current_turn = (self.current_turn + 1) % 4
        
        if self.deck.remaining() <= 0:
            self.liu_ju()
            return
        
        self.draw_tile_for_current()
    
    def draw_tile_for_current(self):
        player = self.players[self.current_turn]
        tile = self.deck.draw()
        player.hand.add_tile(tile)
        player.hand.sort()
        player.just_drawn = tile
        
        if self.rules.check_hu(player, tile, is_zimo=True):
            if player.is_ai:
                self.schedule_action(lambda: self.hu_action(player, tile, is_zimo=True), 500)
            else:
                self.waiting_for_action = True
                self.action_candidates = [(player, "hu_zimo", tile)]
                player.can_discard = False
        else:
            player.can_discard = not player.is_ai
            if player.is_ai:
                self.schedule_action(lambda: self.ai_play(player), 800)
    
    def discard(self, player, tile):
        if not player.can_discard:
            return
        
        player.hand.remove_tile(tile)
        player.just_drawn = None
        player.can_discard = False
        player.discards.append(tile)
        self.discard_tile = tile
        
        hu_players = []
        gang_players = []
        peng_players = []
        
        for i in range(1, 4):
            p_idx = (player.index + i) % 4
            p = self.players[p_idx]
            if p.has_won:
                continue
            
            if self.rules.check_hu(p, tile, is_zimo=False):
                hu_players.append((p, "hu_dianpao", tile))
            if self.rules.check_gang(p, tile, is_ming=True):
                gang_players.append((p, "gang_ming", tile))
            if self.rules.check_peng(p, tile):
                peng_players.append((p, "peng", tile))
        
        self.action_candidates = hu_players + gang_players + peng_players
        
        if self.action_candidates:
            has_hu = any(a[1] == "hu_dianpao" for a in self.action_candidates)
            if has_hu:
                self.action_candidates = [a for a in self.action_candidates if a[1] == "hu_dianpao"]
            
            player_need_action = any(not a[0].is_ai for a in self.action_candidates)
            if player_need_action:
                self.waiting_for_action = True
            else:
                self.schedule_action(lambda: self.resolve_ai_actions(), 500)
        else:
            self.schedule_action(lambda: self.next_turn(), 300)
    
    def resolve_ai_actions(self):
        if not self.action_candidates:
            return
        
        first_action = self.action_candidates[0]
        action_type = first_action[1]
        
        if action_type == "hu_dianpao":
            for p, _, tile in self.action_candidates:
                self.hu_action(p, tile, is_zimo=False)
        elif action_type == "gang_ming":
            p, _, tile = self.action_candidates[0]
            self.gang_action(p, tile, is_ming=True)
        elif action_type == "peng":
            p, _, tile = self.action_candidates[0]
            self.peng_action(p, tile)
    
    def peng_action(self, player, tile):
        player.hand.remove_tile(tile)
        player.hand.remove_tile(tile)
        player.pengs.append(tile)
        
        self.discard_tile = None
        self.action_candidates = []
        self.waiting_for_action = False
        self.current_turn = player.index
        
        if self.rules.check_gang_after_peng(player):
            if player.is_ai:
                matching_tiles = [t for t in player.hand.tiles if t == tile]
                if matching_tiles:
                    self.schedule_action(lambda: self.gang_action(player, matching_tiles[0], is_ming=True), 500)
                    return
            else:
                self.waiting_for_action = True
                self.action_candidates = [(player, "gang_bu", tile)]
                return
        
        if player.is_ai:
            self.schedule_action(lambda: self.ai_play(player, from_peng=True), 500)
        else:
            player.can_discard = True
    
    def gang_action(self, player, tile, is_ming=True):
        if is_ming:
            player.ming_gangs.append(tile)
            if tile in player.pengs:
                player.pengs.remove(tile)
                if tile in player.hand.tiles:
                    player.hand.remove_tile(tile)
            else:
                count = 0
                tiles_to_remove = []
                for t in player.hand.tiles:
                    if t == tile and count < 3:
                        tiles_to_remove.append(t)
                        count += 1
                for t in tiles_to_remove:
                    player.hand.remove_tile(t)
        else:
            player.an_gangs.append(tile)
            tiles_to_remove = []
            for t in player.hand.tiles:
                if t == tile:
                    tiles_to_remove.append(t)
            for t in tiles_to_remove:
                player.hand.remove_tile(t)
        
        self.rules.settle_gang(player, is_ming)
        self.discard_tile = None
        self.action_candidates = []
        self.waiting_for_action = False
        self.current_turn = player.index
        
        if self.deck.remaining() <= 0:
            self.liu_ju()
            return
        
        gang_tile = self.deck.draw()
        player.hand.add_tile(gang_tile)
        player.hand.sort()
        player.just_drawn = gang_tile
        player.gang_just_happened = True
        
        if self.rules.check_hu(player, gang_tile, is_zimo=True, is_gangshanghua=True):
            if player.is_ai:
                self.schedule_action(lambda: self.hu_action(player, gang_tile, is_zimo=True, is_gangshanghua=True), 500)
            else:
                self.waiting_for_action = True
                self.action_candidates = [(player, "hu_gangshanghua", gang_tile)]
                player.can_discard = False
        else:
            player.gang_just_happened = False
            if player.is_ai:
                self.schedule_action(lambda: self.ai_play(player), 500)
            else:
                player.can_discard = True
    
    def hu_action(self, player, tile, is_zimo=True, is_gangshanghua=False, is_gangshangpao=False, is_qianggang=False):
        player.has_won = True
        self.winners.append(player)
        
        fan_info = self.rules.calculate_fan(player, tile, is_zimo, is_gangshanghua, is_gangshangpao, is_qianggang)
        player.fan_info = fan_info
        
        if not is_zimo and not is_gangshangpao and not is_qianggang:
            dianpao_player = self.players[self.current_turn]
        elif is_gangshangpao:
            dianpao_player = self.players[self.current_turn]
        elif is_qianggang:
            dianpao_player = self.players[self.current_turn]
        else:
            dianpao_player = None
        
        self.rules.settle_hu(player, fan_info, is_zimo, dianpao_player)
        
        hu_count = sum(1 for p in self.players if p.has_won)
        if hu_count >= 3:
            self.game_over = True
            self.state = GameState.SETTLE
            return
        
        self.discard_tile = None
        self.action_candidates = []
        self.waiting_for_action = False
        
        if is_zimo or is_gangshanghua:
            self.current_turn = player.index
            self.schedule_action(lambda: self.next_turn(), 500)
        else:
            self.schedule_action(lambda: self.next_turn(), 500)
    
    def liu_ju(self):
        self.game_over = True
        self.state = GameState.SETTLE
    
    def ai_play(self, ai_player, from_peng=False):
        if ai_player.has_won:
            return
        
        tile = ai_player.choose_discard(from_peng=from_peng)
        if tile:
            self.discard(ai_player, tile)
    
    def handle_event(self, event):
        if self.state == GameState.MENU:
            self.handle_menu_event(event)
        elif self.state == GameState.DING_QUE:
            self.handle_dingque_event(event)
        elif self.state == GameState.PLAYING:
            self.handle_playing_event(event)
        elif self.state == GameState.SETTLE:
            self.handle_settle_event(event)
    
    def handle_menu_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.ui.check_start_button(event.pos):
                self.start_new_game()
    
    def handle_dingque_event(self, event):
        player = self.players[0]
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.ui.check_dingque_wan(event.pos) and not player.ding_que_selected:
                player.set_ding_que("wan")
            elif self.ui.check_dingque_tiao(event.pos) and not player.ding_que_selected:
                player.set_ding_que("tiao")
            elif self.ui.check_dingque_tong(event.pos) and not player.ding_que_selected:
                player.set_ding_que("tong")
            
            if self.check_all_ding_que():
                self.start_playing()
    
    def handle_playing_event(self, event):
        player = self.players[0]
        
        if self.waiting_for_action:
            if event.type == pygame.MOUSEBUTTONDOWN:
                for i, (p, action_type, tile) in enumerate(self.action_candidates):
                    if self.ui.check_action_button(event.pos, i):
                        if action_type == "hu_zimo":
                            self.hu_action(p, tile, is_zimo=True)
                        elif action_type == "hu_gangshanghua":
                            self.hu_action(p, tile, is_zimo=True, is_gangshanghua=True)
                        elif action_type == "hu_dianpao":
                            self.hu_action(p, tile, is_zimo=False)
                        elif action_type == "gang_ming":
                            self.gang_action(p, tile, is_ming=True)
                        elif action_type == "gang_bu":
                            self.gang_action(p, tile, is_ming=True)
                        elif action_type == "peng":
                            self.peng_action(p, tile)
                
                if self.ui.check_pass_button(event.pos):
                    self.action_candidates = []
                    self.waiting_for_action = False
                    self.next_turn()
            return
        
        if player.can_discard and event.type == pygame.MOUSEBUTTONDOWN:
            hover_idx = player.hand.get_tile_at_pos(event.pos, self.ui.get_player_hand_area())
            if hover_idx is not None:
                tile = player.hand.tiles[hover_idx]
                if self.rules.can_discard(player, tile):
                    self.discard(player, tile)
    
    def handle_settle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.ui.check_restart_button(event.pos):
                self.state = GameState.MENU
                self.reset_game()
    
    def render(self):
        if self.state == GameState.MENU:
            self.ui.render_menu()
        elif self.state == GameState.DING_QUE:
            self.ui.render_dingque(self.players)
        elif self.state == GameState.PLAYING:
            self.ui.render_playing(self.players, self.deck, self.discard_tile, 
                                   self.action_candidates, self.waiting_for_action,
                                   self.current_turn)
        elif self.state == GameState.SETTLE:
            self.ui.render_settle(self.players, self.winners)
