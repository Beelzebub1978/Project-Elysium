# constants.py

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
