import pygame
import random
import math
import heapq
import json
import os
import sys
import time

# =========================
# Constants / Configuration
# =========================
SCREEN_WIDTH, SCREEN_HEIGHT = 1400, 960
FPS = 60
TILE_SIZE = 32
MAP_WIDTH, MAP_HEIGHT = 1500, 1500
SAVE_FILE = "savegame.json"
BACKUP_SAVE_FILE = "savegame_backup.json"
MAX_STACK = 500
AUTOSAVE_INTERVAL_SEC = 900 

COLOR_BG = (20, 20, 25)
COLOR_WORLD_BG = (20, 25, 20)
COLOR_VILLAGE_BG = (30, 40, 30)
COLOR_SAFEZONE_BORDER = (40, 50, 60)
COLOR_GRID = (30, 35, 30)
COLOR_OBSTACLE = (60, 60, 70)
COLOR_PLAYER = (50, 200, 50)
COLOR_CHEST = (255, 215, 0)
COLOR_GUARD = (0, 191, 255)

COLOR_UI_BG = (30, 30, 35)
COLOR_UI_BORDER = (60, 60, 70)
COLOR_UI_HEADER = (40, 40, 50)
COLOR_SCROLLBAR_BG = (40, 40, 45)
COLOR_SCROLLBAR_THUMB = (57, 255, 20)

NEON_GREEN = (57, 255, 20)
TANGERINE = (255, 140, 0)
COLOR_BUTTON_BG = (50, 50, 60)
COLOR_BUTTON_ON = (0, 120, 0)
COLOR_BUTTON_DISABLED = (70, 70, 70)
COLOR_BUTTON_TEXT = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)

COLOR_MP_BG = (100, 150, 255)
COLOR_FOOD_BG = (205, 179, 0)
COLOR_DAMAGE_RED = (255, 50, 50)
COLOR_DAMAGE_BLUE = (50, 150, 255)
COLOR_DAMAGE_PURPLE = (180, 50, 180)

COLOR_COBBLE = (85, 85, 90)
COLOR_LAVA = (255, 60, 0)
COLOR_CORRUPT_TREE = (40, 15, 25)
COLOR_WALL = (70, 50, 40)
COLOR_FLOOR = (110, 85, 65)
COLOR_MARBLE = (235, 235, 250)
COLOR_OBSIDIAN = (25, 10, 15)
COLOR_CRYSTAL_TREE = (120, 240, 255)
COLOR_SPIKE = (140, 0, 0)
COLOR_HOLY_WATER = (80, 180, 255)
COLOR_ANGELIC_GROUND = (170, 180, 150)

PLAYER_ATTACK_SPEED = 1.12
MONSTER_ATTACK_SPEED = 0.8
PLAYER_ATTACK_COOLDOWN = (1.0 / PLAYER_ATTACK_SPEED) *1.5
MONSTER_ATTACK_COOLDOWN = (1.0 / MONSTER_ATTACK_SPEED) *2.5

PLAYER_MELEE_RANGE = 1.5
PLAYER_RANGED_RANGE = 9.0
PLAYER_MAGIC_RANGE = 8.0
TOWN_RADIUS = 35.0

MONSTER_TYPES = [
    {"name": "Sludge Demon", "color": (100, 255, 100), "speed": 0.25, "dmg": 3, "magical": False},
    {"name": "Fallen Zealot", "color": (150, 150, 50), "speed": 0.3, "dmg": 6, "magical": False},
    {"name": "Void Wraith", "color": (100, 100, 255), "speed": 0.22, "dmg": 10, "magical": True},
]

# =========================
# Pathfinding & Logic
# =========================
def get_dist(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)

def heuristic(a, b):
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    return 1.0 * (dx + dy) + (1.414 - 2.0 * 1.0) * min(dx, dy)

def get_astar_path(start, goal, obstacles, width, height, max_steps=500):
    start = (int(start[0]), int(start[1]))
    goal = (int(goal[0]), int(goal[1]))
    if start == goal: return []
    neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    closed_set = set()
    came_from = {}
    gscore = {start: 0}
    fscore = {start: heuristic(start, goal)}
    open_heap = [(fscore[start], start)]
    steps = 0

    while open_heap:
        steps += 1
        if steps > max_steps: return []
        
        current = heapq.heappop(open_heap)[1]
        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path
            
        closed_set.add(current)
        for dx, dy in neighbors:
            nxt = (current[0] + dx, current[1] + dy)
            if not (0 <= nxt[0] < width and 0 <= nxt[1] < height): continue
            if nxt in obstacles or nxt in closed_set: continue
            if dx != 0 and dy != 0:
                if (current[0] + dx, current[1]) in obstacles or (current[0], current[1] + dy) in obstacles: continue
            
            move_cost = 1.414 if dx != 0 and dy != 0 else 1.0
            tentative_gscore = gscore[current] + move_cost
            if tentative_gscore < gscore.get(nxt, float("inf")):
                came_from[nxt] = current
                gscore[nxt] = tentative_gscore
                fscore[nxt] = tentative_gscore + heuristic(nxt, goal)
                heapq.heappush(open_heap, (fscore[nxt], nxt))
    return []

# =========================
# Item Quality Scaling
# =========================
QUALITIES = {
    "Common": {"stat_mult": 1.0, "req_mult": 1.0, "color": (200, 200, 200)},
    "Uncommon": {"stat_mult": 1.2, "req_mult": 1.1, "color": (50, 255, 50)},
    "Rare": {"stat_mult": 1.5, "req_mult": 1.2, "color": (50, 100, 255)},
    "Elite": {"stat_mult": 2.0, "req_mult": 1.5, "color": (180, 50, 255)},
    "Legendary": {"stat_mult": 3.0, "req_mult": 2.0, "color": (255, 150, 0)},
    "Mythical": {"stat_mult": 5.0, "req_mult": 3.0, "color": (255, 50, 50)},
    "Angelic": {"stat_mult": 8.0, "req_mult": 5.0, "color": (255, 255, 255), "bonus": "Holy"},
    "Demonic": {"stat_mult": 8.0, "req_mult": 5.0, "color": (100, 0, 0), "bonus": "Dark"}
}

def roll_quality():
    r = random.uniform(0, 100)
    if r < 0.1: return random.choice(["Angelic", "Demonic"])
    if r < 1.0: return "Mythical"
    if r < 3.0: return "Legendary"
    if r < 10.0: return "Elite"
    if r < 30.0: return "Rare"
    if r < 60.0: return "Uncommon"
    return "Common"

# =========================
# Item Data Dictionaries
# =========================
WEAPON_DATA = {
    "Sword": [
        ["Scrap-Iron Sword", {"atk": 8}, 50, 15, "Forged from the wreckage of the First Rapture.", {"Scrap": 3}],
        ["Militia Blade", {"atk": 15, "critChance": 2}, 150, 50, "Standard issue for survival camps.", {"Iron Ingot": 5}],
        ["Fractured Steel", {"atk": 25, "critChance": 5}, 350, 120, "The steel mirrors the broken reality around us.", {"Steel Ingot": 5, "Scrap": 2}],
        ["Inquisitor's Edge", {"atk": 40, "hp": 20}, 900, 300, "Used by the remaining human purists.", {"Steel Ingot": 10, "Holy Dust": 1}],
        ["Abyssal Cleaver", {"atk": 60, "mp": 10}, 2000, 700, "Smells faintly of sulfur and dried blood.", None],
        ["Void-Kissed Longsword", {"atk": 90, "critChance": 15}, 5000, 1500, "The blade occasionally blinks out of existence.", None],
        ["Seraphim's Tear", {"atk": 120, "holyDamage": 20}, 12000, 4000, "Forged from the crystallized tears of a weeping angel.", None],
        ["Nephalem's Fury", {"atk": 160, "darkDamage": 20}, 25000, 8000, "A blade capable of severing the ties between realms.", None],
        ["Apocalypse Bringer", {"atk": 220, "critChance": 25}, 50000, 15000, "Drawing this sword accelerates the end of days.", None],
        ["Reality's End", {"atk": 300, "atkSpeed": 10}, 100000, 30000, "A sword that slices through the fabric of the multiverse.", None]
    ],
    "Axe": [
        ["Rusted Hatchet", {"atk": 10}, 50, 15, "A survivalist's tool, dulled by bone.", {"Scrap": 3}],
        ["Raider's Axe", {"atk": 18, "critChance": 3}, 150, 50, "Brutal and heavy, perfect for breaking armor.", {"Iron Ingot": 5}],
        ["Blood-Stained Chopper", {"atk": 28, "critChance": 6}, 350, 120, "Never quite washes clean.", {"Steel Ingot": 5, "Scrap": 2}],
        ["Flesh-Rending Waraxe", {"atk": 45, "hp": 15}, 900, 300, "Designed to maximize suffering.", {"Steel Ingot": 10, "Dark Iron": 1}],
        ["Hellfire Axe", {"atk": 65, "fireDamage": 15}, 2000, 700, "The edge remains superheated indefinitely.", None],
        ["Soul-Cleaver", {"atk": 95, "critChance": 18}, 5000, 1500, "Each swing emits a faint scream.", None],
        ["Cherub's Downfall", {"atk": 125, "darkDamage": 22}, 12000, 4000, "Specifically weighted to sever angelic wings.", None],
        ["Titan's Ruin", {"atk": 170, "holyDamage": 22}, 25000, 8000, "Too heavy for a normal mortal to lift.", None],
        ["Goliath's Executioner", {"atk": 230, "critChance": 28}, 50000, 15000, "Once used to execute captured deities.", None],
        ["The Obliterator", {"atk": 320, "atkSpeed": -5}, 100000, 30000, "Leaves nothing but atomic dust in its wake.", None]
    ],
    "Mace": [
        ["Nailed Club", {"atk": 9}, 50, 15, "A stick with nails. Effective.", {"Wood": 3, "Scrap": 1}],
        ["Iron Flanged Mace", {"atk": 16, "hp": 5}, 150, 50, "Crushes skulls and helmets alike.", {"Iron Ingot": 6}],
        ["Bone-Crusher", {"atk": 26, "hp": 15}, 350, 120, "Fashioned from the femur of a lesser demon.", {"Bone": 5, "Iron Ingot": 2}],
        ["Cleric's Morningstar", {"atk": 42, "holyDamage": 10}, 900, 300, "Emits a faint, holy hum.", {"Steel Ingot": 8, "Holy Dust": 2}],
        ["Dread-Mace", {"atk": 62, "darkDamage": 10}, 2000, 700, "Strikes terror into the hearts of the pure.", None],
        ["Meteor Strike", {"atk": 92, "fireDamage": 20}, 5000, 1500, "Forged from a falling star that crushed a city.", None],
        ["Paladin's Judgment", {"atk": 122, "holyDamage": 30}, 12000, 4000, "A mace that radiates blinding light.", None],
        ["World-Shatterer", {"atk": 165, "critChance": 10}, 25000, 8000, "Vibrates with seismic energy.", None],
        ["Cataclysm Bludgeon", {"atk": 225, "atkSpeed": -10}, 50000, 15000, "A single blow can trigger a localized earthquake.", None],
        ["The God-Hammer", {"atk": 310, "hp": 500}, 100000, 30000, "Wielded by the creator before the universe fractured.", None]
    ],
    "Hammer": [
        ["Sledgehammer", {"atk": 11, "atkSpeed": -10}, 50, 15, "A heavy tool repurposed for war.", {"Wood": 2, "Iron Ingot": 4}],
        ["Forging Hammer", {"atk": 20, "atkSpeed": -10}, 150, 50, "Used to shape steel, now shapes faces.", {"Iron Ingot": 8}],
        ["Warhammer of the Wastes", {"atk": 32, "atkSpeed": -10}, 350, 120, "Covered in spikes and grim determination.", {"Steel Ingot": 6}],
        ["Demonic Maul", {"atk": 50, "darkDamage": 15, "atkSpeed": -10}, 900, 300, "Requires immense strength to swing.", {"Dark Iron": 8}],
        ["Thunder-Strike", {"atk": 75, "lightningDamage": 20, "atkSpeed": -10}, 2000, 700, "Crackles with trapped lightning.", None],
        ["Earth-Shaker", {"atk": 110, "atkSpeed": -10}, 5000, 1500, "Leaves craters wherever it lands.", None],
        ["Behemoth's Mallet", {"atk": 145, "hp": 100, "atkSpeed": -10}, 12000, 4000, "A massive weapon from a dead era.", None],
        ["Doom-Bringer", {"atk": 195, "darkDamage": 40, "atkSpeed": -10}, 25000, 8000, "Its impact sounds like the tolling of a death bell.", None],
        ["Star-Crusher", {"atk": 260, "fireDamage": 50, "atkSpeed": -10}, 50000, 15000, "Forged in the heart of a dying sun.", None],
        ["The Cosmic Anvil", {"atk": 350, "hp": 1000, "atkSpeed": -10}, 100000, 30000, "The tool used to forge the very stars.", None]
    ],
    "Shield": [
        ["Wooden Plank Shield", {"hp": 25}, 50, 15, "Barely holds together.", {"Wood": 4}],
        ["Reinforced Iron Buckler", {"hp": 55}, 150, 50, "Offers basic protection.", {"Iron Ingot": 4, "Wood": 2}],
        ["Steel Kite Shield", {"hp": 100}, 350, 120, "Standard military issue.", {"Steel Ingot": 5}],
        ["Aegis of the Fallen", {"hp": 180, "holyResist": 10}, 900, 300, "Belonged to a paladin who lost their faith.", {"Steel Ingot": 8, "Holy Dust": 1}],
        ["Demonic Bulwark", {"hp": 300, "darkResist": 10}, 2000, 700, "A shield that snarls when struck.", None],
        ["Void-Guard", {"hp": 500, "mp": 50}, 5000, 1500, "Absorbs impacts into an endless void.", None],
        ["Seraph's Wing", {"hp": 800, "holyResist": 25}, 12000, 4000, "A shield made from a petrified angelic wing.", None],
        ["Bastion of the Ancients", {"hp": 1200, "hpRegen": 5}, 25000, 8000, "Impenetrable by conventional means.", None],
        ["The Immovable Object", {"hp": 1800}, 50000, 15000, "When planted, nothing can move it.", None],
        ["Divine Intervention", {"hp": 3000, "holyResist": 50, "darkResist": 50}, 100000, 30000, "A shield that bends probability to protect its user.", None]
    ],
    "Staff": [
        ["Splintered Branch", {"atk": 3, "mp": 10}, 50, 15, "A piece of wood humming with weak magic.", {"Wood": 3}],
        ["Initiate's Staff", {"atk": 8, "mp": 25}, 150, 50, "A simple catalyst for aspiring mages.", {"Wood": 5, "Magic Dust": 1}],
        ["Arcane Pillar", {"atk": 16, "mp": 50}, 350, 120, "Carved with basic amplification runes.", {"Wood": 5, "Magic Dust": 3}],
        ["Soul-Catcher Staff", {"atk": 32, "mp": 90}, 900, 300, "The gem at the top traps wandering spirits.", {"Dark Iron": 3, "Soul Gem": 1}],
        ["Infernal Spire", {"atk": 55, "mp": 150, "fireDamage": 20}, 2000, 700, "Radiates an intense, unnatural heat.", None],
        ["Void-Walker's Rod", {"atk": 90, "mp": 250, "darkDamage": 30}, 5000, 1500, "Seems to pull light into itself.", None],
        ["Staff of the High Seraph", {"atk": 140, "mp": 400, "holyDamage": 50}, 12000, 4000, "Channels pure, blinding holy energy.", None],
        ["Reality-Bender's Staff", {"atk": 210, "mp": 600}, 25000, 8000, "Warps the space around the caster.", None],
        ["The Omega Scepter", {"atk": 310, "mp": 900}, 50000, 15000, "A staff that holds the power of the end.", None],
        ["Staff of the Creator", {"atk": 450, "mp": 1500}, 100000, 30000, "The implement used to speak the universe into being.", None]
    ],
    "Wand": [
        ["Crooked Twig", {"atk": 2, "mp": 5}, 50, 15, "Barely qualifies as a magical tool.", {"Wood": 1}],
        ["Polished Wand", {"atk": 5, "mp": 15}, 150, 50, "A small, elegant focus for minor spells.", {"Wood": 2, "Magic Dust": 1}],
        ["Crystal-Tipped Wand", {"atk": 12, "mp": 30}, 350, 120, "The crystal focuses energy into sharp bursts.", {"Wood": 2, "Crystal": 1}],
        ["Wand of the Damned", {"atk": 24, "mp": 55}, 900, 300, "Whispers curses to the user.", {"Bone": 2, "Soul Gem": 1}],
        ["Ember-Wand", {"atk": 42, "mp": 95, "fireDamage": 10}, 2000, 700, "Constantly smoldering, hot to the touch.", None],
        ["Wand of the Void", {"atk": 70, "mp": 160, "darkDamage": 20}, 5000, 1500, "Fires bolts of pure nothingness.", None],
        ["Angel's Breath", {"atk": 110, "mp": 250, "holyDamage": 30}, 12000, 4000, "A wand that smells of ozone and holy fire.", None],
        ["Wand of Illusions", {"atk": 165, "mp": 380}, 25000, 8000, "Makes reality blur and shift.", None],
        ["The Severing Wand", {"atk": 245, "mp": 550}, 50000, 15000, "Cuts through the metaphysical strands of the world.", None],
        ["Wand of Genesis", {"atk": 360, "mp": 850}, 100000, 30000, "Can write new laws of physics.", None]
    ],
    "Bow": [
        ["Frayed Shortbow", {"atk": 6}, 50, 15, "A flimsy bow made of dried wood and sinew.", {"Wood": 3, "String": 1}],
        ["Hunter's Bow", {"atk": 14, "critChance": 5}, 150, 50, "Used to hunt mutated beasts in the wastes.", {"Wood": 5, "String": 2}],
        ["Reinforced Longbow", {"atk": 24}, 350, 120, "Backed with iron for a heavier draw.", {"Wood": 5, "Iron Ingot": 2, "String": 2}],
        ["Bone-Sniper", {"atk": 38, "critChance": 10}, 900, 300, "Carved from the ribs of a giant demon.", {"Bone": 6, "String": 3}],
        ["Hellfire Bow", {"atk": 60, "fireDamage": 15}, 2000, 700, "Arrows fired from this bow ignite in mid-air.", None],
        ["Void-String Bow", {"atk": 95, "darkDamage": 20}, 5000, 1500, "The string is invisible to the naked eye.", None],
        ["Seraph's Longbow", {"atk": 140, "holyDamage": 30}, 12000, 4000, "Fires arrows of pure, blinding light.", None],
        ["Bow of the Eclipse", {"atk": 200, "critChance": 15}, 25000, 8000, "Arrows blot out the sun.", None],
        ["The World-Piercer", {"atk": 280, "atkSpeed": 10}, 50000, 15000, "Arrows ignore physical barriers.", None],
        ["Artemis' Wrath", {"atk": 380, "critChance": 25}, 100000, 30000, "The ultimate bow, wielding the power of the stars.", None]
    ],
    "Crossbow": [
        ["Rusty Crossbow", {"atk": 9, "atkSpeed": -15}, 50, 15, "Slow to reload, but hits hard.", {"Wood": 2, "Scrap": 3, "String": 1}],
        ["Iron Arbalest", {"atk": 19, "atkSpeed": -15}, 150, 50, "A heavy, reliable mechanical weapon.", {"Iron Ingot": 6, "Wood": 2, "String": 1}],
        ["Steel Repeater", {"atk": 32, "atkSpeed": -5}, 350, 120, "A modified crossbow for faster firing.", {"Steel Ingot": 6, "Wood": 2, "String": 2}],
        ["Demon-Bane Crossbow", {"atk": 50, "holyDamage": 15, "atkSpeed": -15}, 900, 300, "Fires heavy silver bolts to slay the unholy.", {"Steel Ingot": 8, "Holy Dust": 1, "String": 2}],
        ["Infernal Arbalest", {"atk": 78, "darkDamage": 20, "atkSpeed": -15}, 2000, 700, "The mechanism is driven by bound imp souls.", None],
        ["Void-Piercer", {"atk": 120, "critChance": 10, "atkSpeed": -15}, 5000, 1500, "Fires bolts that phase through dimensions.", None],
        ["Angel's Judgement", {"atk": 175, "holyDamage": 40, "atkSpeed": -15}, 12000, 4000, "A crossbow of divine retribution.", None],
        ["Doomsday Arbalest", {"atk": 245, "atkSpeed": -15}, 25000, 8000, "Each shot is a small cataclysm.", None],
        ["The Oblivion Engine", {"atk": 340, "critChance": 20, "atkSpeed": -15}, 50000, 15000, "A machine of pure destruction.", None],
        ["Crossbow of the Apocalypse", {"atk": 460, "atkSpeed": -15}, 100000, 30000, "The weapon that fires the final bolt.", None]
    ]
}

# Sets Configuration: Tier -> [Name, HP per piece, Set Bonuses (3, 5, 8 pieces)]
ARMOR_SETS_DATA = [
    [1, "Wasteland Drifter", 15, {3: {"hp": 30}, 5: {"hp": 80}}],
    [2, "Militia Guard", 35, {3: {"hp": 70}, 5: {"hp": 150, "atk": 5}}],
    [3, "Ironclad Defender", 75, {3: {"hp": 150}, 5: {"hp": 300, "atk": 15}}],
    [4, "Inquisitor's Zeal", 130, {3: {"hp": 250}, 5: {"hp": 500, "atk": 30, "mp": 50}}],
    [5, "Demonic Carapace", 220, {3: {"hp": 400}, 5: {"hp": 800, "atk": 50}, 7: {"hp": 1200, "atk": 100}}],
    [6, "Void-Touched", 350, {3: {"hp": 600}, 5: {"hp": 1200, "atk": 80}, 7: {"hp": 2000, "atk": 150}}],
    [7, "Seraphim's Grace", 550, {3: {"hp": 1000}, 5: {"hp": 2000, "atk": 130}, 7: {"hp": 3500, "atk": 250}}],
    [8, "Nephalem's Legacy", 850, {3: {"hp": 1500}, 5: {"hp": 3000, "atk": 200}, 8: {"hp": 5000, "atk": 400}}],
    [9, "Apocalyptic Aspect", 1300, {3: {"hp": 2500}, 5: {"hp": 5000, "atk": 350}, 8: {"hp": 8000, "atk": 700}}],
    [10, "Armor of the Creator", 2000, {3: {"hp": 4000}, 5: {"hp": 8000, "atk": 600}, 8: {"hp": 15000, "atk": 1200}}]
]

# Generate base item catalog entries dynamically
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
        if self.ascension == 0: return 100 * level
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
        if self.ascension == 0: return str(self.level)
        return f"A{self.ascension}-{self.level:02d}"

    def get_current_stats(self):
        return {
            "life": int(self.base_life * self.stat_multiplier),
            "damage": int(self.base_damage * self.stat_multiplier)
        }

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
        if self.hp > self.max_hp: self.hp = self.max_hp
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

        if self.hp > self.max_hp: self.hp = self.max_hp
        if self.mp > self.max_mp: self.mp = self.max_mp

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
                    mag = max(1.0, get_dist((0,0), (dx, dy)))
                    fx = int(self.x + (dx/mag)*5)
                    fy = int(self.y + (dy/mag)*5)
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
            dist = math.sqrt((pt[0] - cx)**2 + (pt[1] - cy)**2)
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

# =========================
# UI Classes
# =========================
class ChestLootPopup:
    def __init__(self, game, chest):
        self.game = game
        self.chest = chest
        self.width = 8 * TILE_SIZE
        self.height = 5 * TILE_SIZE
        self.rect = pygame.Rect(
            (SCREEN_WIDTH - self.width) // 2,
            (SCREEN_HEIGHT - self.height) // 2,
            self.width,
            self.height
        )
        self.content_rect = pygame.Rect(
            self.rect.x,
            self.rect.y,
            5 * TILE_SIZE,
            4 * TILE_SIZE
        )
        self.summary_rect = pygame.Rect(
            self.content_rect.right,
            self.rect.y,
            3 * TILE_SIZE,
            4 * TILE_SIZE
        )
        self.buttons_rect = pygame.Rect(
            self.rect.x,
            self.content_rect.bottom,
            8 * TILE_SIZE,
            TILE_SIZE
        )
        
        btn_width = (self.buttons_rect.width - 20) // 2
        btn_height = self.buttons_rect.height - 10
        self.btn_loot_gold = pygame.Rect(self.buttons_rect.x + 5, self.buttons_rect.y + 5, btn_width, btn_height)
        self.btn_loot_all = pygame.Rect(self.btn_loot_gold.right + 10, self.buttons_rect.y + 5, btn_width, btn_height)

        self.font = pygame.font.SysFont("Arial", 16, bold=True)
        self.tiny_font = pygame.font.SysFont("Arial", 12, bold=True)
        self.active = True
        self.hovered_index = None

    def draw(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.game.screen.blit(overlay, (0, 0))

        pygame.draw.rect(self.game.screen, (20, 20, 25), self.rect, border_radius=8)
        pygame.draw.rect(self.game.screen, (60, 60, 70), self.rect, 2, border_radius=8)

        pygame.draw.rect(self.game.screen, (30, 30, 35), self.content_rect, border_radius=6)
        pygame.draw.rect(self.game.screen, (25, 25, 30), self.summary_rect, border_radius=6)

        for idx, i_data in enumerate(self.chest.contents):
            x = self.content_rect.x + (idx % 5) * TILE_SIZE
            y = self.content_rect.y + (idx // 5) * TILE_SIZE
            rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(self.game.screen, (50, 50, 60), rect, border_radius=4)
            pygame.draw.rect(self.game.screen, (100, 100, 120), rect, 1, border_radius=4)
            
            # Simple icon rendering
            pygame.draw.circle(self.game.screen, i_data["item_obj"].color, rect.center, 8)
            
            if i_data["count"] > 1:
                count_surf = self.tiny_font.render(str(i_data["count"]), True, (255, 255, 255))
                self.game.screen.blit(count_surf, (rect.right - count_surf.get_width() - 2, rect.bottom - count_surf.get_height() - 2))
            
            mx, my = pygame.mouse.get_pos()
            if rect.collidepoint(mx, my): self.hovered_index = idx

        gold_text = self.font.render(f"Gold: {self.chest.gold}", True, (255, 215, 0))
        self.game.screen.blit(gold_text, (self.summary_rect.x + 10, self.summary_rect.y + 10))

        y_offset = self.summary_rect.y + 40
        for i_data in self.chest.contents:
            iobj = i_data["item_obj"]
            text = f"{iobj.name} x{i_data['count']} ({iobj.sell_price * i_data['count']}g)"
            txt_surf = self.tiny_font.render(text, True, iobj.color)
            self.game.screen.blit(txt_surf, (self.summary_rect.x + 5, y_offset))
            y_offset += 16

        c_turq = (64, 224, 208)
        c_lime = (50, 205, 50)
        
        pygame.draw.rect(self.game.screen, c_turq, self.btn_loot_gold, border_radius=6)
        pygame.draw.rect(self.game.screen, c_turq, self.btn_loot_all, border_radius=6)

        lg_txt = self.font.render("Loot Gold", True, c_lime)
        la_txt = self.font.render("Loot All", True, c_lime)

        self.game.screen.blit(lg_txt, lg_txt.get_rect(center=self.btn_loot_gold.center))
        self.game.screen.blit(la_txt, la_txt.get_rect(center=self.btn_loot_all.center))

        if self.hovered_index is not None and self.hovered_index < len(self.chest.contents):
            iobj = self.chest.contents[self.hovered_index]["item_obj"]
            self.game._draw_item_tooltip_from_obj(iobj, pygame.mouse.get_pos())

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.active = False
            return "close"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.btn_loot_gold.collidepoint((mx, my)):
                self.loot_gold()
                self.active = False
                return "close"
            elif self.btn_loot_all.collidepoint((mx, my)):
                self.loot_all()
                self.active = False
                return "close"
        return None

    def loot_gold(self):
        self.game.player.gold += self.chest.gold
        self.game.log(f"Looted {self.chest.gold} gold.")
        self.chest.gold = 0
        if not self.chest.contents: self.game.chests.remove(self.chest)

    def loot_all(self):
        self.loot_gold()
        for i_data in self.chest.contents:
            self.game.add_item_obj_to_inventory(i_data["item_obj"], i_data["count"])
        self.chest.contents.clear()
        self.game.chests.remove(self.chest)
        self.game.log("Looted all items.")

class UIWindow:
    def __init__(self, x, y, width, height, min_height=100, max_height=600, title="Window", collapsible=False, resizable=True, scrollable=True):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_height = min_height
        self.max_height = max_height
        self.title = title
        self.collapsible = collapsible
        self.collapsed = False
        self.resizable = resizable
        self.scrollable = scrollable
        self.expanded_height = height

        self.content_height = height
        self.scroll_offset = 0
        self.resize_bar_height = 6 if resizable else 0
        self.is_resizing = False
        self.resize_bar_rect = pygame.Rect(x, y + height - self.resize_bar_height, width, self.resize_bar_height)

        self.scrollbar_width = 12 if scrollable else 0
        self.scrollbar_rect = pygame.Rect(x + width - self.scrollbar_width, y + 20, self.scrollbar_width, height - 20 - self.resize_bar_height)
        self.scroll_thumb_rect = pygame.Rect(self.scrollbar_rect.x, self.scrollbar_rect.y, self.scrollbar_width, 50)
        self.dragging_scroll_thumb = False
        self.drag_offset_y = 0

        self.font = pygame.font.SysFont("Arial", 14, bold=True)
        self.toggle_button_rect = pygame.Rect(self.rect.right - 24, self.rect.y + 2, 20, 16)

    def update_resize_bar(self):
        if self.resizable:
            self.resize_bar_rect = pygame.Rect(self.rect.x, self.rect.bottom - self.resize_bar_height, self.rect.width, self.resize_bar_height)
        self.toggle_button_rect = pygame.Rect(self.rect.right - 24, self.rect.y + 2, 20, 16)

    def update_scrollbar(self):
        if not self.scrollable:
            self.scroll_thumb_rect = pygame.Rect(0, 0, 0, 0)
            self.scroll_offset = 0
            return

        self.scrollbar_rect = pygame.Rect(
            self.rect.right - self.scrollbar_width,
            self.rect.y + 20,
            self.scrollbar_width,
            self.rect.height - 20 - self.resize_bar_height
        )

        visible_h = self.rect.height - 20 - self.resize_bar_height
        if self.content_height > visible_h:
            thumb_height = max(30, int(self.scrollbar_rect.height * visible_h / max(1, self.content_height)))
            max_scroll = max(1, self.content_height - visible_h)
            thumb_y = self.scrollbar_rect.y + int(self.scroll_offset * (self.scrollbar_rect.height - thumb_height) / max_scroll)
            thumb_y = max(self.scrollbar_rect.y, min(thumb_y, self.scrollbar_rect.bottom - thumb_height))
            self.scroll_thumb_rect = pygame.Rect(self.scrollbar_rect.x, thumb_y, self.scrollbar_width, thumb_height)
        else:
            self.scroll_thumb_rect = pygame.Rect(0, 0, 0, 0)
            self.scroll_offset = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.collapsible and self.toggle_button_rect.collidepoint(event.pos):
                self.collapsed = not self.collapsed
                return True

            if not self.collapsed:
                if self.resizable and self.resize_bar_rect.collidepoint(event.pos):
                    self.is_resizing = True
                    self.resize_start_y = event.pos[1]
                    self.start_height = self.rect.height
                    return True

                if self.scrollable and self.scroll_thumb_rect.height > 0:
                    if self.scroll_thumb_rect.collidepoint(event.pos):
                        self.dragging_scroll_thumb = True
                        self.drag_offset_y = event.pos[1] - self.scroll_thumb_rect.y
                        return True

                    if self.scrollbar_rect.collidepoint(event.pos):
                        click_y = event.pos[1]
                        new_thumb_y = max(self.scrollbar_rect.y, min(click_y - self.scroll_thumb_rect.height // 2, self.scrollbar_rect.bottom - self.scroll_thumb_rect.height))
                        self.scroll_thumb_rect.y = new_thumb_y
                        visible_h = self.rect.height - 20 - self.resize_bar_height
                        max_scroll = max(1, self.content_height - visible_h)
                        self.scroll_offset = int((new_thumb_y - self.scrollbar_rect.y) * max_scroll / max(1, self.scrollbar_rect.height - self.scroll_thumb_rect.height))
                        return True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_resizing = False
            self.dragging_scroll_thumb = False

        elif event.type == pygame.MOUSEMOTION:
            if self.is_resizing and self.resizable:
                dy = event.pos[1] - self.resize_start_y
                new_height = max(self.min_height, min(self.max_height, self.start_height + dy))
                self.rect.height = new_height
                self.update_resize_bar()
                self.update_scrollbar()
                return True

            if self.dragging_scroll_thumb and self.scrollable:
                new_thumb_y = event.pos[1] - self.drag_offset_y
                new_thumb_y = max(self.scrollbar_rect.y, min(new_thumb_y, self.scrollbar_rect.bottom - self.scroll_thumb_rect.height))
                self.scroll_thumb_rect.y = new_thumb_y
                visible_h = self.rect.height - 20 - self.resize_bar_height
                max_scroll = max(1, self.content_height - visible_h)
                self.scroll_offset = int((new_thumb_y - self.scrollbar_rect.y) * max_scroll / max(1, self.scrollbar_rect.height - self.scroll_thumb_rect.height))
                return True

        elif event.type == pygame.MOUSEWHEEL:
            mx, my = pygame.mouse.get_pos()
            if self.rect.collidepoint(mx, my) and not self.collapsed and self.scrollable:
                visible_h = self.rect.height - 20 - self.resize_bar_height
                max_scroll = max(0, self.content_height - visible_h)
                self.scroll_offset = max(0, min(max_scroll, self.scroll_offset - event.y * 30))
                self.update_scrollbar()
                return True
        return False

    def draw(self, surface, draw_content_func):
        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_UI_BORDER, self.rect, 2, border_radius=6)

        header = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, 20)
        pygame.draw.rect(surface, COLOR_UI_HEADER, header, border_radius=6)
        title_surf = self.font.render(self.title, True, (200, 200, 200))
        surface.blit(title_surf, (self.rect.x + 8, self.rect.y + 2))

        if self.collapsible:
            txt = "-" if not self.collapsed else "+"
            btn_surf = self.font.render(txt, True, (200, 200, 200))
            pygame.draw.rect(surface, (60, 60, 80), self.toggle_button_rect, border_radius=4)
            surface.blit(btn_surf, btn_surf.get_rect(center=self.toggle_button_rect.center))

        visible_h = self.rect.height - 20 - self.resize_bar_height
        content_w = self.rect.width - self.scrollbar_width if self.scrollable and not self.collapsed else self.rect.width
        content_h = max(self.content_height, visible_h) if not self.collapsed else 20
        content_surface = pygame.Surface((content_w, content_h))
        content_surface.fill(COLOR_UI_BG)

        draw_content_func(content_surface)

        if not self.collapsed:
            visible_rect = pygame.Rect(0, self.scroll_offset, content_w, visible_h)
            surface.blit(content_surface, (self.rect.x, self.rect.y + 20), visible_rect)

            if self.scrollable and self.scroll_thumb_rect.height > 0:
                pygame.draw.rect(surface, COLOR_SCROLLBAR_BG, self.scrollbar_rect, border_radius=6)
                pygame.draw.rect(surface, COLOR_SCROLLBAR_THUMB, self.scroll_thumb_rect, border_radius=6)
        else:
            visible_rect = pygame.Rect(0, 0, content_w, 20)
            surface.blit(content_surface, (self.rect.x, self.rect.y + 20), visible_rect)

        if self.resizable and not self.collapsed:
            pygame.draw.rect(surface, COLOR_UI_BORDER, self.resize_bar_rect, border_radius=3)

class BattleViewWindow(UIWindow):
    def __init__(self, game, x, y, width, height):
        super().__init__(x, y, width, height, min_height=20, max_height=800, title="Battle View", collapsible=True, resizable=True, scrollable=True)
        self.game = game
        self.icon_size = 20

    def get_monsters_in_view(self):
        monsters = []
        min_x = self.game.camera_x // TILE_SIZE
        max_x = (self.game.camera_x + self.game.world_rect.width) // TILE_SIZE + 1
        min_y = self.game.camera_y // TILE_SIZE
        max_y = (self.game.camera_y + self.game.world_rect.height) // TILE_SIZE + 1
        
        for m in self.game.monsters:
            if min_x <= m.x <= max_x and min_y <= m.y <= max_y:
                monsters.append(m)
        return monsters

    def handle_event(self, event):
        if super().handle_event(event):
            return True

        if self.collapsed:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                header_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width - 30, 20)
                if header_rect.collidepoint(event.pos):
                    m_list = self.get_monsters_in_view()
                    if m_list:
                        self.game.player.target = m_list[0]
                        self.game.player.manual_target = True
                        return True
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            rx = event.pos[0] - self.rect.x
            ry = event.pos[1] - (self.rect.y + 20) + self.scroll_offset
            
            m_list = self.get_monsters_in_view()
            row_height = 24
            for i, m in enumerate(m_list):
                row_rect = pygame.Rect(0, i * row_height, self.rect.width - self.scrollbar_width, row_height)
                if row_rect.collidepoint(rx, ry):
                    self.game.player.target = m
                    self.game.player.manual_target = True
                    return True
        return False

    def draw_content(self, surface):
        m_list = self.get_monsters_in_view()
        surface.fill(COLOR_UI_BG)
        
        if self.collapsed:
            if m_list:
                m = m_list[0]
                color = m.color
                pygame.draw.circle(self.game.screen, color, (self.rect.x + 80, self.rect.y + 10), 6)
                
                bar_x = self.rect.x + 95
                bar_y = self.rect.y + 6
                bar_w = 100
                pygame.draw.rect(self.game.screen, (60,0,0), (bar_x, bar_y, bar_w, 8))
                r = m.hp / m.max_hp
                pygame.draw.rect(self.game.screen, (255,0,0), (bar_x, bar_y, int(bar_w * r), 8))
            self.content_height = 20
            return

        row_height = 24
        y = 0
        for m in m_list:
            pygame.draw.circle(surface, m.color, (12, y + 12), 8)
            
            txt = self.font.render(m.name, True, (200, 200, 200))
            surface.blit(txt, (25, y + 4))

            bar_x = 100
            bar_y = y + 8
            bar_w = surface.get_width() - bar_x - 10
            bar_h = 8
            
            r = m.hp / m.max_hp
            pygame.draw.rect(surface, (60, 0, 0), (bar_x, bar_y, bar_w, bar_h))
            pygame.draw.rect(surface, (255, 0, 0), (bar_x, bar_y, int(bar_w * r), bar_h))
            
            y += row_height
            
        self.content_height = max(y, 100)
        self.update_scrollbar()

class ConfirmationPopup:
    def __init__(self, game):
        self.game = game
        self.width = 430
        self.height = 190
        self.rect = pygame.Rect((SCREEN_WIDTH - self.width) // 2, (SCREEN_HEIGHT - self.height) // 2, self.width, self.height)
        self.font = pygame.font.SysFont("Arial", 20, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 14, bold=True)
        self.active = False

        self.btn_save_exit = pygame.Rect(self.rect.x + 35, self.rect.bottom - 75, 155, 42)
        self.btn_save_continue = pygame.Rect(self.rect.right - 190, self.rect.bottom - 75, 155, 42)

    def draw(self, surface):
        if not self.active: return
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=10)
        pygame.draw.rect(surface, COLOR_UI_BORDER, self.rect, 2, border_radius=10)

        title = self.font.render("System Menu", True, (255, 255, 255))
        surface.blit(title, title.get_rect(center=(self.rect.centerx, self.rect.y + 34)))

        pygame.draw.rect(surface, (0, 220, 0), self.btn_save_exit, border_radius=6)
        txt1 = self.small_font.render("Save and Exit", True, COLOR_BLACK)
        surface.blit(txt1, txt1.get_rect(center=self.btn_save_exit.center))

        pygame.draw.rect(surface, TANGERINE, self.btn_save_continue, border_radius=6)
        txt2 = self.small_font.render("Save and Continue", True, COLOR_BLACK)
        surface.blit(txt2, txt2.get_rect(center=self.btn_save_continue.center))

    def handle_event(self, event):
        if not self.active: return False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.active = False
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_save_exit.collidepoint(event.pos):
                self.game.save_game_to_disk()
                pygame.quit(); sys.exit()
            elif self.btn_save_continue.collidepoint(event.pos):
                self.game.save_game_to_disk()
                self.active = False
                return True
        return False

class QuantityPopup:
    def __init__(self, game):
        self.game = game
        self.item_obj = None
        self.width = 300
        self.height = 160
        self.rect = pygame.Rect((SCREEN_WIDTH - self.width) // 2, (SCREEN_HEIGHT - self.height) // 2, self.width, self.height)
        self.font = pygame.font.SysFont("Arial", 16, bold=True)
        self.slider_rect = pygame.Rect(self.rect.x + 30, self.rect.y + 80, 240, 16)
        self.slider_pos = 1 
        self.dragging = False
        self.active = False
        self.btn_accept = pygame.Rect(self.rect.x + 30, self.rect.bottom - 45, 100, 35)
        self.btn_cancel = pygame.Rect(self.rect.right - 130, self.rect.bottom - 45, 100, 35)

    def draw(self, surface):
        if not self.active: return
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, (100, 100, 100), self.rect, 2, border_radius=8)

        if self.item_obj:
            title = self.font.render(f"Buy {self.item_obj.name}", True, self.item_obj.color)
            surface.blit(title, (self.rect.x + 20, self.rect.y + 15))
            
            cost_text = self.font.render(f"Cost: {self.item_obj.price * self.slider_pos}g", True, (255, 215, 0))
            surface.blit(cost_text, (self.rect.x + 20, self.rect.y + 40))

        pygame.draw.rect(surface, (50, 50, 50), self.slider_rect, border_radius=4)
        fill_width = int((self.slider_pos / 100) * self.slider_rect.width)
        pygame.draw.rect(surface, (57, 255, 20), (self.slider_rect.x, self.slider_rect.y, fill_width, self.slider_rect.height), border_radius=4)
        
        qty_label = self.font.render(f"Qty: {self.slider_pos}", True, (255, 255, 255))
        surface.blit(qty_label, (self.slider_rect.right - 60, self.slider_rect.y - 22))

        knob_x = self.slider_rect.x + fill_width - 6
        pygame.draw.rect(surface, (255, 255, 255), (knob_x, self.slider_rect.y - 4, 12, self.slider_rect.height + 8), border_radius=6)

        pygame.draw.rect(surface, (34, 139, 34), self.btn_accept, border_radius=6)
        pygame.draw.rect(surface, (178, 34, 34), self.btn_cancel, border_radius=6)
        
        acc_txt = self.font.render("Accept", True, (0,0,0))
        can_txt = self.font.render("Cancel", True, (0,0,0))
        surface.blit(acc_txt, acc_txt.get_rect(center=self.btn_accept.center))
        surface.blit(can_txt, can_txt.get_rect(center=self.btn_cancel.center))

    def handle_event(self, event):
        if not self.active: return None
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.slider_rect.collidepoint(event.pos):
                self.dragging = True
                self.update_slider(event.pos[0])
            elif self.btn_accept.collidepoint(event.pos):
                if self.item_obj:
                    self.game.buy_item(self.item_obj, self.slider_pos)
                self.active = False
                return "close"
            elif self.btn_cancel.collidepoint(event.pos):
                self.active = False
                return "close"
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.update_slider(event.pos[0])
        return None

    def update_slider(self, mouse_x):
        rel_x = mouse_x - self.slider_rect.x
        self.slider_pos = max(1, min(100, int((rel_x / self.slider_rect.width) * 100)))

# =========================
# Game Class
# =========================
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Project Elysium")
        self.clock = pygame.time.Clock()
        self.time_seconds = 0.0
        
        self.combat_log = []

        self.font = pygame.font.SysFont("Arial", 14, bold=True)
        self.tiny_font = pygame.font.SysFont("Arial", 11, bold=True)
        self.tooltip_font = pygame.font.SysFont("Arial", 12)

        self.confirmation_popup = ConfirmationPopup(self)
        self.quantity_popup = QuantityPopup(self)

        left_width = 250
        right_width = 250
        bottom_height = 200

        self.status_window = UIWindow(0, 0, left_width, 90, min_height=90, max_height=90, title="Status", collapsible=False, resizable=False, scrollable=False)
        self.equipment_window = UIWindow(0, 90, left_width, 360, min_height=60, max_height=360, title="Equipment", collapsible=True, resizable=False, scrollable=False)
        
        skills_y = 90 + 360
        skills_h = SCREEN_HEIGHT - skills_y - bottom_height
        self.skills_window = UIWindow(0, skills_y, left_width, skills_h, min_height=20, max_height=800, title="Skills", collapsible=True, resizable=True, scrollable=True)
        
        self.console_window = UIWindow(left_width, SCREEN_HEIGHT - bottom_height, SCREEN_WIDTH - left_width - right_width, bottom_height, min_height=100, max_height=400, title="Console")

        self.battle_view_window = BattleViewWindow(self, SCREEN_WIDTH - right_width, right_width, right_width, 4 * TILE_SIZE)
        
        inv_slot_size = right_width // 6
        inv_max_h = (20 * inv_slot_size) + 26
        self.inventory_window = UIWindow(SCREEN_WIDTH - right_width, right_width + (4*TILE_SIZE), right_width, SCREEN_HEIGHT, min_height=60, max_height=inv_max_h, title="Inventory", collapsible=True, resizable=True, scrollable=True)

        self.windows = [
            self.status_window,
            self.equipment_window,
            self.skills_window,
            self.battle_view_window,
            self.inventory_window,
            self.console_window
        ]

        self.world_rect = pygame.Rect(
            left_width,
            0,
            SCREEN_WIDTH - left_width - right_width,
            SCREEN_HEIGHT - bottom_height
        )

        self.item_sprites = {}
        self.obstacles = set()
        self.safezone_tiles = set()
        self.npcs = []
        self.guards = []
        self.chests = []
        self.monsters = []
        self.active_shop = None
        self.shop_click_rects = []
        self.shop_close_rect = pygame.Rect(0, 0, 0, 0)
        self.chest_loot_popup = None

        self.dragged_item = None
        self.dragged_item_idx = None
        self.dragged_item_source = None

        self.world_tiles = [[0 for _ in range(MAP_HEIGHT)] for _ in range(MAP_WIDTH)]
        
        self.log("Generating 1500x1500 World... This may take a moment.")
        self._generate_map()
        self._setup_town_guards()

        spawn_x, spawn_y = MAP_WIDTH // 2, MAP_HEIGHT // 2
        self.player = Player(spawn_x, spawn_y, "Hero", COLOR_PLAYER)

        self.skills = [
            Proficiency("Magic Level"), Proficiency("Fishing"), Proficiency("Mining"),
            Proficiency("Woodcutting"), Proficiency("Cooking"), Proficiency("Crafting"),
            Proficiency("Smithing"), Proficiency("Alchemy"),
        ]

        self._spawn_monsters(1000)

        self.damage_numbers = []
        self.combat_log.extend([
            "Welcome to Project Elysium!",
            "Town Perimeter is guarded. Monsters cannot enter.",
            "Potions now heal over 10 seconds with a global 12s cooldown.",
            "Satiety controls passive healing. Eat food to restore Satiety!"
        ])
        
        self.camera_x = 0
        self.camera_y = 0

        self.equip_slot_order = [
            ["Mainhand", "Helmet", "Gloves", "H-Pots"],
            ["Offhand", "Chest", "Legs", "M-Pots"],
            ["Amulet", "Necklace", "Ring", "Boots"],
        ]

        self.player.equipment = {
            "H-Pots": InventorySlot(ItemObj("MD-HP"), 5),
            "Mainhand": InventorySlot(ItemObj("Scrap-Iron Sword", "Common"), 1)
        }
        
        self.player.inventory[0] = InventorySlot(ItemObj("Bread"), 15)
        self.player.inventory[1] = InventorySlot(ItemObj("SM-MP"), 10)
        self.player.inventory[2] = InventorySlot(ItemObj("LG-HP"), 2)

        self.player.update_stats()
        self.player.hp = self.player.max_hp
        self.player.mp = self.player.max_mp

        self._build_dynamic_sprites()

        self.menu_button_rect = pygame.Rect(0, 0, 0, 0)
        self.wander_button_rect = pygame.Rect(0, 0, 0, 0)
        self.slot_rects = {}
        self.inv_rects = []
        self.slider_rects = {}
        self.dragging_slider = None

        self.auto_use = {
            "H-Pots": {"enabled": False, "pct": 50},
            "M-Pots": {"enabled": False, "pct": 50},
            "Food": {"enabled": False, "pct": 80}
        }

        self.last_autosave_time = time.time()
        self.load_game()
        self.player.update_stats()
        self.log("Game initialized.")

    def _build_dynamic_sprites(self):
        for item_name, data in ITEM_CATALOG.items():
            surf = pygame.Surface((26, 26), pygame.SRCALPHA)
            if item_name in ["SM-HP", "MD-HP", "LG-HP"]:
                surf.fill((255, 0, 0))
                txt = self.tiny_font.render(item_name, True, COLOR_BLACK)
                surf.blit(txt, txt.get_rect(center=(13, 13)))
            elif item_name in ["SM-MP", "MD-MP", "LG-MP"]:
                surf.fill((0, 0, 255))
                txt = self.tiny_font.render(item_name, True, COLOR_BLACK)
                surf.blit(txt, txt.get_rect(center=(13, 13)))
            else:
                surf.fill(data.get("color", (255, 255, 255)) + (255,))
            self.item_sprites[item_name] = surf

    def _generate_map(self):
        cx, cy = MAP_WIDTH // 2, MAP_HEIGHT // 2
        
        for x in range(MAP_WIDTH):
            for y in range(MAP_HEIGHT):
                jitter = math.sin(x / 20.0) * 30 + math.cos(y / 15.0) * 20
                if x + y + jitter < MAP_WIDTH: 
                    if random.random() < 0.02: self.world_tiles[x][y] = 8 
                    elif random.random() < 0.005: self.world_tiles[x][y] = 6 
                    elif random.random() < 0.01: self.world_tiles[x][y] = 10 
                    else: self.world_tiles[x][y] = 11 
                else:
                    if random.random() < 0.02: self.world_tiles[x][y] = 3 
                    elif random.random() < 0.01: self.world_tiles[x][y] = 2 
                    elif random.random() < 0.005: self.world_tiles[x][y] = 9 
                    else: self.world_tiles[x][y] = 7 

        for _ in range(3000): 
            wx, wy = random.randint(10, MAP_WIDTH - 10), random.randint(10, MAP_HEIGHT - 10)
            is_angelic = wx + wy < MAP_WIDTH
            tile_type = 10 if is_angelic else 2 
            for _ in range(random.randint(20, 100)): 
                self.world_tiles[wx][wy] = tile_type
                self.obstacles.add((wx, wy))
                wx = max(0, min(MAP_WIDTH - 1, wx + random.choice([-1, 0, 1])))
                wy = max(0, min(MAP_HEIGHT - 1, wy + random.choice([-1, 0, 1])))
                
        TOWN_RAD = int(TOWN_RADIUS)
        for x in range(cx - TOWN_RAD, cx + TOWN_RAD + 1):
            for y in range(cy - TOWN_RAD, cy + TOWN_RAD + 1):
                dist = math.sqrt((x-cx)**2 + (y-cy)**2)
                if dist <= TOWN_RAD:
                    self.safezone_tiles.add((x, y))
                    self.world_tiles[x][y] = 1
                    if (x, y) in self.obstacles: self.obstacles.remove((x,y))

        for i in range(-TOWN_RAD, TOWN_RAD):
            self.world_tiles[cx + i][cy] = 1
            self.world_tiles[cx][cy + i] = 1
            self.world_tiles[cx + i][cy+1] = 1
            self.world_tiles[cx+1][cy + i] = 1
            self.world_tiles[cx + i][cy-1] = 1
            self.world_tiles[cx-1][cy + i] = 1
            
        shop_data = [
            (cx - 15, cy - 15, "Potions", (50, 200, 50), 10, 10),
            (cx + 5,  cy - 15, "Food",    (200, 200, 50), 10, 10),
            (cx - 15, cy + 5,  "Weapons", (200, 50, 50), 10, 10),
            (cx + 5,  cy + 5,  "Armor",   (50, 50, 200), 10, 10)
        ]
        
        for sx, sy, stype, color, w, h in shop_data:
            for bx in range(sx, sx + w):
                for by in range(sy, sy + h):
                    if bx == sx or bx == sx + w - 1 or by == sy or by == sy + h - 1:
                        if bx == sx + w // 2 and (by == sy + h - 1 or by == sy):
                            self.world_tiles[bx][by] = 5
                        elif by == sy + h // 2 and (bx == sx + w - 1 or bx == sx):
                            self.world_tiles[bx][by] = 5
                        else:
                            self.world_tiles[bx][by] = 4
                            self.obstacles.add((bx, by))
                    else:
                        self.world_tiles[bx][by] = 5
            
            npc = ShopNPC(sx + w//2, sy + h//2, stype, f"{stype} Merchant", color)
            self.npcs.append(npc)
            self.obstacles.add((npc.x, npc.y))

        for x in range(MAP_WIDTH):
            for y in range(MAP_HEIGHT):
                if (x, y) not in self.safezone_tiles and (x, y) not in self.obstacles:
                    if random.random() < 0.0005: 
                        self.chests.append(Chest(x, y))
                        self.obstacles.add((x, y))
                        
        self._populate_shops()

    def _setup_town_guards(self):
        cx, cy = MAP_WIDTH // 2, MAP_HEIGHT // 2
        r = int(TOWN_RADIUS)
        
        guard_placements = [
            (cx - 5, cy - r, [(cx - 20, cy - r), (cx + 20, cy - r)]),
            (cx + 5, cy - r, [(cx + 20, cy - r), (cx - 20, cy - r)]),
            (cx - 5, cy + r, [(cx - 20, cy + r), (cx + 20, cy + r)]),
            (cx + 5, cy + r, [(cx + 20, cy + r), (cx - 20, cy + r)]),
            (cx - r, cy - 5, [(cx - r, cy - 20), (cx - r, cy + 20)]),
            (cx - r, cy + 5, [(cx - r, cy + 20), (cx - r, cy - 20)]),
            (cx + r, cy - 5, [(cx + r, cy - 20), (cx + r, cy + 20)]),
            (cx + r, cy + 5, [(cx + r, cy + 20), (cx + r, cy - 20)])
        ]
        
        for gx, gy, pts in guard_placements:
            self.guards.append(Guard(gx, gy, pts, self))
            self.obstacles.add((gx, gy)) 

    def _populate_shops(self):
        for npc in self.npcs:
            if npc.shop_type == "Potions":
                npc.inventory = [ItemObj("SM-HP"), ItemObj("MD-HP"), ItemObj("LG-HP"), ItemObj("SM-MP"), ItemObj("MD-MP"), ItemObj("LG-MP")]
            elif npc.shop_type == "Food":
                npc.inventory = [ItemObj("Bread")]
            elif npc.shop_type == "Weapons":
                npc.inventory = [ItemObj("Scrap-Iron Sword", "Common"), ItemObj("Rusted Hatchet", "Common"), ItemObj("Nailed Club", "Common")]
            elif npc.shop_type == "Armor":
                npc.inventory = [ItemObj("Wasteland Drifter Helmet", "Common"), ItemObj("Wasteland Drifter Chest", "Common")]

    def _spawn_monsters(self, count):
        cx, cy = MAP_WIDTH // 2, MAP_HEIGHT // 2
        for _ in range(count * 5):
            if len(self.monsters) >= count: break
            mx, my = random.randint(0, MAP_WIDTH - 1), random.randint(0, MAP_HEIGHT - 1)
            if (mx, my) in self.safezone_tiles or self.is_tile_blocked(mx, my): continue

            ls = AscensionLevelSystem()
            ls.level = max(1, random.randint(1, 15))
            ls.base_life = 50 + ls.level * 20
            ls.base_damage = 5 + ls.level * 2
            ls.next_level_exp = ls.get_exp_for_level(ls.level)

            mtype = random.choice(MONSTER_TYPES)
            monster = Monster(mx, my, ls, mtype)
            monster.rarity = "Normal" if mtype["dmg"] < 8 else "Elite" if mtype["dmg"] < 15 else "Boss"
            self.monsters.append(monster)

    def is_tile_blocked(self, x, y, ignore=None, entity_type="player"):
        if not (0 <= x < MAP_WIDTH and 0 <= y < MAP_HEIGHT): return True
        if (x, y) in self.obstacles: return True
        
        if entity_type == "monster" and (x, y) in self.safezone_tiles:
            return True

        for m in self.monsters:
            if m is not ignore and m.x == x and m.y == y: return True
        for g in self.guards:
            if g is not ignore and g.x == x and g.y == y: return True
        for npc in self.npcs:
            if npc.x == x and npc.y == y: return True
        if self.player is not ignore and self.player.x == x and self.player.y == y: return True
        
        return False

    def build_path_obstacles(self, ignore_entities=None, block_safezone=False):
        obs = set(self.obstacles)
        if block_safezone:
            for pt in self.safezone_tiles:
                obs.add(pt)
        ignore = ignore_entities or []
        for m in self.monsters:
            if m not in ignore: obs.add((m.x, m.y))
        for g in self.guards:
            if g not in ignore: obs.add((g.x, g.y))
        for n in self.npcs: obs.add((n.x, n.y))
        if self.player not in ignore: obs.add((self.player.x, self.player.y))
        return obs

    def log(self, text):
        self.combat_log.append(text)
        if len(self.combat_log) > 120: self.combat_log.pop(0)

    def save_game_to_disk(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r", encoding="utf-8") as f:
                    backup_data = f.read()
                with open(BACKUP_SAVE_FILE, "w", encoding="utf-8") as bf:
                    bf.write(backup_data)
            except Exception as e:
                self.log(f"[SYSTEM] Backup failed: {e}")

        inv_data = []
        for slot in self.player.inventory:
            if slot and slot.item:
                if slot.item.stackable:
                    inv_data.append({"name": slot.item.name, "count": slot.count, "quality": "Common"})
                else:
                    inv_data.append({"name": slot.item.base_name, "count": slot.count, "quality": slot.item.quality})
            else:
                inv_data.append(None)
                
        eq_data = {}
        for k, slot in self.player.equipment.items():
            if slot and slot.item:
                if slot.item.stackable:
                    eq_data[k] = {"name": slot.item.name, "count": slot.count, "quality": "Common"}
                else:
                    eq_data[k] = {"name": slot.item.base_name, "count": slot.count, "quality": slot.item.quality}
            else:
                eq_data[k] = None

        data = {
            "player": {
                "x": self.player.x, "y": self.player.y, "hp": self.player.hp, "mp": self.player.mp, "gold": self.player.gold,
                "satiety": self.player.satiety,
                "level": self.player.level_system.level,
                "exp": self.player.level_system.exp,
                "ascension": self.player.level_system.ascension,
                "inventory": inv_data, "equipment": eq_data, "auto_use": self.auto_use
            }
        }
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            self.log("[SYSTEM] Game Saved successfully!")
        except Exception as e:
            self.log(f"[SYSTEM] Save Error: {e}")

    def load_game(self):
        if not os.path.exists(SAVE_FILE):
            self.log("[SYSTEM] No save file found. Starting fresh.")
            return

        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            p = data.get("player", {})
            self.player.x = p.get("x", self.player.x)
            self.player.y = p.get("y", self.player.y)
            self.player.gold = p.get("gold", self.player.gold)
            self.player.satiety = p.get("satiety", 100.0)
            
            self.player.level_system.level = p.get("level", 1)
            self.player.level_system.exp = p.get("exp", 0)
            self.player.level_system.ascension = p.get("ascension", 0)
            self.player.level_system.next_level_exp = self.player.level_system.get_exp_for_level(self.player.level_system.level)
            
            inv_data = p.get("inventory", [])
            self.player.inventory = [InventorySlot(ItemObj(d["name"], d.get("quality", "Common")), d["count"]) if d else None for d in inv_data]
            if len(self.player.inventory) < 120: self.player.inventory += [None]*(120-len(self.player.inventory))
            
            eq_data = p.get("equipment", {})
            for k, d in eq_data.items():
                if d: self.player.equipment[k] = InventorySlot(ItemObj(d["name"], d.get("quality", "Common")), d["count"])
                else: self.player.equipment[k] = None

            self.auto_use = p.get("auto_use", self.auto_use)
            self.player.update_stats()
            self.player.hp = p.get("hp", self.player.max_hp)
            self.player.mp = p.get("mp", self.player.max_mp)
            self.log("[SYSTEM] Game successfully loaded from save!")
        except Exception as e:
            self.log(f"[SYSTEM] Save corruption detected: {e}. Trying backup...")
            self.load_backup()

    def load_backup(self):
        if not os.path.exists(BACKUP_SAVE_FILE):
            self.log("[SYSTEM] No backup save found. Starting fresh.")
            return
            
        try:
            with open(BACKUP_SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            p = data.get("player", {})
            self.player.x = p.get("x", self.player.x)
            self.player.y = p.get("y", self.player.y)
            self.player.gold = p.get("gold", self.player.gold)
            self.player.satiety = p.get("satiety", 100.0)
            
            self.player.level_system.level = p.get("level", 1)
            self.player.level_system.exp = p.get("exp", 0)
            self.player.level_system.ascension = p.get("ascension", 0)
            self.player.level_system.next_level_exp = self.player.level_system.get_exp_for_level(self.player.level_system.level)

            inv_data = p.get("inventory", [])
            self.player.inventory = [InventorySlot(ItemObj(d["name"], d.get("quality", "Common")), d["count"]) if d else None for d in inv_data]
            if len(self.player.inventory) < 120: self.player.inventory += [None]*(120-len(self.player.inventory))
            
            eq_data = p.get("equipment", {})
            for k, d in eq_data.items():
                if d: self.player.equipment[k] = InventorySlot(ItemObj(d["name"], d.get("quality", "Common")), d["count"])
                else: self.player.equipment[k] = None

            self.auto_use = p.get("auto_use", self.auto_use)
            self.player.update_stats()
            self.player.hp = p.get("hp", self.player.max_hp)
            self.player.mp = p.get("mp", self.player.max_mp)
            self.log("[SYSTEM] Backup loaded successfully!")
        except Exception as e:
            self.log(f"[SYSTEM] Complete save failure: {e}.")

    def check_autosave(self):
        current_time = time.time()
        if current_time - self.last_autosave_time >= AUTOSAVE_INTERVAL_SEC:
            self.save_game_to_disk()
            self.last_autosave_time = current_time
            self.log("[SYSTEM] Auto-save triggered.")

    def add_item_obj_to_inventory(self, item_obj, count):
        if item_obj.stackable:
            for slot in self.player.inventory:
                if slot and slot.item.name == item_obj.name and slot.count < MAX_STACK:
                    available_space = MAX_STACK - slot.count
                    to_add = min(available_space, count)
                    slot.count += to_add
                    slot.greyed_out = False
                    count -= to_add
                    if count <= 0: return

        for i in range(len(self.player.inventory)):
            if self.player.inventory[i] is None:
                to_add = min(MAX_STACK, count) if item_obj.stackable else 1
                self.player.inventory[i] = InventorySlot(item_obj, to_add)
                count -= to_add
                if count <= 0: return

        if count > 0:
            self.log("Inventory full! Some items dropped.")
            
    def add_item_to_inventory(self, item_name, count):
        self.add_item_obj_to_inventory(ItemObj(item_name), count)

    def update_layout(self):
        right_w = self.inventory_window.rect.width
        right_x = SCREEN_WIDTH - right_w
        minimap_w = right_w
        minimap_y = 0
        
        self.minimap_rect = pygame.Rect(right_x, minimap_y, minimap_w, minimap_w)

        self.battle_view_window.rect.x = right_x
        self.battle_view_window.rect.y = minimap_y + minimap_w
        self.battle_view_window.rect.width = right_w
        
        if self.battle_view_window.collapsed:
            if self.battle_view_window.rect.height != 20:
                self.battle_view_window.expanded_height = self.battle_view_window.rect.height
                self.battle_view_window.rect.height = 20
        else:
            if self.battle_view_window.rect.height == 20:
                self.battle_view_window.rect.height = getattr(self.battle_view_window, "expanded_height", 4 * TILE_SIZE + 20)
            else:
                self.battle_view_window.expanded_height = self.battle_view_window.rect.height

        self.inventory_window.rect.x = right_x
        self.inventory_window.rect.top = self.battle_view_window.rect.bottom
        self.inventory_window.rect.width = right_w

        max_height = SCREEN_HEIGHT - self.inventory_window.rect.top
        if max_height < self.inventory_window.min_height:
            max_height = self.inventory_window.min_height

        self.inventory_window.rect.height = min(self.inventory_window.expanded_height, max_height)

        if self.inventory_window.collapsed:
            self.inventory_window.rect.height = 20

        self.inventory_window.title = f"Inventory (Gold: {int(self.player.gold)})"

        th = 60 if self.equipment_window.collapsed else 260
        if self.equipment_window.rect.height != th:
            df = th - self.equipment_window.rect.height
            self.equipment_window.rect.height = th
            self.skills_window.rect.height -= df
            if not self.skills_window.collapsed: 
                self.skills_window.expanded_height = self.skills_window.rect.height

        if self.skills_window.collapsed:
            if self.skills_window.rect.height != 20:
                self.skills_window.expanded_height = self.skills_window.rect.height
                self.skills_window.rect.height = 20
        else:
            if self.skills_window.rect.height == 20:
                self.skills_window.rect.height = getattr(self.skills_window, "expanded_height", 510)
            else: 
                self.skills_window.expanded_height = self.skills_window.rect.height

        cy = 0
        self.status_window.rect.y = cy; cy += self.status_window.rect.height
        self.equipment_window.rect.y = cy; cy += self.equipment_window.rect.height
        self.skills_window.rect.y = cy

        for w in self.windows:
            w.update_resize_bar()
            w.update_scrollbar()

    def buy_item(self, item_obj, qty):
        total_price = item_obj.price * qty
        if self.player.gold < total_price:
            self.log("Not enough gold!")
            return

        self.player.gold -= total_price
        if item_obj.stackable:
            self.add_item_to_inventory(item_obj.name, qty)
        else:
            for _ in range(qty):
                self.add_item_obj_to_inventory(ItemObj(item_obj.base_name, item_obj.quality), 1)
        self.log(f"Bought {qty}x {item_obj.name}.")

    def draw_status_content(self, s):
        s.fill(COLOR_UI_BG)
        bw, bh, x, y = s.get_width() - 40, 13, 20, 8

        r = self.player.hp / self.player.max_hp if self.player.max_hp > 0 else 0
        pygame.draw.rect(s, (100,0,0), (x,y,bw,bh))
        pygame.draw.rect(s, (255,0,0), (x,y,int(bw*r),bh))
        s.blit(self.tiny_font.render(f"HP: {int(self.player.hp)}/{self.player.max_hp}", True, COLOR_BLACK), (x+8, y))

        y += bh+2
        r = self.player.mp / self.player.max_mp if self.player.max_mp > 0 else 0
        pygame.draw.rect(s, COLOR_MP_BG, (x,y,bw,bh))
        pygame.draw.rect(s, (0,0,255), (x,y,int(bw*r),bh))
        s.blit(self.tiny_font.render(f"MP: {int(self.player.mp)}/{self.player.max_mp}", True, COLOR_BLACK), (x+8, y))

        y += bh+2
        r = self.player.satiety / 100.0
        pygame.draw.rect(s, COLOR_FOOD_BG, (x,y,bw,bh))
        pygame.draw.rect(s, (255,165,0), (x,y,int(bw*r),bh))
        s.blit(self.tiny_font.render(f"Satiety: {int(self.player.satiety)}/100", True, COLOR_BLACK), (x+8, y))

        y += bh+2
        ls = self.player.level_system
        r = ls.exp / max(1, ls.next_level_exp)
        pygame.draw.rect(s, (50,50,50), (x,y,bw,bh))
        pygame.draw.rect(s, (0,255,0), (x,y,int(bw*r),bh))
        s.blit(self.tiny_font.render(f"Level: {ls.get_display_level()} ({int(ls.exp)}/{ls.next_level_exp} {int(r*100)}%)", True, COLOR_BLACK), (x+8, y))
        
        y += bh+4
        if self.player.hp_hot_time > 0:
            s.blit(self.tiny_font.render(f"HP HoT: +{self.player.hp_hot_rate*10:.0f} total ({self.player.hp_hot_time:.1f}s left)", True, NEON_GREEN), (x, y))
            y += 12
        if self.player.mp_hot_time > 0:
            s.blit(self.tiny_font.render(f"MP HoT: +{self.player.mp_hot_rate*10:.0f} total ({self.player.mp_hot_time:.1f}s left)", True, (100, 200, 255)), (x, y))
            y += 12
        if self.player.global_potion_cd > 0:
            s.blit(self.tiny_font.render(f"Potion CD: {self.player.global_potion_cd:.1f}s", True, TANGERINE), (x, y))

    def draw_equipment_content(self, surface):
        surface.fill(COLOR_UI_BG)
        btn_h = 18

        if self.equipment_window.collapsed:
            total_w = surface.get_width() - 40
            btn_w = total_w // 2
            start_x = 20
            y_base = max(0, (20 - btn_h) // 2)
            button_positions = [("Menu", start_x, btn_w), ("Wander", start_x + btn_w + 10, btn_w)]
        else:
            btn_w = 60
            x_col4 = 10 + 4 * (36 + 12)
            y_base = 10 + (36 - btn_h) // 2
            button_positions = [("Menu", x_col4, btn_w), ("Wander", x_col4, btn_w)]

        for i, (name, x_pos, w) in enumerate(button_positions):
            if self.equipment_window.collapsed:
                rect = pygame.Rect(x_pos, y_base, w, btn_h)
            else:
                rect = pygame.Rect(x_pos, y_base + i * (36 + 29), w, btn_h)

            color = COLOR_BUTTON_BG
            if name == "Wander": color = COLOR_BUTTON_ON if self.player.wander_enabled else COLOR_BUTTON_BG

            pygame.draw.rect(surface, color, rect, border_radius=4)
            pygame.draw.rect(surface, (100, 100, 120), rect, 1, border_radius=4)
            txt = self.tiny_font.render(name, True, COLOR_BUTTON_TEXT)
            surface.blit(txt, txt.get_rect(center=rect.center))

            gr = rect.copy()
            gr.x += self.equipment_window.rect.x
            gr.y += self.equipment_window.rect.y + 20
            if not self.equipment_window.collapsed: gr.y -= self.equipment_window.scroll_offset

            if name == "Menu": self.menu_button_rect = gr
            elif name == "Wander": self.wander_button_rect = gr

        if self.equipment_window.collapsed: return

        slot_size = 36
        px, py, sx, sy = 12, 29, 10, 10
        self.slot_rects.clear(); self.slider_rects.clear()

        div_x = sx + 4 * (slot_size + px) - (px // 2) - 2 
        div_h = 3 * (slot_size + py) + slot_size
        
        cycle_duration = 4.0
        t = (self.time_seconds % cycle_duration) / cycle_duration
        if t < 0.5:
            r_col = int(255 * (1 - 2 * t))
            b_col = int(255 * (2 * t))
        else:
            t2 = t - 0.5
            r_col = int(255 * (2 * t2))
            b_col = int(255 * (1 - 2 * t2))
            
        pygame.draw.rect(surface, (r_col, 0, b_col), (div_x, sy, 5, div_h))

        for c, col_slots in enumerate(self.equip_slot_order):
            xx = sx + c * (slot_size + px)
            for r, s_name in enumerate(col_slots):
                yy = sy + r * (slot_size + py)
                rect = pygame.Rect(xx, yy, slot_size, slot_size)
                self.slot_rects[s_name] = rect

                pygame.draw.rect(surface, (50, 50, 60), rect, border_radius=6)
                pygame.draw.rect(surface, (100, 100, 120), rect, 2, border_radius=6)
                label = self.tiny_font.render(s_name, True, NEON_GREEN)
                surface.blit(label, label.get_rect(center=(rect.centerx, rect.bottom + 6)))

                slot_obj = self.player.equipment.get(s_name)
                if slot_obj and slot_obj.item and not slot_obj.greyed_out:
                    if not (self.dragged_item and self.dragged_item_source == s_name):
                        if slot_obj.item.stackable:
                            icon = self.item_sprites.get(slot_obj.item.name)
                        else:
                            icon = pygame.Surface((26, 26), pygame.SRCALPHA)
                            icon.fill(slot_obj.item.color + (255,))
                            
                        if icon:
                            surface.blit(icon, icon.get_rect(center=rect.center))
                        if slot_obj.item.stackable and slot_obj.count > 1:
                            count_txt = self.tiny_font.render(str(slot_obj.count), True, (255,255,255))
                            surface.blit(count_txt, (rect.right - count_txt.get_width()-2, rect.bottom - count_txt.get_height()-2))

                if s_name in ["H-Pots", "M-Pots", "Food"]:
                    sl_w, sl_h = 45, 12
                    sl_x, sl_y = xx, yy + slot_size + 14

                    pygame.draw.rect(surface, (40, 40, 50), (sl_x, sl_y, sl_w, sl_h), border_radius=3)
                    pct = self.auto_use[s_name]["pct"]
                    fill_w = int(sl_w * (pct / 100))
                    fill_color = NEON_GREEN if self.auto_use[s_name]["enabled"] else (100, 100, 100)
                    pygame.draw.rect(surface, fill_color, (sl_x, sl_y, fill_w, sl_h), border_radius=3)

                    txt_surf = self.tiny_font.render(f"{pct}%", True, COLOR_BLACK)
                    surface.blit(txt_surf, (sl_x + (sl_w - txt_surf.get_width()) // 2, sl_y + (sl_h - txt_surf.get_height()) // 2))

                    pygame.draw.rect(surface, (255, 255, 255), (sl_x + fill_w - 4, sl_y - 2, 8, sl_h + 4), border_radius=2)
                    self.slider_rects[s_name] = pygame.Rect(sl_x, sl_y - 5, sl_w, sl_h + 10)

    def draw_skills_content(self, surface):
        surface.fill(COLOR_UI_BG)
        y, px, bw, bh = 10, 10, surface.get_width() - 60, 10
        for skill in self.skills:
            surface.blit(self.tiny_font.render(skill.name, True, (200, 200, 200)), (px, y))
            pygame.draw.rect(surface, (20, 20, 30), (px, y + 16, bw, bh))
            pygame.draw.rect(surface, NEON_GREEN, (px, y + 16, int(bw * skill.value), bh))
            surface.blit(self.tiny_font.render(f"{int(skill.value * 100)}%", True, (255, 255, 255)), (px + bw + 8, y + 14))
            y += 36
        self.skills_window.content_height = y + 10
        self.skills_window.update_scrollbar()

    def draw_inventory_content(self, surface):
        surface.fill(COLOR_UI_BG)
        cols, rows = 6, 20
        slot_size = surface.get_width() // cols
        self.inv_rects.clear()

        for r in range(rows):
            for c in range(cols):
                rect = pygame.Rect(c * slot_size, r * slot_size, slot_size, slot_size)
                self.inv_rects.append((rect, r * cols + c))
                pygame.draw.rect(surface, (30, 30, 35), rect)
                pygame.draw.rect(surface, (60, 60, 70), rect, 1)

                idx = r * cols + c
                if idx < len(self.player.inventory):
                    slot = self.player.inventory[idx]
                    if slot and slot.item:
                        if not (self.dragged_item and self.dragged_item_source == "inv" and self.dragged_item_idx == idx):
                            if slot.item.stackable:
                                icon = self.item_sprites.get(slot.item.name)
                            else:
                                icon = pygame.Surface((26, 26), pygame.SRCALPHA)
                                icon.fill(slot.item.color + (255,))
                                
                            if icon:
                                if icon.get_width() > slot_size: icon = pygame.transform.scale(icon, (slot_size - 4, slot_size - 4))
                                if slot.greyed_out:
                                    grey_icon = icon.copy()
                                    grey_icon.fill((100, 100, 100, 150), special_flags=pygame.BLEND_RGBA_MULT)
                                    surface.blit(grey_icon, grey_icon.get_rect(center=rect.center))
                                else:
                                    surface.blit(icon, icon.get_rect(center=rect.center))
                                    if slot.item.stackable and slot.count > 1:
                                        ct = self.tiny_font.render(str(slot.count), True, (255,255,255))
                                        surface.blit(ct, (rect.right - ct.get_width() - 2, rect.bottom - ct.get_height() - 2))

        self.inventory_window.content_height = rows * slot_size
        self.inventory_window.update_scrollbar()

    def draw_console_content(self, surface):
        surface.fill(COLOR_UI_BG)
        y = 10
        line_height = 18
        self.console_window.content_height = max(self.console_window.rect.height, len(self.combat_log) * line_height + 20)
        self.console_window.update_scrollbar()
        for msg in self.combat_log:
            surface.blit(self.font.render(msg, True, (200, 220, 200)), (10, y))
            y += line_height

    def draw_shop_ui(self):
        if not self.active_shop: return
        w, h = 700, 520
        x = self.world_rect.x + (self.world_rect.width - w) // 2
        y = self.world_rect.y + (self.world_rect.height - h) // 2

        pygame.draw.rect(self.screen, COLOR_UI_BG, (x, y, w, h), border_radius=10)
        pygame.draw.rect(self.screen, COLOR_UI_BORDER, (x, y, w, h), 2, border_radius=10)

        self.screen.blit(self.font.render(self.active_shop.name, True, NEON_GREEN), (x + 20, y + 20))
        gold_surf = self.font.render(f"Your Gold: {int(self.player.gold)}", True, (255, 215, 0))
        self.screen.blit(gold_surf, (x + w // 2 - gold_surf.get_width() // 2, y + 20))

        self.shop_close_rect = pygame.Rect(x + w - 40, y + 15, 25, 25)
        pygame.draw.rect(self.screen, COLOR_DAMAGE_RED, self.shop_close_rect, border_radius=5)
        self.screen.blit(self.font.render("X", True, (255, 255, 255)), self.shop_close_rect.move(7, 3))

        pygame.draw.line(self.screen, COLOR_UI_BORDER, (x, y + 50), (x + w, y + 50), 2)
        pygame.draw.line(self.screen, COLOR_UI_BORDER, (x + w // 2, y + 50), (x + w // 2, y + h), 2)

        self.screen.blit(self.font.render("Shop Inventory (Buy)", True, (200, 200, 200)), (x + 20, y + 60))
        self.screen.blit(self.font.render("Your Inventory (Sell)", True, (200, 200, 200)), (x + w // 2 + 20, y + 60))

        self.shop_click_rects = []
        buy_y = y + 90
        for item_obj in self.active_shop.inventory[:7]:
            br = pygame.Rect(x + 20, buy_y, w // 2 - 40, 45)
            pygame.draw.rect(self.screen, (50, 50, 60), br, border_radius=5)
            
            if item_obj.stackable:
                icon = self.item_sprites.get(item_obj.name)
            else:
                icon = pygame.Surface((26, 26), pygame.SRCALPHA)
                icon.fill(item_obj.color + (255,))
            
            if icon: self.screen.blit(icon, (br.x + 10, br.y + 10))
            self.screen.blit(self.font.render(f"{item_obj.name} - {item_obj.price}g", True, item_obj.color), (br.x + 50, br.y + 14))
            self.shop_click_rects.append((br, item_obj, "buy"))
            buy_y += 55

        sell_y = y + 90
        sell_slots = [s for s in self.player.inventory if s and not s.greyed_out][:7]
        for slot in sell_slots:
            br = pygame.Rect(x + w // 2 + 20, sell_y, w // 2 - 40, 45)
            pygame.draw.rect(self.screen, (50, 50, 60), br, border_radius=5)
            
            if slot.item.stackable:
                icon = self.item_sprites.get(slot.item.name)
            else:
                icon = pygame.Surface((26, 26), pygame.SRCALPHA)
                icon.fill(slot.item.color + (255,))
                
            if icon: self.screen.blit(icon, (br.x + 10, br.y + 10))
            self.screen.blit(self.font.render(f"{slot.item.name} - {slot.item.sell_price}g", True, slot.item.color), (br.x + 50, br.y + 14))
            self.shop_click_rects.append((br, slot.item, "sell"))
            sell_y += 55

        mpos = pygame.mouse.get_pos()
        for br, item_obj, action in self.shop_click_rects:
            if br.collidepoint(mpos):
                self._draw_item_tooltip_from_obj(item_obj, mpos)
                break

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
            if self.tooltip_font.size(c + " " + w)[0] < 240: c = (c + " " + w).strip()
            else: dl.append(c); c = w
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
            rx, ry = mx - self.inventory_window.rect.x, my - (self.inventory_window.rect.y + 20) + self.inventory_window.scroll_offset
            for rect, idx in self.inv_rects:
                if rect.collidepoint((rx, ry)) and idx < len(self.player.inventory) and self.player.inventory[idx]:
                    hovered_item = self.player.inventory[idx].item
                    break

        if not hovered_item and self.equipment_window.rect.collidepoint((mx, my)) and not self.equipment_window.collapsed:
            rx, ry = mx - self.equipment_window.rect.x, my - (self.equipment_window.rect.y + 20) + self.equipment_window.scroll_offset
            for s_name, rect in self.slot_rects.items():
                if rect.collidepoint((rx, ry)) and self.player.equipment.get(s_name):
                    hovered_item = self.player.equipment[s_name].item
                    break

        if hovered_item: self._draw_item_tooltip_from_obj(hovered_item, (mx, my))

    def draw_world_tooltips(self):
        mx, my = pygame.mouse.get_pos()
        if not self.world_rect.collidepoint(mx, my) or self.active_shop or self.dragged_item or self.confirmation_popup.active or self.quantity_popup.active or self.chest_loot_popup:
            return

        wx = mx - self.world_rect.x + self.camera_x
        wy = my - self.world_rect.y + self.camera_y
        tx, ty = int(wx // TILE_SIZE), int(wy // TILE_SIZE)

        if self.player.x == tx and self.player.y == ty:
            lines = [
                f"Name: {self.player.name}",
                f"Level: {self.player.level_system.get_display_level()}",
                f"HP: {int(self.player.hp)}/{int(self.player.max_hp)}",
                f"MP: {int(self.player.mp)}/{int(self.player.max_mp)}",
                f"EXP: {int(self.player.level_system.exp)}/{self.player.level_system.next_level_exp}"
            ]
            colors = [NEON_GREEN] + [(220, 220, 220)] * (len(lines) - 1)
            self._render_tooltip_box(mx, my, lines, colors)
            return

        for g in self.guards:
            if g.x == tx and g.y == ty:
                lines = [
                    f"Name: {g.name}",
                    f"HP: {int(g.hp)}/{int(g.max_hp)}",
                    f"State: Guarding"
                ]
                colors = [COLOR_GUARD, (255, 200, 80), (220, 220, 220)]
                self._render_tooltip_box(mx, my, lines, colors)
                return

        for m in self.monsters:
            if m.x == tx and m.y == ty:
                lines = [
                    f"Name: {m.name}",
                    f"Rarity: {getattr(m, 'rarity', 'Normal')}",
                    f"Level: {m.level_system.get_display_level()}",
                    f"HP: {int(m.hp)}/{int(m.max_hp)}",
                    f"State: {m.state}"
                ]
                colors = [NEON_GREEN, (255, 200, 80), (220, 220, 220), (220, 220, 220), (150, 150, 255)]
                self._render_tooltip_box(mx, my, lines, colors)
                break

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
                if t == 1: c = COLOR_COBBLE
                elif t == 2: c = COLOR_LAVA
                elif t == 3: c = COLOR_CORRUPT_TREE
                elif t == 4: c = COLOR_WALL
                elif t == 5: c = COLOR_FLOOR
                elif t == 6: c = COLOR_MARBLE
                elif t == 7: c = COLOR_OBSIDIAN
                elif t == 8: c = COLOR_CRYSTAL_TREE
                elif t == 9: c = COLOR_SPIKE
                elif t == 10: c = COLOR_HOLY_WATER
                elif t == 11: c = COLOR_ANGELIC_GROUND
                self.static_minimap_surf.set_at((px, py), c)

    def draw_minimap(self):
        if not hasattr(self, 'static_minimap_surf'):
            self._build_static_minimap()

        mw = self.inventory_window.rect.width
        mx, my = self.minimap_rect.x, self.minimap_rect.y
        surf = self.static_minimap_surf.copy()

        rx, ry = mw / MAP_WIDTH, mw / MAP_HEIGHT

        for n in self.npcs: pygame.draw.rect(surf, (0, 255, 255), (n.x * rx, n.y * ry, 3, 3))
        for c in self.chests: pygame.draw.rect(surf, (255, 215, 0), (c.x * rx, c.y * ry, 3, 3))
        for m in self.monsters: pygame.draw.rect(surf, (255, 0, 0), (m.x * rx, m.y * ry, 2, 2))
        for g in self.guards: pygame.draw.rect(surf, COLOR_GUARD, (g.x * rx, g.y * ry, 2, 2))

        pygame.draw.circle(surf, (255, 255, 255), (int(self.player.x * rx), int(self.player.y * ry)), 3)
        pygame.draw.rect(surf, COLOR_UI_BORDER, (0, 0, mw, mw), 2)
        self.screen.blit(surf, (mx, my))

    def draw_dragged_item(self):
        if self.dragged_item:
            mx, my = pygame.mouse.get_pos()
            if self.dragged_item.item.stackable:
                icon = self.item_sprites.get(self.dragged_item.item.name)
            else:
                icon = pygame.Surface((26, 26), pygame.SRCALPHA)
                icon.fill(self.dragged_item.item.color + (255,))
            if icon:
                self.screen.blit(icon, icon.get_rect(center=(mx, my)))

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
                self.player.target = None; self.player.path = []; self.player.wander_enabled = False; self.player.manual_target = False
            else:
                self.log(f"{attacker.name} killed {defender.name}!")
                if attacker == self.player:
                    self.player.gold += random.randint(5, 20)
                    random.choice(self.skills).grow(0.01)
                    if self.player.gain_exp(getattr(defender, 'exp_yield', 10)): 
                        self.log(f"LEVEL UP! Now Level {self.player.level_system.get_display_level()}")
                        
                    # Monster Loot generation T1-10
                    pool = [i for i in WEAPON_TIER_LIST + ARMOR_TIER_LIST if i[0] <= defender.level_system.level]
                    if pool and random.random() < 0.3:
                        drop = random.choice(pool)[1]
                        self.add_item_obj_to_inventory(ItemObj(drop, roll_quality()), 1)
                        self.log(f"Looted: {drop}")
                        
                if defender in self.monsters: self.monsters.remove(defender)
                if defender in self.guards: self.guards.remove(defender)
                if self.player.target == defender: self.player.target = None; self.player.manual_target = False

    def try_player_attack(self, target):
        if not target or target not in self.monsters or self.player.attack_cooldown > 0: return False
        dist = get_dist((self.player.x, self.player.y), (target.x, target.y))
        
        w_slot = self.player.equipment.get("Mainhand")
        w_item = w_slot.item if w_slot and not w_slot.greyed_out else None

        if w_item:
            cat = w_item.category
            if cat in ["Bow", "Crossbow"]:
                if dist <= PLAYER_RANGED_RANGE: self.attack(self.player, target, "ranged"); self.player.attack_cooldown = PLAYER_ATTACK_COOLDOWN; return True
            elif cat in ["Staff", "Wand"]:
                if dist <= PLAYER_MAGIC_RANGE and self.player.mp >= 5:
                    self.player.mp -= 5; self.attack(self.player, target, "magic"); self.player.attack_cooldown = PLAYER_ATTACK_COOLDOWN; return True
            elif dist <= PLAYER_MELEE_RANGE:
                self.attack(self.player, target, "melee"); self.player.attack_cooldown = PLAYER_ATTACK_COOLDOWN; return True
        elif dist <= PLAYER_MELEE_RANGE:
            self.attack(self.player, target, "melee"); self.player.attack_cooldown = PLAYER_ATTACK_COOLDOWN; return True
        return False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: sys.exit()

            if self.confirmation_popup.active:
                self.confirmation_popup.handle_event(event)
                continue
            
            if self.quantity_popup.active:
                if self.quantity_popup.handle_event(event) == "close": pass
                continue

            if self.chest_loot_popup:
                if self.chest_loot_popup.handle_event(event) == "close":
                    self.chest_loot_popup = None
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e:
                    if self.active_shop: self.active_shop = None
                    else:
                        for chest in self.chests:
                            if get_dist((self.player.x, self.player.y), (chest.x, chest.y)) <= 1.5:
                                self.chest_loot_popup = ChestLootPopup(self, chest)
                                break
                        if not self.chest_loot_popup:
                            for n in self.npcs:
                                if get_dist((self.player.x, self.player.y), (n.x, n.y)) <= 2.0: self.active_shop = n; break
                elif event.key == pygame.K_ESCAPE:
                    self.confirmation_popup.active = True

            if self.active_shop and event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and self.shop_close_rect.collidepoint(event.pos):
                    self.active_shop = None
                    continue

                if event.button in [1, 3]:
                    for br, item, action in self.shop_click_rects:
                        if br.collidepoint(event.pos):
                            if action == "buy":
                                if event.button == 3 and (pygame.key.get_mods() & pygame.KMOD_SHIFT):
                                    self.quantity_popup.item_obj = item
                                    self.quantity_popup.active = True
                                    self.quantity_popup.slider_pos = 1
                                else:
                                    self.buy_item(item, 1)
                            elif action == "sell" and event.button == 1:
                                self.player.gold += item.sell_price
                                for idx, slot in enumerate(self.player.inventory):
                                    if slot and slot.item == item:
                                        self.player.inventory[idx] = None
                                        self.log(f"Sold {item.name}.")
                                        break
                            break
                    continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.active_shop and not self.dragged_item:
                if self.equipment_window.rect.collidepoint(event.pos) and not self.equipment_window.collapsed:
                    rx, ry = event.pos[0] - self.equipment_window.rect.x, event.pos[1] - (self.equipment_window.rect.y + 20) + self.equipment_window.scroll_offset
                    for s_name, s_rect in self.slider_rects.items():
                        if s_rect.collidepoint(rx, ry): self.dragging_slider = s_name; break
            
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1: self.dragging_slider = None
            if event.type == pygame.MOUSEMOTION and self.dragging_slider:
                rx = event.pos[0] - self.equipment_window.rect.x
                s_rect = self.slider_rects[self.dragging_slider]
                self.auto_use[self.dragging_slider]["pct"] = max(0, min(100, int(((rx - s_rect.x) / 45) * 100)))

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.active_shop and not self.dragged_item and not self.dragging_slider:
                if self.menu_button_rect.collidepoint(event.pos): self.confirmation_popup.active = True; continue
                if self.wander_button_rect.collidepoint(event.pos):
                    self.player.wander_enabled = not self.player.wander_enabled
                    if self.player.wander_enabled:
                        self.player.auto_attack_enabled = False; self.player.path = []; self.player.manual_target = False
                        self.log("Wander Enabled - Exploring Outside Town")
                    else: self.player.path = []; self.log("Wander Disabled")
                    continue

                if self.world_rect.collidepoint(event.pos):
                    tx, ty = int((event.pos[0] - self.world_rect.x + self.camera_x) // TILE_SIZE), int((event.pos[1] - self.world_rect.y + self.camera_y) // TILE_SIZE)
                    cm = next((m for m in self.monsters if m.x == tx and m.y == ty), None)
                    if cm:
                        self.player.target = cm; self.player.manual_target = True
                        p = get_astar_path((self.player.x, self.player.y), (cm.x, cm.y), self.build_path_obstacles(ignore_entities=[self.player, cm]), MAP_WIDTH, MAP_HEIGHT)
                        if p: p.pop(); self.player.path = p
                    else:
                        if not self.is_tile_blocked(tx, ty, ignore=self.player, entity_type="player"):
                            self.player.path = get_astar_path((self.player.x, self.player.y), (tx, ty), self.build_path_obstacles(ignore_entities=[self.player]), MAP_WIDTH, MAP_HEIGHT)
                            self.player.target = None; self.player.manual_target = False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3 and not self.active_shop:
                if self.equipment_window.rect.collidepoint(event.pos) and not self.equipment_window.collapsed:
                    rx, ry = event.pos[0] - self.equipment_window.rect.x, event.pos[1] - (self.equipment_window.rect.y + 20) + self.equipment_window.scroll_offset
                    for s_name in ["H-Pots", "M-Pots", "Food"]:
                        rect = self.slot_rects.get(s_name)
                        if rect and rect.collidepoint(rx, ry):
                            self.auto_use[s_name]["enabled"] = not self.auto_use[s_name]["enabled"]
                            self.log(f"Auto-use {s_name} toggled {'ON' if self.auto_use[s_name]['enabled'] else 'OFF'}.")
                            break
                if self.inventory_window.rect.collidepoint(event.pos) and not self.inventory_window.collapsed:
                    rx, ry = event.pos[0] - self.inventory_window.rect.x, event.pos[1] - (self.inventory_window.rect.y + 20) + self.inventory_window.scroll_offset
                    for rect, idx in self.inv_rects:
                        if rect.collidepoint(rx, ry) and idx < len(self.player.inventory) and self.player.inventory[idx]:
                            slot = self.player.inventory[idx]
                            if slot.item.use in ["hp", "mp", "food"] and not slot.greyed_out:
                                self.consume_potion_if_ready(slot.item, slot)
                            break

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.active_shop and not self.dragging_slider:
                if self.inventory_window.rect.collidepoint(event.pos) and not self.inventory_window.collapsed:
                    rx, ry = event.pos[0] - self.inventory_window.rect.x, event.pos[1] - (self.inventory_window.rect.y + 20) + self.inventory_window.scroll_offset
                    for rect, idx in self.inv_rects:
                        if rect.collidepoint(rx, ry) and idx < len(self.player.inventory) and self.player.inventory[idx]:
                            self.dragged_item = self.player.inventory[idx]
                            self.dragged_item_idx = idx
                            self.dragged_item_source = "inv"
                            break

                if not self.dragged_item and self.equipment_window.rect.collidepoint(event.pos) and not self.equipment_window.collapsed:
                    rx, ry = event.pos[0] - self.equipment_window.rect.x, event.pos[1] - (self.equipment_window.rect.y + 20) + self.equipment_window.scroll_offset
                    for s_name, rect in self.slot_rects.items():
                        if rect.collidepoint(rx, ry) and self.player.equipment.get(s_name):
                            self.dragged_item = self.player.equipment[s_name]
                            self.dragged_item_source = s_name
                            break

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragged_item:
                dropped = False
                if self.inventory_window.rect.collidepoint(event.pos) and not self.inventory_window.collapsed:
                    rx, ry = event.pos[0] - self.inventory_window.rect.x, event.pos[1] - (self.inventory_window.rect.y + 20) + self.inventory_window.scroll_offset
                    for rect, idx in self.inv_rects:
                        if rect.collidepoint(rx, ry) and idx < len(self.player.inventory):
                            target_slot = self.player.inventory[idx]
                            
                            if target_slot and target_slot.item.name == self.dragged_item.item.name and target_slot.item.stackable:
                                available = MAX_STACK - target_slot.count
                                to_add = min(available, self.dragged_item.count)
                                target_slot.count += to_add
                                target_slot.greyed_out = False
                                self.dragged_item.count -= to_add
                                
                                if self.dragged_item.count <= 0:
                                    if self.dragged_item_source == "inv":
                                        self.player.inventory[self.dragged_item_idx] = None
                                    else:
                                        self.player.equipment[self.dragged_item_source] = None
                                    self.dragged_item = None
                                dropped = True
                                self.player.update_stats()
                                break
                            
                            if self.dragged_item_source == "inv": self.player.inventory[self.dragged_item_idx] = None
                            else: self.player.equipment[self.dragged_item_source] = None
                            
                            swap = self.player.inventory[idx]
                            self.player.inventory[idx] = self.dragged_item
                            
                            if swap:
                                if self.dragged_item_source == "inv": self.player.inventory[self.dragged_item_idx] = swap
                                else:
                                    for e_idx in range(len(self.player.inventory)):
                                        if self.player.inventory[e_idx] is None: self.player.inventory[e_idx] = swap; break
                            self.player.update_stats()
                            dropped = True
                            break
                    if not dropped and self.dragged_item_source != "inv":
                        self.player.equipment[self.dragged_item_source] = None
                        for e_idx in range(len(self.player.inventory)):
                            if self.player.inventory[e_idx] is None: self.player.inventory[e_idx] = self.dragged_item; break
                        self.player.update_stats()
                        dropped = True

                if not dropped and self.equipment_window.rect.collidepoint(event.pos) and not self.equipment_window.collapsed:
                    rx, ry = event.pos[0] - self.equipment_window.rect.x, event.pos[1] - (self.equipment_window.rect.y + 20) + self.equipment_window.scroll_offset
                    for s_name, rect in self.slot_rects.items():
                        if rect.collidepoint(rx, ry):
                            if self.dragged_item.item.item_type == s_name:
                                if self.dragged_item_source == "inv": self.player.inventory[self.dragged_item_idx] = None
                                else: self.player.equipment[self.dragged_item_source] = None

                                swap = self.player.equipment.get(s_name)
                                self.player.equipment[s_name] = self.dragged_item
                                
                                if swap:
                                    if self.dragged_item_source == "inv": self.player.inventory[self.dragged_item_idx] = swap
                                    else: self.player.equipment[self.dragged_item_source] = swap
                                self.player.update_stats()
                                dropped = True
                            else: self.log(f"Cannot equip {self.dragged_item.item.name} there.")
                            break

                self.dragged_item = None

            for w in self.windows: w.handle_event(event)

    def update(self, dt):
        self.time_seconds += dt
        self.check_autosave()
        self.update_layout()
        if self.active_shop or self.confirmation_popup.active or self.quantity_popup.active or self.chest_loot_popup: return

        self.player.move_cooldown = max(0, self.player.move_cooldown - dt)
        self.player.attack_cooldown = max(0, self.player.attack_cooldown - dt)

        if self.player.global_potion_cd > 0: self.player.global_potion_cd = max(0, self.player.global_potion_cd - dt)
        if self.player.hp_hot_time > 0:
            self.player.hp = min(self.player.max_hp, self.player.hp + self.player.hp_hot_rate * dt)
            self.player.hp_hot_time -= dt
        if self.player.mp_hot_time > 0:
            self.player.mp = min(self.player.max_mp, self.player.mp + self.player.mp_hot_rate * dt)
            self.player.mp_hot_time -= dt

        self.auto_use_items()
        self.player.satiety = max(0.0, self.player.satiety - dt * 0.1)

        self.player.satiety_regen_timer += dt
        if self.player.satiety_regen_timer >= 15.0:
            self.player.satiety_regen_timer -= 15.0
            is_buffed = (self.player.hp_hot_time > 0 or self.player.mp_hot_time > 0)
            if not is_buffed and self.player.hp < self.player.max_hp:
                if self.player.satiety >= 75.0:
                    regen_amt = self.player.max_hp * 0.0008     
                elif self.player.satiety >= 25.0:
                    regen_amt = self.player.max_hp * 0.0005     
                elif self.player.satiety >= 5.0:
                    regen_amt = self.player.max_hp * 0.00005    
                else:
                    regen_amt = 0.0
                if regen_amt > 0:
                    self.player.hp = min(self.player.max_hp, self.player.hp + regen_amt)

        if self.player.wander_enabled:
            ce, cd = None, 9999
            for m in self.monsters:
                d = get_dist((self.player.x, self.player.y), (m.x, m.y))
                if d < 8 and d < cd: cd = d; ce = m
            if ce:
                self.player.target = ce
                if not self.try_player_attack(ce) and self.player.move_cooldown <= 0 and not self.player.path:
                    block_sz = not ((self.player.x, self.player.y) in self.safezone_tiles)
                    p = get_astar_path((self.player.x, self.player.y), (ce.x, ce.y), self.build_path_obstacles(ignore_entities=[self.player, ce], block_safezone=block_sz), MAP_WIDTH, MAP_HEIGHT)
                    if p: p.pop(); self.player.path = p
            else:
                if self.player.target not in self.monsters: self.player.target = None
                if not self.player.path and self.player.move_cooldown <= 0:
                    for _ in range(20):
                        nx = self.player.x + random.randint(-25, 25)
                        ny = self.player.y + random.randint(-25, 25)
                        if 0 <= nx < MAP_WIDTH and 0 <= ny < MAP_HEIGHT and (nx, ny) not in self.safezone_tiles:
                            if not self.is_tile_blocked(nx, ny, ignore=self.player):
                                block_sz = not ((self.player.x, self.player.y) in self.safezone_tiles)
                                self.player.path = get_astar_path((self.player.x, self.player.y), (nx, ny), self.build_path_obstacles(ignore_entities=[self.player], block_safezone=block_sz), MAP_WIDTH, MAP_HEIGHT)
                                if self.player.path: break

        elif self.player.auto_attack_enabled:
            if self.player.target not in self.monsters:
                ne, nd = None, 9999
                for m in self.monsters:
                    d = get_dist((self.player.x, self.player.y), (m.x, m.y))
                    if d < 8 and d < nd: nd = d; ne = m
                self.player.target = ne
            if self.player.target:
                if not self.try_player_attack(self.player.target) and self.player.move_cooldown <= 0 and not self.player.path:
                    p = get_astar_path((self.player.x, self.player.y), (self.player.target.x, self.player.target.y), self.build_path_obstacles(ignore_entities=[self.player, self.player.target]), MAP_WIDTH, MAP_HEIGHT)
                    if p: p.pop(); self.player.path = p
        elif self.player.manual_target and self.player.target in self.monsters:
            self.try_player_attack(self.player.target)

        if self.player.path and self.player.move_cooldown <= 0:
            nxt = self.player.path[0]
            if not self.is_tile_blocked(nxt[0], nxt[1], ignore=self.player, entity_type="player"):
                self.player.x, self.player.y = nxt; self.player.path.pop(0); self.player.move_cooldown = 0.15
            else: self.player.path = []

        keys = pygame.key.get_pressed()
        if self.player.move_cooldown <= 0:
            dx = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            dy = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            if dx != 0 or dy != 0:
                nx, ny = self.player.x + dx, self.player.y + dy
                if not self.is_tile_blocked(nx, ny, ignore=self.player, entity_type="player"):
                    self.player.x, self.player.y = nx, ny; self.player.move_cooldown = 0.15
                    self.player.path = []; self.player.manual_target = False; self.player.wander_enabled = False

        for g in self.guards[:]: g.update_ai(dt)
        for m in self.monsters[:]: m.update_ai(dt, self)

        for dn in self.damage_numbers[:]:
            dn["elapsed"] += dt; dn["y"] -= 40 * dt
            if dn["elapsed"] >= 0.8: self.damage_numbers.remove(dn)

        self.camera_x = max(0, min(self.player.x * TILE_SIZE - self.world_rect.width // 2, MAP_WIDTH * TILE_SIZE - self.world_rect.width))
        self.camera_y = max(0, min(self.player.y * TILE_SIZE - self.world_rect.height // 2, MAP_HEIGHT * TILE_SIZE - self.world_rect.height))

    def draw(self):
        self.screen.fill(COLOR_BG)
        ws = pygame.Surface((self.world_rect.width, self.world_rect.height)); ws.fill(COLOR_WORLD_BG)

        sx, ex = max(0, int(self.camera_x // TILE_SIZE)), min(MAP_WIDTH, int((self.camera_x + self.world_rect.width) // TILE_SIZE) + 2)
        sy, ey = max(0, int(self.camera_y // TILE_SIZE)), min(MAP_HEIGHT, int((self.camera_y + self.world_rect.height) // TILE_SIZE) + 2)

        for y in range(sy, ey):
            for x in range(sx, ex):
                r = pygame.Rect(x * TILE_SIZE - self.camera_x, y * TILE_SIZE - self.camera_y, TILE_SIZE, TILE_SIZE)
                
                t = self.world_tiles[x][y]
                c = COLOR_BG
                if t == 1: c = COLOR_COBBLE
                elif t == 2: c = COLOR_LAVA
                elif t == 3: c = COLOR_CORRUPT_TREE
                elif t == 4: c = COLOR_WALL
                elif t == 5: c = COLOR_FLOOR
                elif t == 6: c = COLOR_MARBLE
                elif t == 7: c = COLOR_OBSIDIAN
                elif t == 8: c = COLOR_CRYSTAL_TREE
                elif t == 9: c = COLOR_SPIKE
                elif t == 10: c = COLOR_HOLY_WATER
                elif t == 11: c = COLOR_ANGELIC_GROUND
                pygame.draw.rect(ws, c, r)
                
                if (x, y) in self.safezone_tiles:
                    if not ((x+1, y) in self.safezone_tiles and (x-1, y) in self.safezone_tiles and (x, y+1) in self.safezone_tiles and (x, y-1) in self.safezone_tiles):
                        pygame.draw.rect(ws, COLOR_SAFEZONE_BORDER, r)
                
                pygame.draw.rect(ws, COLOR_GRID, r, 1)

        for c in self.chests:
            if sx <= c.x <= ex and sy <= c.y <= ey:
                pygame.draw.rect(ws, c.color, (c.x * TILE_SIZE - self.camera_x + 8, c.y * TILE_SIZE - self.camera_y + 8, 20, 20), border_radius=3)

        for n in self.npcs:
            if sx <= n.x <= ex and sy <= n.y <= ey:
                nx, ny = int(n.x * TILE_SIZE - self.camera_x + 18), int(n.y * TILE_SIZE - self.camera_y + 18)
                pygame.draw.circle(ws, n.color, (nx, ny), 12)
                ns = self.tiny_font.render(n.name, True, (255, 255, 255)); ws.blit(ns, (nx - ns.get_width() // 2, ny - 24))

        for m in self.monsters:
            if sx <= m.x <= ex and sy <= m.y <= ey:
                pygame.draw.circle(ws, m.color, (int(m.x * TILE_SIZE - self.camera_x + 18), int(m.y * TILE_SIZE - self.camera_y + 18)), 12)

        for g in self.guards:
            if sx <= g.x <= ex and sy <= g.y <= ey:
                pygame.draw.rect(ws, g.color, (g.x * TILE_SIZE - self.camera_x + 6, g.y * TILE_SIZE - self.camera_y + 6, 24, 24), border_radius=6)

        pygame.draw.rect(ws, self.player.color, (self.player.x * TILE_SIZE - self.camera_x + 4, self.player.y * TILE_SIZE - self.camera_y + 4, 28, 28), border_radius=4)
        
        for dn in self.damage_numbers: ws.blit(self.font.render(str(dn["amount"]), True, dn["color"]), (dn["x"] - self.camera_x, dn["y"] - self.camera_y))

        self.screen.blit(ws, self.world_rect.topleft)
        self.draw_shop_ui()
        
        if self.chest_loot_popup:
            self.chest_loot_popup.draw()
            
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
