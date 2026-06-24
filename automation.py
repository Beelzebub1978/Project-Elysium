# automation.py
import math
from pathfinding import get_dist, get_astar_path
from constants import MAP_WIDTH, MAP_HEIGHT, TOWN_RADIUS

class AFKManager:
    def __init__(self, game):
        self.game = game
        self.afk_enabled = False
        self.state = "HUNTING" # HUNTING, RETURNING, SELLING
        
        # Loot Filters
        self.filters = {
            "min_quality_idx": 0, # 0=Common, 1=Uncommon, etc.
            "loot_consumables": True,
            "loot_equipment": True,
            "sell_whitelist": [],
            "keep_whitelist": ["Legendary", "Mythical", "Celestial", "Demonic"]
        }
        self.qualities = ["Common", "Uncommon", "Rare", "Elite", "Legendary", "Mythical", "Angelic", "Demonic"]

    def update(self, dt):
        if not self.afk_enabled: return
        player = self.game.player
        town_center = (MAP_WIDTH // 2, MAP_HEIGHT // 2)

        # Emergency Check
        if player.hp < player.max_hp * 0.2:
            self.state = "RETURNING"
            
        # Inventory Full Check
        if all(slot is not None for slot in player.inventory[:12]):
            self.state = "RETURNING"

        if self.state == "RETURNING":
            if get_dist((player.x, player.y), town_center) < TOWN_RADIUS:
                self.state = "SELLING"
            else:
                self.move_towards(town_center, passive=True)
                
        elif self.state == "SELLING":
            # Auto-sell logic mapped to shops (abstracted for now)
            self.game.log("AFK Bot: Arrived in safe zone. Selling items...")
            self.game.player.hp = self.game.player.max_hp # Auto heal in town
            self.state = "HUNTING"
            
        elif self.state == "HUNTING":
            # 1. Check for Loot (Chests) first
            nearest_chest = None
            c_dist = 999
            for c in self.game.chests:
                d = get_dist((player.x, player.y), (c.x, c.y))
                if d < c_dist and d < 15:
                    c_dist, nearest_chest = d, c

            if nearest_chest:
                if c_dist <= 1.5:
                    self.auto_loot(nearest_chest)
                else:
                    self.move_towards((nearest_chest.x, nearest_chest.y), passive=False)
                return

            # 2. Combat Logic based on Combat Style
            nearest_m = None
            m_dist = 999
            for m in self.game.monsters:
                d = get_dist((player.x, player.y), (m.x, m.y))
                if d < m_dist and d < 15:
                    m_dist, nearest_m = d, m

            style = player.combat_style
            will_fight = False
            if nearest_m:
                if style == "Aggressive":
                    will_fight = True
                elif style == "Strategic" and (player.hp / player.max_hp > 0.4):
                    will_fight = True
                elif style == "Passive":
                    will_fight = (m_dist < 3) # Only fight if cornered

            if will_fight and nearest_m:
                if m_dist <= 1.5:
                    if player.attack_cooldown <= 0:
                        self.game.attack(player, nearest_m, "melee")
                        player.attack_cooldown = 1.0
                else:
                    self.move_towards((nearest_m.x, nearest_m.y), passive=False)
            else:
                # Wander randomly if no target
                if player.move_cooldown <= 0:
                    import random
                    player.x += random.choice([-1, 0, 1]) * 0.1
                    player.y += random.choice([-1, 0, 1]) * 0.1

    def move_towards(self, target, passive=False):
        player = self.game.player
        path = get_astar_path((player.x, player.y), target, self.game.build_path_obstacles(), MAP_WIDTH, MAP_HEIGHT)
        if path and len(path) > 0:
            nxt = path[0]
            player.x, player.y = nxt[0], nxt[1]

    def auto_loot(self, chest):
        self.game.player.gold += chest.gold
        chest.gold = 0
        for item_data in list(chest.contents):
            iobj = item_data["item_obj"]
            # Apply Filters
            q_idx = self.qualities.index(iobj.quality) if iobj.quality in self.qualities else 0
            if q_idx >= self.filters["min_quality_idx"]:
                if (iobj.category == "Consumable" and self.filters["loot_consumables"]) or \
                   (iobj.category != "Consumable" and self.filters["loot_equipment"]):
                    self.game.add_item_obj_to_inventory(iobj, item_data["count"])
        chest.contents.clear()
        if chest in self.game.chests: self.game.chests.remove(chest)
        self.game.log("AFK Bot auto-looted chest.")
