# constants.py
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
TILE_SIZE = 32

MAP_WIDTH = 160
MAP_HEIGHT = 160
TOWN_RADIUS = 14

MONSTER_ATTACK_COOLDOWN = 1.0
MAX_STACK = 99

# Colors
COLOR_BG = (20, 20, 25)
COLOR_PLAYER = (50, 200, 50)
COLOR_GUARD = (200, 200, 50)
COLOR_CHEST = (184, 134, 11)
COLOR_UI_BG = (18, 18, 22)
COLOR_UI_BORDER = (40, 40, 50)
COLOR_UI_HEADER = (30, 30, 40)
COLOR_SCROLLBAR_BG = (40, 40, 50)
COLOR_SCROLLBAR_THUMB = (80, 80, 100)

QUALITIES = {
    "Common": {"color": (255, 255, 255), "stat_mult": 1.0},
    "Uncommon": {"color": (50, 205, 50), "stat_mult": 1.1},
    "Rare": {"color": (65, 105, 225), "stat_mult": 1.25},
    "Elite": {"color": (138, 43, 226), "stat_mult": 1.5},
    "Legendary": {"color": (255, 140, 0), "stat_mult": 1.75},
    "Mythical": {"color": (255, 20, 147), "stat_mult": 2.0},
    "Angelic": {"color": (135, 206, 250), "stat_mult": 2.5},
    "Demonic": {"color": (178, 34, 34), "stat_mult": 2.5},
}

# Weapon Data: Category -> List of (Name, Stats, Buy, Sell, Lore, Recipe)
WEAPON_DATA = {
    "Sword": [
        ("Rusty Sword", {"atk": 5, "hp": 0, "critChance": 0}, 10, 5, "A worn-out blade.", None),
        ("Iron Sword", {"atk": 10, "hp": 0, "critChance": 1}, 50, 25, "Standard militia issue.", {"Scrap": 2}),
        ("Steel Longsword", {"atk": 18, "hp": 10, "critChance": 2}, 120, 60, "A reliable and sharp weapon.", {"Scrap": 5}),
        ("Silver Blade", {"atk": 28, "hp": 15, "critChance": 3}, 300, 150, "Gleams in the moonlight.", {"Scrap": 10}),
        ("Obsidian Edge", {"atk": 45, "hp": 25, "critChance": 5}, 800, 400, "Forged in volcanic fire.", {"Scrap": 20}),
        ("Mithril Cleaver", {"atk": 70, "hp": 40, "critChance": 7}, 2000, 1000, "Lightweight yet devastating.", {"Scrap": 50}),
        ("Celestial Sword", {"atk": 95, "hp": 60, "critChance": 10}, 5000, 2500, "Blessed by the heavens.", None),
        ("Demonic Blade", {"atk": 100, "hp": 50, "critChance": 12}, 5000, 2500, "Corrupted by dark forces.", None),
        ("Ethereal Saber", {"atk": 120, "hp": 80, "critChance": 15}, 10000, 5000, "A blade of pure energy.", None),
        ("Legendary Excalibur", {"atk": 150, "hp": 100, "critChance": 20}, 20000, 10000, "The legendary sword of kings.", None),
    ],
    "Shield": [
        ("Wooden Buckler", {"hp": 10, "atk": 0, "critChance": 0}, 15, 7, "Better than nothing.", None),
        ("Iron Shield", {"hp": 25, "atk": 0, "critChance": 0}, 60, 30, "A solid iron shield.", {"Scrap": 3}),
        ("Steel Kite Shield", {"hp": 50, "atk": 0, "critChance": 1}, 150, 75, "Used by royal guards.", {"Scrap": 8}),
        ("Aegis of Light", {"hp": 120, "atk": 5, "critChance": 2}, 1000, 500, "Blessed protection.", {"Scrap": 30}),
        ("Celestial Guard", {"hp": 200, "atk": 10, "critChance": 5}, 5000, 2500, "Shield of the celestial realm.", None),
        ("Demonic Barrier", {"hp": 180, "atk": 15, "critChance": 7}, 5000, 2500, "Shield forged in hellfire.", None),
        ("Ethereal Ward", {"hp": 250, "atk": 20, "critChance": 10}, 10000, 5000, "A ward of pure energy.", None),
        ("Legendary Bulwark", {"hp": 300, "atk": 25, "critChance": 15}, 20000, 10000, "The ultimate defense.", None),
    ]
}

# Armor Sets: (Tier, Name, Base_HP, Bonuses Dict)
# Lower tiers have basic sets (chest, pants, boots, gloves)
# Higher tiers have full sets (helmet, chest, pants, boots, gloves, amulet, 4 rings, cape, shield)
ARMOR_SETS_DATA = [
    (1, "Leather", 20, {2: {"hp": 10}, 4: {"hp": 25, "atk": 2}}),
    (2, "Ironclad", 50, {2: {"hp": 20}, 4: {"hp": 50, "atk": 5}}),
    (3, "Steelplate", 90, {2: {"hp": 40}, 4: {"hp": 80, "atk": 8}}),
    (4, "Shadow", 140, {2: {"hp": 60}, 4: {"hp": 100, "critChance": 5}}),
    (5, "Dragonfire", 200, {2: {"hp": 80}, 4: {"hp": 120, "atk": 15}, 6: {"critChance": 10}}),
    (6, "Celestial", 350, {2: {"hp": 150}, 4: {"hp": 250, "atk": 25}, 6: {"critChance": 15, "mp": 50}}),
    (7, "Ethereal", 500, {2: {"hp": 200}, 4: {"hp": 400, "atk": 40}, 6: {"critChance": 20, "mp": 100}, 8: {"atk": 50}}),
    (8, "Demonic", 600, {2: {"hp": 250}, 4: {"hp": 450, "atk": 45}, 6: {"critChance": 25, "mp": 120}, 8: {"atk": 60}, 10: {"critChance": 30}}),
    (9, "Legendary", 800, {2: {"hp": 300}, 4: {"hp": 600, "atk": 60}, 6: {"critChance": 30, "mp": 150}, 8: {"atk": 75}, 10: {"critChance": 40}}),
    (10, "Mythical", 1000, {2: {"hp": 400}, 4: {"hp": 800, "atk": 80}, 6: {"critChance": 40, "mp": 200}, 8: {"atk": 100}, 10: {"critChance": 50}}),
]

# Consumables beyond HP/MP potions
CONSUMABLES_DATA = {
    "Stamina Potion": {"type": "Consumable", "color": (255, 165, 0), "price": 5, "stats": {"stamina": 50}, "desc": "Restores 50 stamina over 10 seconds.", "use": "stamina", "stackable": True},
    "Antidote": {"type": "Consumable", "color": (0, 255, 0), "price": 8, "stats": {}, "desc": "Cures poison effects.", "use": "cure_poison", "stackable": True},
    "Elixir of Strength": {"type": "Consumable", "color": (255, 0, 255), "price": 15, "stats": {"atk": 10}, "desc": "Temporarily increases attack by 10.", "use": "buff_atk", "stackable": True},
}

# Vendor Types
VENDOR_TYPES = {
    "General Merchant": {"buys": ["Consumable", "Misc"], "sells": ["Consumable", "Misc"]},
    "Weapon Smith": {"buys": ["Mainhand", "Offhand"], "sells": ["Mainhand", "Offhand"]},
    "Armor Smith": {"buys": ["Armor"], "sells": ["Armor"]},
}
