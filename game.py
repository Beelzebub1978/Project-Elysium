# game.py

import pygame
import sys
import time
import random

from constants import *
from pathfinding import get_astar_path, get_dist
from items import ItemObj, InventorySlot, roll_quality
from entities import Player, Monster, Guard, Chest, ShopNPC, Proficiency
from ui import UIWindow, ChestLootPopup, BattleViewWindow, ConfirmationPopup, QuantityPopup

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Project Elysium")
        self.clock = pygame.time.Clock()
        self.time_seconds = 0.0

        self.font = pygame.font.SysFont("Arial", 16, bold=True)
        self.tiny_font = pygame.font.SysFont("Arial", 12, bold=True)
        self.tooltip_font = pygame.font.SysFont("Arial", 12)

        self.world_rect = pygame.Rect(0, 0, SCREEN_WIDTH - 300, SCREEN_HEIGHT)
        self.camera_x = 0
        self.camera_y = 0

        self.player = Player(MAP_WIDTH // 2, MAP_HEIGHT // 2, "Player", COLOR_PLAYER)
        self.monsters = []
        self.guards = []
        self.chests = []
        self.npcs = []

        self.damage_numbers = []

        self.safezone_tiles = set()
        self.world_tiles = [[0 for _ in range(MAP_HEIGHT)] for _ in range(MAP_WIDTH)]

        self.load_map()

        self.inventory_window = UIWindow(SCREEN_WIDTH - 300, 400, 300, 300, min_height=100, max_height=600, title="Inventory", collapsible=True, resizable=True, scrollable=True)
        self.equipment_window = UIWindow(SCREEN_WIDTH - 300, 100, 300, 260, min_height=60, max_height=260, title="Equipment", collapsible=True, resizable=False, scrollable=False)
        self.skills_window = UIWindow(SCREEN_WIDTH - 300, 670, 300, 260, min_height=60, max_height=510, title="Skills", collapsible=True, resizable=True, scrollable=True)
        self.status_window = UIWindow(0, 0, 300, 120, min_height=120, max_height=120, title="Status", collapsible=False, resizable=False, scrollable=False)
        self.battle_view_window = BattleViewWindow(self, SCREEN_WIDTH - 300, 0, 300, 120)
        self.console_window = UIWindow(0, SCREEN_HEIGHT - 200, SCREEN_WIDTH - 300, 200, min_height=200, max_height=200, title="Console", collapsible=False, resizable=False, scrollable=True)

        self.windows = [self.status_window, self.equipment_window, self.skills_window, self.battle_view_window, self.inventory_window, self.console_window]

        self.chest_loot_popup = None
        self.confirmation_popup = ConfirmationPopup(self)
        self.quantity_popup = QuantityPopup(self)

        self.active_shop = None
        self.shop_click_rects = []
        self.shop_close_rect = pygame.Rect(0, 0, 0, 0)
        self.menu_button_rect = pygame.Rect(10, 10, 80, 30)
        self.wander_button_rect = pygame.Rect(100, 10, 80, 30)

        self.dragged_item = None
        self.dragged_item_source = None
        self.dragged_item_idx = None
        self.dragging_slider = None

        self.auto_use = {
            "H-Pots": {"enabled": True, "pct": 50},
            "M-Pots": {"enabled": True, "pct": 50},
            "Food": {"enabled": True, "pct": 50}
        }

        self.last_autosave_time = time.time()

        self.item_sprites = {}
        self.load_item_sprites()

        self.slot_rects = {}
        self.slider_rects = {}
        self.inv_rects = []

        self.log_messages = []
        self.combat_log = []

        self.update_layout()
        self.spawn_initial_entities()

    def update_layout(self):
        # Calculate rectangles for inventory grid
        self.inv_rects = []
        for i in range(120):
            x = 10 + (i % 6) * 40
            y = 10 + (i // 6) * 40
            self.inv_rects.append((pygame.Rect(x, y, 32, 32), i))

        # Calculate rectangles for equipment slots
        self.slot_rects = {
            "Mainhand": pygame.Rect(20, 20, 32, 32),
            "Offhand": pygame.Rect(20, 60, 32, 32),
            "Head": pygame.Rect(70, 20, 32, 32),
            "Body": pygame.Rect(70, 60, 32, 32),
            "Legs": pygame.Rect(120, 20, 32, 32),
            "Feet": pygame.Rect(120, 60, 32, 32),
            "H-Pots": pygame.Rect(180, 20, 32, 32),
            "M-Pots": pygame.Rect(180, 60, 32, 32),
            "Food": pygame.Rect(180, 100, 32, 32)
        }
        
        # Calculate auto-use slider rectangles
        self.slider_rects = {
            "H-Pots": pygame.Rect(220, 28, 60, 16),
            "M-Pots": pygame.Rect(220, 68, 60, 16),
            "Food": pygame.Rect(220, 108, 60, 16)
        }

    def load_map(self):
        for x in range(MAP_WIDTH):
            for y in range(MAP_HEIGHT):
                self.world_tiles[x][y] = 5  # Floor tile
        cx, cy = MAP_WIDTH // 2, MAP_HEIGHT // 2
        for dx in range(-TOWN_RADIUS, TOWN_RADIUS + 1):
            for dy in range(-TOWN_RADIUS, TOWN_RADIUS + 1):
                if 0 <= cx + dx < MAP_WIDTH and 0 <= cy + dy < MAP_HEIGHT:
                    self.safezone_tiles.add((cx + dx, cy + dy))

    def load_item_sprites(self):
        for name in ITEM_CATALOG.keys():
            surf = pygame.Surface((26, 26), pygame.SRCALPHA)
            color = ITEM_CATALOG[name].get("color", (255, 255, 255))
            surf.fill(color + (255,))
            self.item_sprites[name] = surf

    def spawn_initial_entities(self):
        for _ in range(20):
            x = random.randint(self.player.x - 30, self.player.x + 30)
            y = random.randint(self.player.y - 30, self.player.y + 30)
            if (x, y) not in self.safezone_tiles:
                mtype = random.choice(MONSTER_TYPES)
                ls = self.player.level_system
                monster = Monster(x, y, ls, mtype)
                self.monsters.append(monster)

        patrol_points = [(self.player.x + 5, self.player.y + 5), (self.player.x - 5, self.player.y + 5),
                         (self.player.x - 5, self.player.y - 5), (self.player.x + 5, self.player.y - 5)]
        guard = Guard(self.player.x, self.player.y, patrol_points, self)
        self.guards.append(guard)

        for _ in range(5):
            x = random.randint(self.player.x - 20, self.player.x + 20)
            y = random.randint(self.player.y - 20, self.player.y + 20)
            if (x, y) not in self.safezone_tiles:
                chest = Chest(x, y)
                self.chests.append(chest)

    def log(self, message):
        self.combat_log.append(message)
        if len(self.combat_log) > 100:
            self.combat_log.pop(0)

    def save_game_to_disk(self):
        self.log("[SYSTEM] Game saved.")

    def add_item_obj_to_inventory(self, item_obj, count):
        if item_obj.stackable:
            for slot in self.player.inventory:
                if slot and slot.item.name == item_obj.name and slot.count < MAX_STACK:
                    available_space = MAX_STACK - slot.count
                    to_add = min(available_space, count)
                    slot.count += to_add
                    slot.greyed_out = False
                    count -= to_add
                    if count <= 0:
                        return

        for i in range(len(self.player.inventory)):
            if self.player.inventory[i] is None:
                to_add = min(MAX_STACK, count) if item_obj.stackable else 1
                self.player.inventory[i] = InventorySlot(item_obj, to_add)
                count -= to_add
                if count <= 0:
                    return

        if count > 0:
            self.log("Inventory full! Some items dropped.")

    def buy_item(self, item_obj, qty):
        total_price = item_obj.price * qty
        if self.player.gold < total_price:
            self.log("Not enough gold!")
            return

        self.player.gold -= total_price
        if item_obj.stackable:
            self.add_item_obj_to_inventory(ItemObj(item_obj.base_name, item_obj.quality), qty)
        else:
            for _ in range(qty):
                self.add_item_obj_to_inventory(ItemObj(item_obj.base_name, item_obj.quality), 1)
        self.log(f"Bought {qty}x {item_obj.name}.")

    def build_path_obstacles(self, ignore_entities=None, block_safezone=True):
        obstacles = set()
        if ignore_entities is None: ignore_entities = []

        for x in range(MAP_WIDTH):
            for y in range(MAP_HEIGHT):
                if self.world_tiles[x][y] == 4: obstacles.add((x, y))
                if block_safezone and (x, y) in self.safezone_tiles: obstacles.add((x, y))

        for entity in self.monsters + self.guards + [self.player]:
            if entity not in ignore_entities:
                obstacles.add((entity.x, entity.y))
        return obstacles

    def is_tile_blocked(self, x, y, ignore=None, entity_type=None):
        if not (0 <= x < MAP_WIDTH and 0 <= y < MAP_HEIGHT): return True
        if self.world_tiles[x][y] == 4: return True
        if (x, y) in self.safezone_tiles and entity_type != "player": return True
        for entity in self.monsters + self.guards + [self.player]:
            if entity == ignore: continue
            if entity.x == x and entity.y == y:
                if entity_type == "player" and isinstance(entity, Player): continue
                return True
        return False

    # --- COMBAT & MECHANICS ---

    def attack(self, attacker, defender, mode="melee"):
        is_crit = random.random() < (attacker.critChance / 100.0)
        dmg = int(attacker.atk * (0.9 if mode=="ranged" else 1.1 if mode=="magic" else 1.0) * (attacker.critDamageMultiplier if is_crit else 1.0))
        
        if hasattr(attacker, 'equipment'):
            w_slot = attacker.equipment.get("Mainhand")
            if w_slot and w_slot.item:
                dmg += w_slot.item.stats.get("holyDamage", 0)
                dmg += w_slot.item.stats.get("darkDamage", 0)
                
        defender.hp -= dmg
        
        color = COLOR_DAMAGE_PURPLE if mode == "magic" else COLOR_DAMAGE_BLUE if mode == "ranged" else COLOR_DAMAGE_RED
        if is_crit and mode != "magic": color = COLOR_DAMAGE_PURPLE

        self.damage_numbers.append({"x": defender.x * TILE_SIZE, "y": defender.y * TILE_SIZE, "amount": dmg, "color": color, "elapsed": 0.0})

        if defender.hp <= 0:
            if defender == self.player:
                self.log("You died! Respawning in village.")
                self.player.hp = self.player.max_hp
                self.player.mp = self.player.max_mp
                self.player.satiety = 100.0
                self.player.hp_hot_time = 0.0
                self.player.mp_hot_time = 0.0
                self.player.global_potion_cd = 0.0
                self.player.x, self.player.y = MAP_WIDTH // 2, MAP_HEIGHT // 2
                self.player.target = None
                self.player.path = []
                self.player.wander_enabled = False
                self.player.manual_target = False
            else:
                self.log(f"{attacker.name} killed {defender.name}!")
                if attacker == self.player:
                    self.player.gold += random.randint(5, 20)
                    if hasattr(self, 'skills') and self.skills:
                        random.choice(self.skills).grow(0.01)
                    if self.player.gain_exp(getattr(defender, 'exp_yield', 10)): 
                        self.log(f"LEVEL UP! Now Level {self.player.level_system.get_display_level()}")
                        
                    pool = [i for i in WEAPON_TIER_LIST + ARMOR_TIER_LIST if i[0] <= defender.level_system.level]
                    if pool and random.random() < 0.3:
                        drop = random.choice(pool)[1]
                        self.add_item_obj_to_inventory(ItemObj(drop, roll_quality()), 1)
                        self.log(f"Looted: {drop}")
                        
                if defender in self.monsters: self.monsters.remove(defender)
                if defender in self.guards: self.guards.remove(defender)
                if self.player.target == defender: 
                    self.player.target = None
                    self.player.manual_target = False

    def try_player_attack(self, target):
        if not target or target not in self.monsters or self.player.attack_cooldown > 0: return False
        dist = get_dist((self.player.x, self.player.y), (target.x, target.y))
        
        w_slot = self.player.equipment.get("Mainhand")
        w_item = w_slot.item if w_slot and not w_slot.greyed_out else None

        if w_item:
            cat = w_item.category
            if cat in ["Bow", "Crossbow"]:
                if dist <= PLAYER_RANGED_RANGE: 
                    self.attack(self.player, target, "ranged")
                    self.player.attack_cooldown = PLAYER_ATTACK_COOLDOWN
                    return True
            elif cat in ["Staff", "Wand"]:
                if dist <= PLAYER_MAGIC_RANGE and self.player.mp >= 5:
                    self.player.mp -= 5
                    self.attack(self.player, target, "magic")
                    self.player.attack_cooldown = PLAYER_ATTACK_COOLDOWN
                    return True
            elif dist <= PLAYER_MELEE_RANGE:
                self.attack(self.player, target, "melee")
                self.player.attack_cooldown = PLAYER_ATTACK_COOLDOWN
                return True
        elif dist <= PLAYER_MELEE_RANGE:
            self.attack(self.player, target, "melee")
            self.player.attack_cooldown = PLAYER_ATTACK_COOLDOWN
            return True
        return False

    def consume_potion_if_ready(self, item, slot):
        if item.use in ["hp", "mp"]:
            if self.player.global_potion_cd <= 0:
                self.player.global_potion_cd = 12.0
                if item.use == "hp":
                    self.player.hp_hot_time = 10.0
                    self.player.hp_hot_rate = item.stats.get("heal", 0) / 10.0
                else:
                    self.player.mp_hot_time = 10.0
                    self.player.mp_hot_rate = item.stats.get("heal", 0) / 10.0
                slot.use_one()
                self.log(f"Consumed {item.name}. (HoT active)")
                return True
        elif item.use == "food":
            self.player.hp = min(self.player.max_hp, self.player.hp + item.stats.get("hp", 15))
            self.player.satiety = min(100.0, self.player.satiety + 25.0)
            slot.use_one()
            self.log(f"Consumed {item.name}. (+HP, +Satiety)")
            return True
        return False

    def auto_use_items(self):
        if self.player.global_potion_cd > 0: return
        for slot_name, key in [("H-Pots", "hp"), ("M-Pots", "mp"), ("Food", "hp")]:
            cfg = self.auto_use[slot_name]
            slot = self.player.equipment.get(slot_name)
            if not cfg["enabled"] or not slot or slot.greyed_out: continue

            curr = getattr(self.player, key)
            mmax = getattr(self.player, f"max_{key}")
            if mmax <= 0: continue

            if (curr / mmax) * 100 <= cfg["pct"]:
                self.consume_potion_if_ready(slot.item, slot)
                return

    # --- EVENTS & UPDATE ---

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if self.confirmation_popup.active:
                if self.confirmation_popup.handle_event(event): continue

            if self.quantity_popup.active:
                if self.quantity_popup.handle_event(event) == "close": continue

            if self.chest_loot_popup:
                if self.chest_loot_popup.handle_event(event) == "close":
                    self.chest_loot_popup = None
                    continue

            # Pass events to UI Windows
            for win in self.windows:
                if win.handle_event(event):
                    break

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e:
                    if self.active_shop:
                        self.active_shop = None
                    else:
                        for chest in self.chests:
                            if get_dist((self.player.x, self.player.y), (chest.x, chest.y)) <= 1.5:
                                self.chest_loot_popup = ChestLootPopup(self, chest)
                                break
                        if not self.chest_loot_popup:
                            for n in self.npcs:
                                if get_dist((self.player.x, self.player.y), (n.x, n.y)) <= 2.0:
                                    self.active_shop = n
                                    break
                elif event.key == pygame.K_ESCAPE:
                    self.confirmation_popup.active = True

            if self.active_shop and event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and self.shop_close_rect.collidepoint(event.pos):
                    self.active_shop = None
                    continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.active_shop and not self.dragged_item:
                if self.equipment_window.rect.collidepoint(event.pos) and not self.equipment_window.collapsed:
                    rx, ry = event.pos[0] - self.equipment_window.rect.x, event.pos[1] - (self.equipment_window.rect.y + 20) + self.equipment_window.scroll_offset
                    for s_name, s_rect in self.slider_rects.items():
                        if s_rect.collidepoint(rx, ry):
                            self.dragging_slider = s_name
                            break

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_slider = None

            if event.type == pygame.MOUSEMOTION and self.dragging_slider:
                rx = event.pos[0] - self.equipment_window.rect.x
                s_rect = self.slider_rects[self.dragging_slider]
                self.auto_use[self.dragging_slider]["pct"] = max(0, min(100, int(((rx - s_rect.x) / 45) * 100)))

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.active_shop and not self.dragged_item and not self.dragging_slider:
                if self.world_rect.collidepoint(event.pos):
                    tx = int((event.pos[0] - self.world_rect.x + self.camera_x) // TILE_SIZE)
                    ty = int((event.pos[1] - self.world_rect.y + self.camera_y) // TILE_SIZE)
                    cm = next((m for m in self.monsters if m.x == tx and m.y == ty), None)
                    if cm:
                        self.player.target = cm
                        self.player.manual_target = True
                        p = get_astar_path((self.player.x, self.player.y), (cm.x, cm.y), self.build_path_obstacles(ignore_entities=[self.player, cm]), MAP_WIDTH, MAP_HEIGHT)
                        if p:
                            p.pop()
                            self.player.path = p
                    else:
                        if not self.is_tile_blocked(tx, ty, ignore=self.player, entity_type="player"):
                            self.player.path = get_astar_path((self.player.x, self.player.y), (tx, ty), self.build_path_obstacles(ignore_entities=[self.player]), MAP_WIDTH, MAP_HEIGHT)
                            self.player.target = None
                            self.player.manual_target = False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3 and not self.active_shop:
                if self.equipment_window.rect.collidepoint(event.pos) and not self.equipment_window.collapsed:
                    rx, ry = event.pos[0] - self.equipment_window.rect.x, event.pos[1] - (self.equipment_window.rect.y + 20) + self.equipment_window.scroll_offset
                    for s_name in ["H-Pots", "M-Pots", "Food"]:
                        rect = self.slot_rects.get(s_name)
                        if rect and rect.collidepoint(rx, ry):
                            self.auto_use[s_name]["enabled"] = not self.auto_use[s_name]["enabled"]
                            self.log(f"Auto-use {s_name} toggled {'ON' if self.auto_use[s_name]['enabled'] else 'OFF'}.")
                            break

    def update(self, dt):
        self.time_seconds += dt
        self.player.move_cooldown = max(0, self.player.move_cooldown - dt)
        self.player.attack_cooldown = max(0, self.player.attack_cooldown - dt)
        self.player.global_potion_cd = max(0, self.player.global_potion_cd - dt)

        if self.player.hp_hot_time > 0:
            self.player.hp_hot_time = max(0, self.player.hp_hot_time - dt)
            self.player.hp = min(self.player.max_hp, self.player.hp + self.player.hp_hot_rate * 10 * dt)

        if self.player.mp_hot_time > 0:
            self.player.mp_hot_time = max(0, self.player.mp_hot_time - dt)
            self.player.mp = min(self.player.max_mp, self.player.mp + self.player.mp_hot_rate * 10 * dt)

        self.player.satiety_regen_timer += dt
        if self.player.satiety_regen_timer >= 1.0:
            self.player.satiety = min(100.0, self.player.satiety + 0.5)
            self.player.satiety_regen_timer = 0.0

        self.auto_use_items()

        if self.player.wander_enabled:
            if not self.player.path:
                for _ in range(10):
                    nx = self.player.x + random.randint(-10, 10)
                    ny = self.player.y + random.randint(-10, 10)
                    if 0 <= nx < MAP_WIDTH and 0 <= ny < MAP_HEIGHT and (nx, ny) not in self.safezone_tiles:
                        if not self.is_tile_blocked(nx, ny, ignore=self.player):
                            block_sz = not ((self.player.x, self.player.y) in self.safezone_tiles)
                            self.player.path = get_astar_path((self.player.x, self.player.y), (nx, ny), self.build_path_obstacles(ignore_entities=[self.player], block_safezone=block_sz), MAP_WIDTH, MAP_HEIGHT)
                            if self.player.path:
                                break

        elif self.player.auto_attack_enabled:
            if self.player.target not in self.monsters:
                ne, nd = None, 9999
                for m in self.monsters:
                    d = get_dist((self.player.x, self.player.y), (m.x, m.y))
                    if d < 8 and d < nd:
                        nd, ne = d, m
                self.player.target = ne
            if self.player.target:
                if not self.try_player_attack(self.player.target) and self.player.move_cooldown <= 0 and not self.player.path:
                    p = get_astar_path((self.player.x, self.player.y), (self.player.target.x, self.player.target.y), self.build_path_obstacles(ignore_entities=[self.player, self.player.target]), MAP_WIDTH, MAP_HEIGHT)
                    if p:
                        p.pop()
                        self.player.path = p
        elif self.player.manual_target and self.player.target in self.monsters:
            self.try_player_attack(self.player.target)

        if self.player.path and self.player.move_cooldown <= 0:
            nxt = self.player.path[0]
            if not self.is_tile_blocked(nxt[0], nxt[1], ignore=self.player, entity_type="player"):
                self.player.x, self.player.y = nxt
                self.player.path.pop(0)
                self.player.move_cooldown = 0.15
            else:
                self.player.path = []

        keys = pygame.key.get_pressed()
        if self.player.move_cooldown <= 0:
            dx = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            dy = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            if dx != 0 or dy != 0:
                nx, ny = self.player.x + dx, self.player.y + dy
                if not self.is_tile_blocked(nx, ny, ignore=self.player, entity_type="player"):
                    self.player.x, self.player.y = nx, ny
                    self.player.move_cooldown = 0.15
                    self.player.path = []
                    self.player.manual_target = False
                    self.player.wander_enabled = False

        for g in self.guards[:]: g.update_ai(dt)
        for m in self.monsters[:]: m.update_ai(dt, self)

        for dn in self.damage_numbers[:]:
            dn["elapsed"] += dt
            dn["y"] -= 40 * dt
            if dn["elapsed"] >= 0.8:
                self.damage_numbers.remove(dn)

        self.camera_x = max(0, min(self.player.x * TILE_SIZE - self.world_rect.width // 2, MAP_WIDTH * TILE_SIZE - self.world_rect.width))
        self.camera_y = max(0, min(self.player.y * TILE_SIZE - self.world_rect.height // 2, MAP_HEIGHT * TILE_SIZE - self.world_rect.height))

    # --- UI RENDER HELPERS & TOOLTIPS ---

    def _render_tooltip_box(self, mx, my, lines, colors):
        pw = max(self.tooltip_font.size(l)[0] for l in lines) + 20
        ph = 15 + len(lines) * 18
        px, py = mx + 15, my + 15
        if px + pw > SCREEN_WIDTH: px = mx - pw - 15
        if py + ph > SCREEN_HEIGHT: py = my - ph - 15

        rect = pygame.Rect(px, py, pw, ph)
        pygame.draw.rect(self.screen, (20, 20, 25), rect, border_radius=4)
        pygame.draw.rect(self.screen, (100, 100, 120), rect, 1, border_radius=4)

        y = py + 8
        for l, c in zip(lines, colors):
            self.screen.blit(self.tooltip_font.render(l, True, c), (px + 10, y))
            y += 18

    def _draw_item_tooltip_from_obj(self, item, pos):
        lines = [item.name]
        if not item.stackable:
            lines.append(f"Quality: {item.quality} | Tier: {item.tier} | Type: {item.item_type}")
            if item.set_name: lines.append(f"Set: {item.set_name}")
            for st, val in item.stats.items(): lines.append(f"  +{val} {st}")
        else:
            for st, val in item.stats.items(): lines.append(f"  +{val} {st}")
        
        c = ""
        dl = []
        for w in item.desc.split():
            if self.tooltip_font.size(c + " " + w)[0] < 240:
                c = (c + " " + w).strip()
            else:
                dl.append(c)
                c = w
        if c: dl.append(c)
        lines.extend(dl)

        cols = []
        for i, l in enumerate(lines):
            if i == 0: cols.append(item.color)
            elif l.startswith("  +"): cols.append(NEON_GREEN)
            else: cols.append((180, 180, 180))
        self._render_tooltip_box(pos[0], pos[1], lines, cols)

    def draw_universal_item_tooltip(self):
        if self.dragged_item or self.active_shop or self.confirmation_popup.active or self.quantity_popup.active or self.chest_loot_popup: return
        mx, my = pygame.mouse.get_pos()
        hovered_item = None

        if self.inventory_window.rect.collidepoint((mx, my)) and not self.inventory_window.collapsed:
            rx = mx - self.inventory_window.rect.x
            ry = my - (self.inventory_window.rect.y + 20) + self.inventory_window.scroll_offset
            for rect, idx in self.inv_rects:
                if rect.collidepoint((rx, ry)) and idx < len(self.player.inventory) and self.player.inventory[idx]:
                    hovered_item = self.player.inventory[idx].item
                    break

        if not hovered_item and self.equipment_window.rect.collidepoint((mx, my)) and not self.equipment_window.collapsed:
            rx = mx - self.equipment_window.rect.x
            ry = my - (self.equipment_window.rect.y + 20) + self.equipment_window.scroll_offset
            for s_name, rect in self.slot_rects.items():
                if rect.collidepoint((rx, ry)) and self.player.equipment.get(s_name):
                    hovered_item = self.player.equipment[s_name].item
                    break

        if hovered_item: self._draw_item_tooltip_from_obj(hovered_item, (mx, my))

    def draw_world_tooltips(self):
        mx, my = pygame.mouse.get_pos()
        if not self.world_rect.collidepoint(mx, my) or self.active_shop or self.dragged_item or self.confirmation_popup.active or self.quantity_popup.active or self.chest_loot_popup: return

        wx = mx - self.world_rect.x + self.camera_x
        wy = my - self.world_rect.y + self.camera_y
        tx, ty = int(wx // TILE_SIZE), int(wy // TILE_SIZE)

        if self.player.x == tx and self.player.y == ty:
            lines = [f"Name: {self.player.name}", f"Level: {self.player.level_system.get_display_level()}", f"HP: {int(self.player.hp)}/{int(self.player.max_hp)}"]
            self._render_tooltip_box(mx, my, lines, [NEON_GREEN, (220,220,220), (220,220,220)])
            return
        for m in self.monsters:
            if m.x == tx and m.y == ty:
                lines = [f"Name: {m.name}", f"Level: {m.level_system.get_display_level()}", f"HP: {int(m.hp)}/{int(m.max_hp)}"]
                self._render_tooltip_box(mx, my, lines, [NEON_GREEN, (220,220,220), (220,220,220)])
                break

    def draw_status_content(self, surface):
        surface.fill(COLOR_UI_BG)
        txt = self.font.render(f"HP: {int(self.player.hp)} / {self.player.max_hp}", True, (255, 100, 100))
        surface.blit(txt, (10, 10))
        txt = self.font.render(f"MP: {int(self.player.mp)} / {self.player.max_mp}", True, (100, 100, 255))
        surface.blit(txt, (10, 30))
        txt = self.font.render(f"Gold: {self.player.gold}", True, (255, 215, 0))
        surface.blit(txt, (10, 50))

    def draw_equipment_content(self, surface):
        surface.fill(COLOR_UI_BG)
        for s_name, rect in self.slot_rects.items():
            pygame.draw.rect(surface, (50, 50, 50), rect, border_radius=4)
            pygame.draw.rect(surface, (100, 100, 100), rect, 1, border_radius=4)
            slot = self.player.equipment.get(s_name)
            if slot and slot.item:
                pygame.draw.circle(surface, slot.item.color, rect.center, 10)
        
        for s_name, rect in self.slider_rects.items():
            pygame.draw.rect(surface, (30, 30, 30), rect)
            fill_w = int((self.auto_use[s_name]["pct"] / 100.0) * rect.width)
            pygame.draw.rect(surface, (50, 200, 50), (rect.x, rect.y, fill_w, rect.height))
            pygame.draw.rect(surface, (200, 200, 200), rect, 1)

    def draw_skills_content(self, surface):
        surface.fill(COLOR_UI_BG)
        txt = self.font.render("Skills/Proficiencies (WIP)", True, (200, 200, 200))
        surface.blit(txt, (10, 10))

    def draw_inventory_content(self, surface):
        surface.fill(COLOR_UI_BG)
        for rect, idx in self.inv_rects:
            pygame.draw.rect(surface, (40, 40, 40), rect, border_radius=4)
            pygame.draw.rect(surface, (80, 80, 80), rect, 1, border_radius=4)
            if idx < len(self.player.inventory) and self.player.inventory[idx]:
                item = self.player.inventory[idx].item
                pygame.draw.circle(surface, item.color, rect.center, 10)
                if self.player.inventory[idx].count > 1:
                    c_txt = self.tiny_font.render(str(self.player.inventory[idx].count), True, (255, 255, 255))
                    surface.blit(c_txt, (rect.right - 10, rect.bottom - 10))

        self.inventory_window.content_height = 40 + (len(self.inv_rects) // 6) * 40

    def draw_console_content(self, surface):
        surface.fill(COLOR_UI_BG)
        y = 5
        for msg in self.combat_log[-10:]:
            txt = self.tiny_font.render(msg, True, (200, 200, 200))
            surface.blit(txt, (5, y))
            y += 15

    def draw_shop_ui(self):
        if not self.active_shop: return
        rect = pygame.Rect(100, 100, 400, 300)
        pygame.draw.rect(self.screen, (30, 30, 35), rect, border_radius=8)
        pygame.draw.rect(self.screen, (200, 200, 200), rect, 2, border_radius=8)
        txt = self.font.render(f"Shop: {self.active_shop.name}", True, (255, 255, 255))
        self.screen.blit(txt, (110, 110))

    def _build_static_minimap(self):
        mw = self.inventory_window.rect.width
        self.static_minimap_surf = pygame.Surface((mw, mw))
        self.static_minimap_surf.fill((10, 15, 10))
        rx, ry = mw / MAP_WIDTH, mw / MAP_HEIGHT
        
        for px in range(mw):
            for py in range(mw):
                world_x = min(MAP_WIDTH-1, int(px / rx))
                world_y = min(MAP_HEIGHT-1, int(py / ry))
                t = self.world_tiles[world_x][world_y]
                c = COLOR_BG
                if t == 4: c = COLOR_WALL
                elif t == 5: c = COLOR_FLOOR
                self.static_minimap_surf.set_at((px, py), c)

    def draw_minimap(self):
        if not hasattr(self, 'static_minimap_surf'): self._build_static_minimap()
        mw = self.inventory_window.rect.width
        
        if not hasattr(self, 'minimap_rect'):
            self.minimap_rect = pygame.Rect(SCREEN_WIDTH - mw, SCREEN_HEIGHT - mw, mw, mw)
            
        mx, my = self.minimap_rect.x, self.minimap_rect.y
        surf = self.static_minimap_surf.copy()
        rx, ry = mw / MAP_WIDTH, mw / MAP_HEIGHT

        for m in self.monsters: pygame.draw.rect(surf, (255, 0, 0), (m.x * rx, m.y * ry, 2, 2))
        pygame.draw.circle(surf, (255, 255, 255), (int(self.player.x * rx), int(self.player.y * ry)), 3)
        pygame.draw.rect(surf, COLOR_UI_BORDER, (0, 0, mw, mw), 2)
        self.screen.blit(surf, (mx, my))

    def draw_dragged_item(self):
        if self.dragged_item:
            mx, my = pygame.mouse.get_pos()
            pygame.draw.circle(self.screen, self.dragged_item.item.color, (mx, my), 12)

    # --- MAIN RENDER ---

    def draw(self):
        self.screen.fill(COLOR_BG)
        ws = pygame.Surface((self.world_rect.width, self.world_rect.height))
        ws.fill(COLOR_WORLD_BG)

        sx = max(0, int(self.camera_x // TILE_SIZE))
        ex = min(MAP_WIDTH, int((self.camera_x + self.world_rect.width) // TILE_SIZE) + 2)
        sy = max(0, int(self.camera_y // TILE_SIZE))
        ey = min(MAP_HEIGHT, int((self.camera_y + self.world_rect.height) // TILE_SIZE) + 2)

        for y in range(sy, ey):
            for x in range(sx, ex):
                r = pygame.Rect(x * TILE_SIZE - self.camera_x, y * TILE_SIZE - self.camera_y, TILE_SIZE, TILE_SIZE)
                t = self.world_tiles[x][y]
                c = COLOR_BG
                if t == 4: c = COLOR_WALL
                elif t == 5: c = COLOR_FLOOR
                pygame.draw.rect(ws, c, r)
                pygame.draw.rect(ws, COLOR_GRID, r, 1)

        for c in self.chests:
            if sx <= c.x <= ex and sy <= c.y <= ey:
                pygame.draw.rect(ws, c.color, (c.x * TILE_SIZE - self.camera_x + 8, c.y * TILE_SIZE - self.camera_y + 8, 20, 20), border_radius=3)

        for m in self.monsters:
            if sx <= m.x <= ex and sy <= m.y <= ey:
                pygame.draw.circle(ws, m.color, (int(m.x * TILE_SIZE - self.camera_x + 18), int(m.y * TILE_SIZE - self.camera_y + 18)), 12)

        for g in self.guards:
            if sx <= g.x <= ex and sy <= g.y <= ey:
                pygame.draw.rect(ws, g.color, (g.x * TILE_SIZE - self.camera_x + 6, g.y * TILE_SIZE - self.camera_y + 6, 24, 24), border_radius=6)

        pygame.draw.rect(ws, self.player.color, (self.player.x * TILE_SIZE - self.camera_x + 4, self.player.y * TILE_SIZE - self.camera_y + 4, 28, 28), border_radius=4)

        for dn in self.damage_numbers:
            ws.blit(self.font.render(str(dn["amount"]), True, dn["color"]), (dn["x"] - self.camera_x, dn["y"] - self.camera_y))

        self.screen.blit(ws, self.world_rect.topleft)
        self.draw_shop_ui()

        if self.chest_loot_popup: self.chest_loot_popup.draw()

        self.status_window.draw(self.screen, self.draw_status_content)
        self.equipment_window.draw(self.screen, self.draw_equipment_content)
        self.skills_window.draw(self.screen, self.draw_skills_content)
        self.battle_view_window.draw(self.screen, self.battle_view_window.draw_content)
        self.inventory_window.draw(self.screen, self.draw_inventory_content)
        self.console_window.draw(self.screen, self.draw_console_content)
        
        self.draw_minimap()
        self.draw_world_tooltips()
        self.draw_universal_item_tooltip()
        self.draw_dragged_item()

        if self.confirmation_popup.active: self.confirmation_popup.draw(self.screen)
        if self.quantity_popup.active: self.quantity_popup.draw(self.screen)

        pygame.display.flip()

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()

if __name__ == "__main__":
    Game().run()
