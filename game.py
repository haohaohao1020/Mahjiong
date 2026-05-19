import pygame
import random
from tile import Tile, TileSuit
from deck import Deck
from player import Player
from ai import AIPlayer
from rules import Rules
from ui import UI

class GameState:
    MENU = "menu"
    HUAN_SANZHANG = "huan_sanzhang"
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
        
        self.pending_action_queue = []
        self.last_process_time = 0
        
        self.dice = (0, 0)
        self.huan_target = {}
        self.huan_selected = {0: [], 1: [], 2: [], 3: []}
        self.huan_selected_indices = {0: [], 1: [], 2: [], 3: []}
        self.huan_ready = {0: False, 1: False, 2: False, 3: False}
        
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
        self.pending_action_queue = []
        self.last_process_time = 0
        self.dice = (0, 0)
        self.huan_target = {}
        self.huan_selected = {0: [], 1: [], 2: [], 3: []}
        self.huan_selected_indices = {0: [], 1: [], 2: [], 3: []}
        self.huan_ready = {0: False, 1: False, 2: False, 3: False}
    
    def schedule_action(self, action_func, *args, **kwargs):
        delay = kwargs.get('delay', 500)
        self.pending_action_queue.append({
            'func': action_func,
            'args': args,
            'kwargs': kwargs,
            'execute_time': pygame.time.get_ticks() + delay
        })
    
    def update(self):
        current_time = pygame.time.get_ticks()
        to_execute = []
        
        for action in self.pending_action_queue:
            if current_time >= action['execute_time']:
                to_execute.append(action)
        
        for action in to_execute:
            self.pending_action_queue.remove(action)
            kwargs = action['kwargs'].copy()
            if 'delay' in kwargs:
                del kwargs['delay']
            try:
                action['func'](*action['args'], **kwargs)
            except Exception as e:
                print(f"Action error: {e}")
    
    def start_new_game(self):
        self.reset_game()
        self.deal_tiles()
        
        self.dice = (random.randint(1, 6), random.randint(1, 6))
        dice_total = self.dice[0] + self.dice[1]
        
        for p_idx in range(4):
            if dice_total % 2 == 1:
                target = (p_idx + 2) % 4
            elif dice_total in [4, 8, 12]:
                target = (p_idx + 3) % 4
            else:
                target = (p_idx + 1) % 4
            self.huan_target[p_idx] = target
        
        for ai_idx in [1, 2, 3]:
            self.ai_select_huan_sanzhang(ai_idx)
        
        self.state = GameState.HUAN_SANZHANG
    
    def ai_select_huan_sanzhang(self, ai_idx):
        ai_player = self.players[ai_idx]
        tiles = ai_player.hand.tiles[:]
        
        suits = {TileSuit.WAN: [], TileSuit.TIAO: [], TileSuit.TONG: []}
        for i, t in enumerate(tiles):
            suits[t.suit].append((i, t))
        
        selected_indices = []
        for suit in [TileSuit.WAN, TileSuit.TIAO, TileSuit.TONG]:
            if len(suits[suit]) >= 3:
                selected_indices = [item[0] for item in suits[suit][:3]]
                break
        
        if not selected_indices:
            selected_indices = [0, 1, 2]
        
        self.huan_selected_indices[ai_idx] = selected_indices
        self.huan_selected[ai_idx] = [tiles[i] for i in selected_indices]
        self.huan_ready[ai_idx] = True
    
    def toggle_huan_tile(self, player_idx, tile_idx):
        if self.huan_ready[player_idx]:
            return
        
        tiles = self.players[player_idx].hand.tiles
        if tile_idx >= len(tiles):
            return
        
        current_indices = self.huan_selected_indices[player_idx]
        
        if tile_idx in current_indices:
            self.huan_selected_indices[player_idx] = [i for i in current_indices if i != tile_idx]
            self.huan_selected[player_idx] = [tiles[i] for i in self.huan_selected_indices[player_idx]]
        else:
            if len(current_indices) >= 3:
                return
            
            current_suits = set(tiles[i].suit for i in current_indices)
            if current_indices and tiles[tile_idx].suit not in current_suits:
                return
            
            self.huan_selected_indices[player_idx].append(tile_idx)
            self.huan_selected[player_idx] = [tiles[i] for i in self.huan_selected_indices[player_idx]]
    
    def confirm_huan_sanzhang(self, player_idx):
        if len(self.huan_selected_indices[player_idx]) != 3:
            return False
        
        tiles = self.players[player_idx].hand.tiles
        indices = self.huan_selected_indices[player_idx]
        suits = set(tiles[i].suit for i in indices)
        if len(suits) != 1:
            return False
        
        self.huan_ready[player_idx] = True
        self.check_all_huan_ready()
        return True
    
    def check_all_huan_ready(self):
        if all(self.huan_ready.values()):
            self.execute_huan_sanzhang()
    
    def execute_huan_sanzhang(self):
        transfer = {}
        for p_idx in range(4):
            target_idx = self.huan_target[p_idx]
            indices = self.huan_selected_indices[p_idx]
            tiles = self.players[p_idx].hand.tiles
            transfer[target_idx] = [tiles[i].copy() for i in indices]
        
        for p_idx in range(4):
            player = self.players[p_idx]
            indices_to_remove = sorted(self.huan_selected_indices[p_idx], reverse=True)
            for idx in indices_to_remove:
                if idx < len(player.hand.tiles):
                    del player.hand.tiles[idx]
            
            for t in transfer[p_idx]:
                player.hand.add_tile(t)
            
            player.hand.sort()
        
        self.state = GameState.DING_QUE
        for ai in self.players[1:]:
            ai.auto_ding_que()
    
    def deal_tiles(self):
        self.current_turn = 0
        for p in self.players:
            for _ in range(13):
                p.hand.add_tile(self.deck.draw())
            p.hand.sort()
    
    def check_all_ding_que(self):
        return all(p.ding_que_selected for p in self.players)
    
    def start_playing(self):
        self.state = GameState.PLAYING
        dealer = self.players[self.current_turn]
        dealer.hand.add_tile(self.deck.draw())
        dealer.hand.sort()
        
        last_tile = dealer.hand.tiles[-1]
        if self.rules.check_hu(dealer, last_tile, is_zimo=True):
            if dealer.is_ai:
                self.schedule_action(self.execute_ai_hu, dealer, last_tile, True, False, delay=600)
            else:
                self.waiting_for_action = True
                self.action_candidates = [(dealer, "hu_zimo", last_tile)]
                dealer.can_discard = False
        else:
            if not dealer.is_ai:
                dealer.can_discard = True
            else:
                self.schedule_action(self.execute_ai_discard, dealer, delay=800)
    
    def next_turn(self):
        if self.game_over or self.state != GameState.PLAYING:
            return
        
        self.current_turn = (self.current_turn + 1) % 4
        while self.players[self.current_turn].has_won:
            self.current_turn = (self.current_turn + 1) % 4
            if self.current_turn == self.players.index(self.winners[0]) if self.winners else -1:
                if self.deck.remaining() <= 0:
                    self.liu_ju()
                    return
        
        if self.deck.remaining() <= 0:
            self.liu_ju()
            return
        
        self.schedule_action(self.draw_tile_for_current, delay=300)
    
    def draw_tile_for_current(self):
        if self.game_over:
            return
            
        player = self.players[self.current_turn]
        tile = self.deck.draw()
        if tile is None:
            self.liu_ju()
            return
            
        player.hand.add_tile(tile)
        player.hand.sort()
        player.just_drawn = tile
        
        if self.rules.check_hu(player, tile, is_zimo=True):
            if player.is_ai:
                self.schedule_action(self.execute_ai_hu, player, tile, True, False, delay=500)
            else:
                self.waiting_for_action = True
                self.action_candidates = [(player, "hu_zimo", tile)]
                player.can_discard = False
        else:
            player.can_discard = not player.is_ai
            if player.is_ai:
                self.schedule_action(self.execute_ai_discard, player, delay=700)
    
    def discard(self, player, tile):
        if not player.can_discard or self.game_over:
            return
        
        player.hand.remove_tile(tile)
        player.just_drawn = None
        player.can_discard = False
        player.discards.append(tile.copy())
        self.discard_tile = tile
        
        self.check_actions_after_discard(player, tile)
    
    def check_actions_after_discard(self, player, tile):
        hu_players = []
        gang_players = []
        peng_players = []
        
        for i in range(1, 4):
            p_idx = (player.index + i) % 4
            p = self.players[p_idx]
            if p.has_won:
                continue
            
            if self.rules.check_hu(p, tile, is_zimo=False):
                hu_players.append((p, "hu_dianpao", tile.copy()))
            if self.rules.check_gang(p, tile, is_ming=True):
                gang_players.append((p, "gang_ming", tile.copy()))
            if self.rules.check_peng(p, tile):
                peng_players.append((p, "peng", tile.copy()))
        
        self.action_candidates = hu_players + gang_players + peng_players
        
        if self.action_candidates:
            has_hu = any(a[1] == "hu_dianpao" for a in self.action_candidates)
            if has_hu:
                self.action_candidates = [a for a in self.action_candidates if a[1] == "hu_dianpao"]
            
            player_need_action = any(not a[0].is_ai for a in self.action_candidates)
            if player_need_action:
                self.waiting_for_action = True
            else:
                self.schedule_action(self.execute_ai_actions, delay=600)
        else:
            self.schedule_action(self.next_turn, delay=300)
    
    def execute_ai_actions(self):
        if not self.action_candidates or self.game_over:
            return
        
        first_action = self.action_candidates[0]
        action_type = first_action[1]
        
        if action_type == "hu_dianpao":
            hu_count = len(self.action_candidates)
            for idx, (p, _, tile) in enumerate(self.action_candidates):
                delay = idx * 200
                self.schedule_action(self.execute_single_hu, p, tile, False, False, delay=delay)
        elif action_type == "gang_ming":
            p, _, tile = self.action_candidates[0]
            self.schedule_action(self.execute_ai_gang, p, tile, True, delay=300)
        elif action_type == "peng":
            p, _, tile = self.action_candidates[0]
            self.schedule_action(self.execute_ai_peng, p, tile, delay=300)
    
    def execute_single_hu(self, player, tile, is_zimo, is_gangshanghua):
        if self.game_over:
            return
        self.hu_action(player, tile, is_zimo, is_gangshanghua)
    
    def execute_ai_hu(self, player, tile, is_zimo, is_gangshanghua):
        if self.game_over:
            return
        self.hu_action(player, tile, is_zimo, is_gangshanghua)
    
    def execute_ai_peng(self, player, tile):
        if self.game_over:
            return
        self.peng_action(player, tile)
    
    def execute_ai_gang(self, player, tile, is_ming):
        if self.game_over:
            return
        self.gang_action(player, tile, is_ming)
    
    def execute_ai_discard(self, ai_player, from_peng=False):
        if self.game_over or ai_player.has_won:
            return
        
        if from_peng:
            tile = ai_player.choose_discard(from_peng=True)
        else:
            tile = ai_player.choose_discard()
        
        if tile and tile in ai_player.hand.tiles:
            self.discard(ai_player, tile)
    
    def peng_action(self, player, tile):
        if self.game_over:
            return
            
        player.hand.remove_tile(tile)
        player.hand.remove_tile(tile)
        player.pengs.append(tile.copy())
        
        self.discard_tile = None
        self.action_candidates = []
        self.waiting_for_action = False
        self.current_turn = player.index
        
        if self.rules.check_gang_after_peng(player):
            matching_tiles = [t for t in player.hand.tiles if t == tile]
            if player.is_ai:
                if matching_tiles:
                    self.schedule_action(self.execute_ai_gang, player, matching_tiles[0].copy(), True, delay=500)
                    return
            else:
                self.waiting_for_action = True
                self.action_candidates = [(player, "gang_bu", tile.copy())]
                return
        
        if player.is_ai:
            self.schedule_action(self.execute_ai_discard, player, True, delay=500)
        else:
            player.can_discard = True
    
    def gang_action(self, player, tile, is_ming=True):
        if self.game_over:
            return
            
        if is_ming:
            player.ming_gangs.append(tile.copy())
            if tile in player.pengs:
                player.pengs.remove(tile)
                if tile in player.hand.tiles:
                    player.hand.remove_tile(tile)
            else:
                for _ in range(3):
                    if tile in player.hand.tiles:
                        player.hand.remove_tile(tile)
        else:
            player.an_gangs.append(tile.copy())
            for _ in range(4):
                if tile in player.hand.tiles:
                    player.hand.remove_tile(tile)
        
        self.rules.settle_gang(player, is_ming)
        self.discard_tile = None
        self.action_candidates = []
        self.waiting_for_action = False
        self.current_turn = player.index
        
        if self.deck.remaining() <= 0:
            self.liu_ju()
            return
        
        gang_tile = self.deck.draw()
        if gang_tile is None:
            self.liu_ju()
            return
            
        player.hand.add_tile(gang_tile)
        player.hand.sort()
        player.just_drawn = gang_tile
        player.gang_just_happened = True
        
        if self.rules.check_hu(player, gang_tile, is_zimo=True, is_gangshanghua=True):
            if player.is_ai:
                self.schedule_action(self.execute_ai_hu, player, gang_tile.copy(), True, True, delay=500)
            else:
                self.waiting_for_action = True
                self.action_candidates = [(player, "hu_gangshanghua", gang_tile.copy())]
                player.can_discard = False
        else:
            player.gang_just_happened = False
            if player.is_ai:
                self.schedule_action(self.execute_ai_discard, player, delay=500)
            else:
                player.can_discard = True
    
    def hu_action(self, player, tile, is_zimo=True, is_gangshanghua=False, is_gangshangpao=False, is_qianggang=False):
        if self.game_over:
            return
            
        player.has_won = True
        self.winners.append(player)
        
        fan_info = self.rules.calculate_fan(player, tile.copy(), is_zimo, is_gangshanghua, is_gangshangpao, is_qianggang)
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
        
        remaining_alive = sum(1 for p in self.players if not p.has_won)
        if remaining_alive <= 1:
            self.game_over = True
            self.state = GameState.SETTLE
            return
        
        self.schedule_action(self.next_turn, delay=400)
    
    def liu_ju(self):
        if not self.game_over:
            self.game_over = True
            self.state = GameState.SETTLE
    
    def handle_event(self, event):
        if self.state == GameState.MENU:
            self.handle_menu_event(event)
        elif self.state == GameState.HUAN_SANZHANG:
            self.handle_huan_event(event)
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
    
    def handle_huan_event(self, event):
        if self.huan_ready[0]:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            hover_idx = self.ui.get_tile_index_at_pos(event.pos, self.players[0].hand.tiles)
            if hover_idx is not None and hover_idx < len(self.players[0].hand.tiles):
                self.toggle_huan_tile(0, hover_idx)
            
            if self.ui.check_confirm_huan_button(event.pos):
                self.confirm_huan_sanzhang(0)
    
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
            hover_idx = self.ui.get_tile_index_at_pos(event.pos, player.hand.tiles)
            if hover_idx is not None and hover_idx < len(player.hand.tiles):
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
        elif self.state == GameState.HUAN_SANZHANG:
            self.ui.render_huan_sanzhang(self.players, self.dice, self.huan_selected_indices, self.huan_ready)
        elif self.state == GameState.DING_QUE:
            self.ui.render_dingque(self.players)
        elif self.state == GameState.PLAYING:
            self.ui.render_playing(self.players, self.deck, self.discard_tile, 
                                   self.action_candidates, self.waiting_for_action,
                                   self.current_turn)
        elif self.state == GameState.SETTLE:
            self.ui.render_settle(self.players, self.winners)
