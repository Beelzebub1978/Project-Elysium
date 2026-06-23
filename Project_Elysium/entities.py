# entities.py

import random
import math
from constants import *
from items import ItemObj, InventorySlot
from pathfinding import get_astar_path, get_dist

class AscensionLevelSystem:
    def __init__(self):
        self.ascension = 0
        self.level = 1
        self.base_life = 300
        self.base_damage = 5
        self.stat_multiplier = 1.0
        self.exp = 0
        self.max_ascensions = 5
        self.next_level_exp = self.get_exp_for_level(self.level)

    def get_exp_for_level(self, level):
        if self.ascension == 0:
            return 100 * level
        return int((100 * level) * (1.2 ** self.ascension))

    def gain_exp(self, amount):
        self.exp += amount
        leveled = False
        while self.exp >= self.next_level_exp:
            self.exp -= self.next_level_exp
            self.level += 1
            if (self.ascension == 0 and self.level > 100) or (self.ascension > 0 and self.level > 99):
                self.ascend()
            self.next_level_exp = self.get_exp_for_level(self.level)
            leveled = True
        return leveled

    def get_display_level(self):
        if self.ascension == 0:
            return str(self.level)
        return f"A{self.ascension}-{self.level:02d}"

    def get_current_stats(self):
        return {
            "life": int(self.base_life * self.stat_multiplier),
            "damage": int(self.base_damage * self.stat_multiplier)
        }

    def ascend(self):
        if self.ascension < self.max_ascensions:
            self.ascension += 1
            self.level = 1
            self.exp = 0
            self.next_level_exp = self.get_exp_for_level(self.level)
            # You can add additional ascension effects here

class Entity:
    def __init__(self, x, y, level_system, name, color):
        self.x = x
        self.y = y
        self.level_system = level_system
        self.name = name
        self.color = color

        stats = self.level_system.get_current_stats()
        self.hp = stats["life"]
        self.max_hp = stats["life"]
        self.atk = stats["damage"]

        self.critChance = 10
        self.critDamageMultiplier = 1.5
        self.attack_cooldown = 0
        self.path = []

    def update_stats(self):
        stats = self.level_system.get_current_stats()
        self.max_hp = stats["life"]
        if self.hp > self.max_hp:
            self.hp = self.max_hp
        self.atk = stats["damage"]

class Player(Entity):
    def __init__(self, x, y, name, color):
        self.level_system = AscensionLevelSystem()
        super().__init__(x, y, self.level_system, name, color)

        self.move_cooldown = 0
        self.auto_attack_enabled = False
        self.wander_enabled = False
        self.mp = 50
        self.max_mp = 50
        self.target = None
        self.gold = 500
        self.manual_target = False

        self.inventory = [None] * 120
        self.equipment = {}

        self.satiety = 100.0
        self.satiety_regen_timer = 0.0

        self.global_potion_cd = 0.0
        self.hp_hot_time = 0.0
        self.hp_hot_rate = 0.0
        self.mp_hot_time = 0.0
        self.mp_hot_rate = 0.0

    def update_stats(self):
        base = self.level_system.get_current_stats()
        equip_hp, equip_mp, equip_atk, equip_crit = 0, 0, 0, 0

        set_counts = {}

        for slot_obj in self.equipment.values():
            if slot_obj and slot_obj.item:
                i = slot_obj.item
                equip_hp += i.stats.get("hp", 0)
                equip_mp += i.stats.get("mp", 0)
                equip_atk += i.stats.get("atk", 0)
                equip_crit += i.stats.get("critChance", 0)

                if i.set_name:
                    set_counts[i.set_name] = set_counts.get(i.set_name, 0) + 1

        # Apply set bonuses
        for set_name, count in set_counts.items():
            for t_data in ARMOR_SETS_DATA:
                if t_data[1] == set_name:
                    bonuses = t_data[3]
                    for req, b_stats in bonuses.items():
                        if count >= req:
                            equip_hp += b_stats.get("hp", 0)
                            equip_mp += b_stats.get("mp", 0)
                            equip_atk += b_stats.get("atk", 0)
                            equip_crit += b_stats.get("critChance", 0)

        self.max_hp = base["life"] + equip_hp
        self.max_mp = 50 + equip_mp
        self.atk = base["damage"] + equip_atk
        self.critChance = 10 + equip_crit

        if self.hp > self.max_hp:
            self.hp = self.max_hp
        if self.mp > self.max_mp:
            self.mp = self.max_mp

    def gain_exp(self, amount):
        leveled = self.level_system.gain_exp(amount)
        self.update_stats()
        if leveled:
            self.hp = self.max_hp
            self.mp = self.max_mp
        return leveled

class Monster(Entity):
    def __init__(self, x, y, level_system, mtype):
        super().__init__(x, y, level_system, mtype["name"], mtype["color"])
        self.speed = mtype["speed"]
        self.exp_yield = max(10, level_system.level * 15)
        self.magical = mtype["magical"]
        self.base_dmg = mtype["dmg"] + (level_system.level * 1.5)
        self.type_data = mtype

        self.state = "IDLE"
        self.state_timer = random.uniform(1.0, 3.0)
        self.patrol_target = None
        self.move_timer = 0.0
        self.path_recalc_timer = 0.0

    def update_ai(self, dt, game):
        self.attack_cooldown = max(0, self.attack_cooldown - dt)
        self.move_timer = max(0, self.move_timer - dt)
        self.path_recalc_timer = max(0, self.path_recalc_timer - dt)

        player = game.player
        dist_to_player = get_dist((self.x, self.y), (player.x, player.y))

        if self.hp < self.max_hp * 0.20 and self.state != "FLEE":
            self.state = "FLEE"
            self.path = []

        if self.state == "IDLE":
            if dist_to_player < 8:
                self.state = "CHASE"
                self.path = []
            else:
                self.state_timer -= dt
                if self.state_timer <= 0:
                    self.state = "PATROL"
                    px = max(0, min(MAP_WIDTH - 1, self.x + random.randint(-8, 8)))
                    py = max(0, min(MAP_HEIGHT - 1, self.y + random.randint(-8, 8)))
                    if not game.is_tile_blocked(px, py, ignore=self, entity_type="monster"):
                        self.patrol_target = (px, py)
                        self.path = get_astar_path((self.x, self.y), self.patrol_target, game.build_path_obstacles(ignore_entities=[self], block_safezone=True), MAP_WIDTH, MAP_HEIGHT)
                    else:
                        self.state = "IDLE"
                        self.state_timer = 1.0

        elif self.state == "PATROL":
            if dist_to_player < 8:
                self.state = "CHASE"
                self.path = []
            else:
                if not self.path or (self.x, self.y) == self.patrol_target:
                    self.state = "IDLE"
                    self.state_timer = random.uniform(1.0, 3.0)
                else:
                    self._move_along_path(game)

        elif self.state == "CHASE":
            if dist_to_player > 12:
                self.state = "IDLE"
                self.path = []
                self.state_timer = 1.0
            elif dist_to_player <= 1.5:
                self.state = "ATTACK"
                self.path = []
            else:
                if self.path_recalc_timer <= 0:
                    self.path = get_astar_path((self.x, self.y), (player.x, player.y), game.build_path_obstacles(ignore_entities=[self, player], block_safezone=True), MAP_WIDTH, MAP_HEIGHT)
                    self.path_recalc_timer = 0.5
                self._move_along_path(game)

        elif self.state == "ATTACK":
            if dist_to_player > 1.5:
                self.state = "CHASE"
            else:
                if self.attack_cooldown <= 0:
                    game.attack(self, player, "magic" if self.magical else "melee")
                    self.attack_cooldown = MONSTER_ATTACK_COOLDOWN

        elif self.state == "FLEE":
            if dist_to_player > 10:
                self.state = "IDLE"
                self.state_timer = 2.0
            else:
                if self.path_recalc_timer <= 0:
                    dx, dy = self.x - player.x, self.y - player.y
                    mag = max(1.0, get_dist((0, 0), (dx, dy)))
                    fx = int(self.x + (dx / mag) * 5)
                    fy = int(self.y + (dy / mag) * 5)
                    fx = max(0, min(MAP_WIDTH - 1, fx))
                    fy = max(0, min(MAP_HEIGHT - 1, fy))

                    if not game.is_tile_blocked(fx, fy, ignore=self, entity_type="monster"):
                        self.path = get_astar_path((self.x, self.y), (fx, fy), game.build_path_obstacles(ignore_entities=[self], block_safezone=True), MAP_WIDTH, MAP_HEIGHT)
                    self.path_recalc_timer = 1.0
                self._move_along_path(game)

    def _move_along_path(self, game):
        if self.path and self.move_timer <= 0:
            nxt = self.path[0]
            if not game.is_tile_blocked(nxt[0], nxt[1], ignore=self, entity_type="monster"):
                self.x, self.y = nxt[0], nxt[1]
                self.path.pop(0)
                self.move_timer = 0.4 / max(0.1, self.speed)
            else:
                self.path = []
                self.path_recalc_timer = 0

class Guard(Entity):
    def __init__(self, x, y, patrol_pts, game):
        ls = AscensionLevelSystem()
        super().__init__(x, y, ls, "Town Guard", COLOR_GUARD)
        self.hp = 10000
        self.max_hp = 10000
        self.atk = 100
        self.regen_timer = 120.0
        self.patrol_pts = patrol_pts
        self.patrol_idx = 0
        self.game = game
        self.move_timer = 0.0
        self.path = []
        self.target = None
        self.town_center = (MAP_WIDTH // 2, MAP_HEIGHT // 2)
        self.max_patrol_distance = TOWN_RADIUS + 4

    def update_ai(self, dt):
        self.regen_timer -= dt
        if self.regen_timer <= 0:
            self.hp = min(self.max_hp, self.hp + 1500)
            self.regen_timer = 120.0

        self.attack_cooldown -= dt
        self.move_timer -= dt

        def within_patrol_range(pt):
            cx, cy = self.town_center
            dist = math.sqrt((pt[0] - cx) ** 2 + (pt[1] - cy) ** 2)
            return dist <= self.max_patrol_distance

        self.patrol_pts = [pt for pt in self.patrol_pts if within_patrol_range(pt)]

        closest_m = None
        c_dist = 999
        for m in self.game.monsters:
            d = get_dist((self.x, self.y), (m.x, m.y))
            if d <= 8 and d < c_dist:
                c_dist = d
                closest_m = m

        if closest_m:
            self.target = closest_m
            if c_dist <= 1.5:
                self.path = []
                if self.attack_cooldown <= 0:
                    self.game.attack(self, closest_m, "melee")
                    self.attack_cooldown = 1.0
            else:
                if not self.path or self.move_timer <= 0:
                    self.path = get_astar_path((self.x, self.y), (closest_m.x, closest_m.y), self.game.build_path_obstacles(ignore_entities=[self, closest_m]), MAP_WIDTH, MAP_HEIGHT)
        else:
            self.target = None
            if not self.patrol_pts:
                return
            pt = self.patrol_pts[self.patrol_idx % len(self.patrol_pts)]
            if (self.x, self.y) == pt:
                self.patrol_idx = (self.patrol_idx + 1) % len(self.patrol_pts)
                pt = self.patrol_pts[self.patrol_idx]
                self.path = []

            if not self.path:
                self.path = get_astar_path((self.x, self.y), pt, self.game.build_path_obstacles(ignore_entities=[self]), MAP_WIDTH, MAP_HEIGHT)

        if self.path and self.move_timer <= 0:
            nxt = self.path[0]
            if not self.game.is_tile_blocked(nxt[0], nxt[1], ignore=self, entity_type="guard"):
                self.x, self.y = nxt[0], nxt[1]
                self.path.pop(0)
                self.move_timer = 0.3
            else:
                self.path = []

class Chest:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.color = COLOR_CHEST
        self.gold = random.randint(50, 500)
        self.contents = []

        # CHEST LOOT POOL: Tier 1 through 6 ONLY
        pool = [i for i in WEAPON_TIER_LIST + ARMOR_TIER_LIST if i[0] <= 6]
        if pool:
            for _ in range(random.randint(1, 3)):
                item_name = random.choice(pool)[1]
                self.contents.append({"item_obj": ItemObj(item_name, roll_quality()), "count": 1})

        potion_types = ["SM-HP", "MD-HP", "SM-MP", "MD-MP", "Bread"]
        for _ in range(random.randint(1, 3)):
            potion_name = random.choice(potion_types)
            self.contents.append({"item_obj": ItemObj(potion_name), "count": random.randint(1, 3)})

class ShopNPC:
    def __init__(self, x, y, shop_type, name, color):
        self.x = x
        self.y = y
        self.shop_type = shop_type
        self.name = name
        self.color = color
        self.inventory = []

class Proficiency:
    def __init__(self, name):
        self.name = name
        self.value = 0.0
    def grow(self, amount):
        self.value = min(1.0, self.value + amount)
