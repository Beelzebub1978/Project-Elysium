# items.py

import random
from constants import QUALITIES, WEAPON_DATA, ARMOR_SETS_DATA, MAX_STACK

def roll_quality():
    r = random.uniform(0, 100)
    if r < 0.1:
        return random.choice(["Angelic", "Demonic"])
    if r < 1.0:
        return "Mythical"
    if r < 3.0:
        return "Legendary"
    if r < 10.0:
        return "Elite"
    if r < 30.0:
        return "Rare"
    if r < 60.0:
        return "Uncommon"
    return "Common"

ITEM_CATALOG = {
    "SM-HP": {"type": "H-Pots", "color": (255, 0, 0), "price": 1, "stats": {"heal": 100}, "desc": "Heals 100 HP over 10 seconds. (12s Global CD)", "use": "hp", "stackable": True},
    "MD-HP": {"type": "H-Pots", "color": (255, 0, 0), "price": 3, "stats": {"heal": 250}, "desc": "Heals 250 HP over 10 seconds. (12s Global CD)", "use": "hp", "stackable": True},
    "LG-HP": {"type": "H-Pots", "color": (255, 0, 0), "price": 6, "stats": {"heal": 500}, "desc": "Heals 500 HP over 10 seconds. (12s Global CD)", "use": "hp", "stackable": True},
    "SM-MP": {"type": "M-Pots", "color": (0, 0, 255), "price": 1, "stats": {"heal": 15}, "desc": "Restores 15 MP over 10 seconds. (12s Global CD)", "use": "mp", "stackable": True},
    "MD-MP": {"type": "M-Pots", "color": (0, 0, 255), "price": 2, "stats": {"heal": 45}, "desc": "Restores 45 MP over 10 seconds. (12s Global CD)", "use": "mp", "stackable": True},
    "LG-MP": {"type": "M-Pots", "color": (0, 0, 255), "price": 4, "stats": {"heal": 120}, "desc": "Restores 120 MP over 10 seconds. (12s Global CD)", "use": "mp", "stackable": True},
    "Bread": {"type": "Food", "color": (210, 180, 140), "price": 1, "stats": {"hp": 45}, "desc": "Restores 15 HP and 25 Satiety. (No CD)", "use": "food", "stackable": True}
}

WEAPON_TIER_LIST = []
ARMOR_TIER_LIST = []

# Populate Weapons
for cat, items in WEAPON_DATA.items():
    for tier_idx, item_data in enumerate(items):
        tier = tier_idx + 1
        name, stats, buy, sell, lore, recipe = item_data
        ITEM_CATALOG[name] = {
            "type": "Mainhand" if cat != "Shield" else "Offhand",
            "category": cat,
            "tier": tier,
            "stats": stats,
            "buy_price": buy,
            "sell_price": sell,
            "desc": lore,
            "recipe": recipe,
            "stackable": False
        }
        WEAPON_TIER_LIST.append((tier, name))

# Populate Armor Sets
for tier, set_name, base_hp, bonuses in ARMOR_SETS_DATA:
    pieces = ["Helmet", "Chest", "Legs", "Boots", "Gloves"]
    if tier >= 5:
        pieces.extend(["Ring", "Amulet"])
    if tier >= 8:
        pieces.append("Necklace")
        
    for piece in pieces:
        name = f"{set_name} {piece}"
        stats = {"hp": base_hp}
        buy = tier * 150
        sell = tier * 50
        recipe = {"Scrap": tier * 2, "Leather": tier} if tier < 5 else None
        lore = f"A piece of the legendary {set_name} set."
        ITEM_CATALOG[name] = {
            "type": piece,
            "category": "Armor",
            "tier": tier,
            "set": set_name,
            "stats": stats,
            "buy_price": buy,
            "sell_price": sell,
            "desc": lore,
            "recipe": recipe,
            "stackable": False
        }
        ARMOR_TIER_LIST.append((tier, name))

class ItemObj:
    def __init__(self, base_name, quality="Common"):
        self.base_name = base_name
        self.quality = quality
        data = ITEM_CATALOG[base_name]
        
        self.item_type = data.get("type", "Misc")
        self.category = data.get("category", "Consumable")
        self.tier = data.get("tier", 1)
        self.stackable = data.get("stackable", False)
        self.use = data.get("use", None)
        self.set_name = data.get("set", None)
        
        self.price = data.get("buy_price", 10)
        self.sell_price = data.get("sell_price", 5)
        self.desc = data.get("desc", "")
        self.color = QUALITIES[self.quality]["color"] if not self.stackable else (255,255,255)
        
        self.stats = {}
        if not self.stackable:
            mult = QUALITIES[self.quality]["stat_mult"]
            for k, v in data.get("stats", {}).items():
                self.stats[k] = int(v * mult) if isinstance(v, (int, float)) else v
            
            if self.quality in ["Angelic", "Demonic"]:
                self.name = f"{self.quality} {base_name}"
                if self.quality == "Angelic":
                    self.stats["holyDamage"] = self.tier * 15
                    self.stats["hp"] = self.stats.get("hp", 0) - int(self.tier * 10) # Curse penalty
                    self.desc += " Blessed by the divine. Drains mortal vitality."
                else:
                    self.stats["darkDamage"] = self.tier * 15
                    self.stats["hp"] = self.stats.get("hp", 0) - int(self.tier * 10) # Curse penalty
                    self.desc += " Corrupted by darkness. Feeds on the wielder's soul."
            elif self.quality != "Common":
                self.name = f"{self.quality} {base_name}"
            else:
                self.name = base_name
        else:
            self.name = base_name
            self.stats = data.get("stats", {}).copy()

class InventorySlot:
    def __init__(self, item=None, count=1):
        self.item = item
        self.count = count
        self.greyed_out = False if count > 0 else True

    def use_one(self):
        if self.count > 0:
            self.count -= 1
            if self.count <= 0:
                self.count = 0
                self.greyed_out = True
            return True
        return False
